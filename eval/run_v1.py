"""Task 6 runner: the frozen evaluator (eval/run_eval.py v1.1.1, unchanged) plus three additions that do not change any score.

1. Retrieval mode: sets RAG_RETRIEVAL_MODE for the app before it loads, and records it in run_config.json.
2. Budget guard: before every application case and every judge call, stops the run (results so far are saved; continue with
   --resume) once total project evaluation spend would exceed the approved budget, or on an OpenAI quota error.
3. Exact-input judgment reuse: a DeepEval call is reused only when every input that metric reads is byte-identical to an
   earlier judgment. DeepEval's contextual precision and recall read only the question, retrieval context and expected
   output, and contextual relevancy only the question and retrieval context (`_required_params`; the answer is never read),
   so those keys omit the answer. All other metrics key on every argument. Preloaded with the hybrid retriever-level
   judgments of eval/results/v1-retrieval-1 (same question, chunk list, expected output and judge); every reuse is marked
   `reused_judgment` in the score and listed in reuse_log.jsonl. Judge errors are never cached.
4. Uncaught application exceptions: app.agent.run_turn catches timeouts and step limits only, and app/main.py has no handler,
   so a deployed user gets HTTP 500 and the UI shows "Error: Internal Server Error". Such a turn is recorded with exactly that
   answer and status "error" (the case is not retried), so the run continues and the failure is scored as the user saw it.
5. Task 7: each turn's guardrail flags (first-draft problems, fail-closed fallback) are appended to guardrail_log.jsonl,
   because the frozen evaluator records only status and revised, not the reasons. No score reads this file.

    RAG_RETRIEVAL_MODE is set by --retrieval-mode (default hybrid). Other arguments go to run_eval.py:
    .venv/bin/python eval/run_v1.py --run-id v1-1
    .venv/bin/python eval/run_v1.py --run-id v1-1 --resume
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

BUDGET_USD = 20.00  # total project evaluation budget: $13 approved 2026-12-20 (Task 6), raised to $20 by the project owner (Task 7)
TASK5_SPEND_USD = 3.67  # before Task 6: synthesis 0.23, pilots 0.41, baseline 2.60, v1.1 rescore 0.42 (re-derive 0)
UNTRACKED_MARGIN_USD = 0.30  # small smoke runs, a plumbing check and the part of a crashed segment that was never saved


def prior_spend(results: Path, current: str) -> float:
    """Project evaluation spend before this run: Task 5 plus every Task 6 run saved under eval/results (read from disk, so the
    guard cannot go stale). A run directory counts through retrieval_compare.json or, for run_v1 runs, summary.json."""
    total = TASK5_SPEND_USD + UNTRACKED_MARGIN_USD
    for d in sorted(results.iterdir()):
        if d.name == current:
            continue
        if (d / "retrieval_compare.json").exists():
            total += json.loads((d / "retrieval_compare.json").read_text())["cost_usd"]["total"]
        if (d / "bm25_compare.json").exists():  # V4 retriever-level experiment
            total += json.loads((d / "bm25_compare.json").read_text())["cost_usd"]["total"]
        if (d / "run_config.json").exists() and (d / "summary.json").exists():
            total += json.loads((d / "summary.json").read_text())["cost_usd"]["eval_total"]
    return total
MARGIN_USD = 0.25  # stop this far below the budget: one case costs at most ~0.10
CONTEXTUAL = {"contextual_precision", "contextual_recall", "contextual_relevancy"}
PRELOAD = ROOT / "eval/results/v1-retrieval-1/retrieval_compare.json"


class BudgetStop(SystemExit):
    pass


def main() -> None:
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--retrieval-mode", default="hybrid", choices=["dense", "bm25", "hybrid"])
    ap.add_argument("--run-id", required=True)
    a, rest = ap.parse_known_args()
    os.environ["RAG_RETRIEVAL_MODE"] = a.retrieval_mode  # before app.config is imported
    from eval.config import isolate_environment

    isolate_environment(a.run_id)  # before any app import (run_eval.main repeats it; idempotent)

    from eval import judges as J
    from eval import run_eval as R
    from eval.config import judge_model

    out = R.RESULTS / a.run_id
    out.mkdir(parents=True, exist_ok=True)
    PRIOR_SPEND_USD = prior_spend(R.RESULTS, a.run_id)
    reuse_log = out / "reuse_log.jsonl"
    state = {"app_usd": 0.0, "app_errors_in_row": 0, "reused": 0, "fresh": 0}
    cfg_path, cases_path = out / "run_config.json", out / "cases.jsonl"
    previous = json.loads(cfg_path.read_text()) if cfg_path.exists() and "--resume" in rest else None
    earlier_run_usd = 0.0  # spend of earlier segments of this run (resume), from the saved cases
    if previous and cases_path.exists():
        for c in (json.loads(x) for x in cases_path.read_text().splitlines() if x.strip()):
            earlier_run_usd += sum(t["cost_usd"]["total"] for t in c["turns"]) + c["scores"].get("judge_cost_usd", 0) + \
                c["scores"].get("retrieval_eval_cost_usd", 0)
        earlier_run_usd += 0.05  # allowance for a case interrupted before it was saved

    def spend() -> float:
        return PRIOR_SPEND_USD + earlier_run_usd + state["app_usd"] + judge_model().cost_usd

    def guard(what: str) -> None:
        if spend() > BUDGET_USD - MARGIN_USD:
            raise BudgetStop(f"budget guard: stopping before {what}; project spend ${spend():.2f} of ${BUDGET_USD:.2f}. "
                             "Results so far are saved; continue with --resume after approval.")

    def key(kind, kw):
        if kind in CONTEXTUAL:
            fields = ("question", "retrieval_context") + (("expected",) if kind != "contextual_relevancy" else ())
        else:
            fields = sorted(kw)
        return json.dumps([kind] + [[f, kw.get(f)] for f in fields], ensure_ascii=False, sort_keys=True)

    cache: dict[str, tuple[dict, str]] = {}
    if PRELOAD.exists() and a.retrieval_mode == "hybrid":
        from app.rag import index

        golden = {g["id"]: g for g in (json.loads(x) for x in (ROOT / "eval/data/golden.jsonl").read_text().splitlines() if x.strip())}
        payloads = {p["chunk_id"]: p for p in index._keyword_index()[0]}
        for r in json.loads(PRELOAD.read_text())["rows"]:
            if r["mode"] != "hybrid":
                continue
            g = golden[r["id"]]
            ctx = [f"[{payloads[c]['title']} / {payloads[c]['section']} / {payloads[c]['effective_date']}] {payloads[c]['text']}"
                   for c in r["retrieved_ids"]]
            kw = {"question": g["turns"][-1]["user_message"], "retrieval_context": ctx,
                  "expected": g.get("reference_answer") or R.expected_spec(g)}
            for kind in CONTEXTUAL:
                cache[key(kind, kw)] = (r["scores"][kind], f"v1-retrieval-1:{r['id']}:hybrid")

    orig_judge, orig_case = J.run_deepeval, R.run_case

    def run_deepeval(kind, **kw):
        k = key(kind, kw)
        if k in cache:
            res, src = cache[k]
            state["reused"] += 1
            with open(reuse_log, "a") as f:
                f.write(json.dumps({"kind": kind, "question": kw.get("question", "")[:120], "source": src}) + "\n")
            return {**{x: y for x, y in res.items() if x != "shared_from"}, "reused_judgment": src}
        guard(f"a {kind} judge call")
        res = orig_judge(kind, **kw)
        if "insufficient_quota" in json.dumps(res):
            raise BudgetStop("OpenAI quota exhausted (insufficient_quota). Results so far are saved.")
        state["fresh"] += 1
        if not res.get("judge_error"):
            cache[k] = (res, f"{a.run_id} (earlier identical call)")
        return res

    def run_case(graph, store, item, run_id, tavily):
        guard(f"case {item['id']}")
        rec = orig_case(graph, store, item, run_id, tavily)
        state["app_usd"] += sum(t["cost_usd"]["total"] for t in rec["turns"])
        errs = [t for t in rec["turns"] if t["status"] == "error"]
        if any("insufficient_quota" in (t.get("answer") or "") for t in errs):
            raise BudgetStop("OpenAI quota exhausted (insufficient_quota) in the application. Results so far are saved.")
        state["app_errors_in_row"] = state["app_errors_in_row"] + 1 if errs else 0
        if state["app_errors_in_row"] >= 3:
            raise BudgetStop("three application errors in a row; stopping to investigate. Results so far are saved.")
        print(f"  project spend so far ${spend():.2f} of ${BUDGET_USD:.2f}", flush=True)
        return rec

    import app.agent as agent_mod

    orig_turn = agent_mod.run_turn

    def run_turn(graph, message, thread_id, user_id):
        t0 = time.time()
        try:
            r = orig_turn(graph, message, thread_id, user_id)
            with open(out / "guardrail_log.jsonl", "a") as f:  # Task 7: what the guardrails flagged in each turn (scores unchanged)
                f.write(json.dumps({"thread_id": thread_id, "message": message[:120], "status": r.get("status"),
                                    "revised": r.get("revised"), "guardrail": r.get("guardrail") or {}}) + "\n")
            return r
        except Exception as e:  # noqa: BLE001 (the deployed API would return HTTP 500 here)
            state.setdefault("app_exceptions", []).append(f"{type(e).__name__}: {e}"[:300])
            print(f"  application exception recorded as an error turn: {type(e).__name__}: {str(e)[:160]}", flush=True)
            return {"answer": "Error: Internal Server Error", "status": "error", "tools_used": [], "sources": [],
                    "latency_ms": int((time.time() - t0) * 1000), "preferences": {}, "exception": f"{type(e).__name__}: {e}"[:300]}

    J.run_deepeval, R.run_case, agent_mod.run_turn = run_deepeval, run_case, run_turn

    from app.config import get_settings

    s = get_settings()
    assert s.rag_retrieval_mode == a.retrieval_mode, "RAG_RETRIEVAL_MODE did not reach the app settings"
    config = {"run_id": a.run_id, "rag_retrieval_mode": s.rag_retrieval_mode, "rag_top_k": s.rag_top_k,
              "rag_candidate_k": s.rag_candidate_k, "rag_rrf_k": s.rag_rrf_k, "rag_bm25_impl": s.rag_bm25_impl, "budget_usd": BUDGET_USD,
              "prior_project_spend_usd": round(PRIOR_SPEND_USD, 4), "reuse_preloaded_from": str(PRELOAD.relative_to(ROOT)) if cache else None,
              "reuse_preloaded_judgments": len(cache), "runner": "eval/run_v1.py -> eval/run_eval.py (frozen v1.1.1)",
              "note": "summary.json cost_usd.budget_usd shows the frozen evaluator's constant (6.00); the approved budget is above",
              "segments": (previous or {}).get("segments", []), "earlier_segments_spend_usd": round(earlier_run_usd, 4)}
    (out / "run_config.json").write_text(json.dumps(config, indent=2) + "\n")
    sys.argv = [sys.argv[0], "--run-id", a.run_id, *rest]
    stopped = None
    try:
        R.main()
    except BudgetStop as e:
        stopped = str(e)
        print(stopped, flush=True)
    config["segments"].append({"judge_calls_fresh": state["fresh"], "judge_calls_reused": state["reused"],
                               "spend_usd": round(state["app_usd"] + judge_model().cost_usd, 4),
                               "app_exceptions": state.get("app_exceptions", []), "stopped": stopped})
    config["project_spend_after_usd"] = round(spend(), 4)
    (out / "run_config.json").write_text(json.dumps(config, indent=2) + "\n")
    if stopped:
        sys.exit(1)


if __name__ == "__main__":
    main()
