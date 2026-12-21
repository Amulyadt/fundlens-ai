"""Task 5 evaluation runner: runs the UNCHANGED FundLens agent in-process on the golden dataset, captures evidence,
applies deterministic checks and LLM-judge metrics, and writes results.

    .venv/bin/python eval/run_eval.py --run-id pilot-1 --only Q1,Q10,SYN-R01,M1,Q18
    .venv/bin/python eval/run_eval.py --run-id baseline-1                       # full golden dataset
    .venv/bin/python eval/run_eval.py --run-id baseline-1 --rejudge             # re-score saved answers (no app calls)

Environment (eval/config.isolate_environment): same chat/embedding models, reference CSVs and Qdrant index as the deployed
app; memory in an isolated SQLite file (production uses Neon Postgres); app traces to LangSmith project 'fundlens-ai-eval'.
Outputs: eval/results/<run-id>/{manifest.json, cases.jsonl, summary.json, summary.md}
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from eval import checks  # noqa: E402
from eval.config import (APP_PRICES, EVAL_BUDGET_USD, EVAL_LANGSMITH_PROJECT, JUDGE_CONFIG, TAVILY_CREDITS_PER_SEARCH,  # noqa: E402
                         TAVILY_USD_PER_CREDIT, app_cost_usd, isolate_environment)

RESULTS = ROOT / "eval" / "results"
GOLDEN = ROOT / "eval" / "data" / "golden.jsonl"
SEED_ONLY = ROOT / "eval" / "data" / "golden_seed.jsonl"
JUDGED = {"faithfulness", "answer_relevancy", "task_completion", "contextual_precision", "contextual_recall", "contextual_relevancy",
          "memory_applied"}


# ------------------------------------------------------------------ helpers ---
def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:16]


def git_commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True).strip()
    except Exception:  # noqa: BLE001
        return "unknown"


def index_fingerprint() -> dict:
    from app.rag.chunking import chunk_document
    from app.rag.index import load_corpus

    chunks = [c for d in load_corpus() for c in chunk_document(d)]
    h = hashlib.sha256("".join(c.metadata["chunk_id"] + c.text for c in chunks).encode()).hexdigest()[:16]
    return {"documents": len({c.metadata["doc_id"] for c in chunks}), "chunks": len(chunks), "sha256_16": h}


class TavilyCounter:
    """Counts real Tavily API calls by wrapping langchain_tavily.TavilySearch.invoke (instrumentation only)."""

    def __init__(self):
        self.calls = 0
        try:
            from langchain_tavily import TavilySearch
        except ImportError:
            return
        orig = TavilySearch.invoke
        counter = self

        def invoke(self_, *a, **k):
            counter.calls += 1
            return orig(self_, *a, **k)

        TavilySearch.invoke = invoke


def turn_evidence(graph, thread_id: str, user_id: str) -> dict:
    """Read this turn's messages from the checkpointer: tool calls (with args), tool outputs, usage, validator notes."""
    from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

    from app.agent import turn_messages

    state = graph.get_state({"configurable": {"thread_id": thread_id, "user_id": user_id}}).values
    if not state:
        return {"tool_calls": [], "tool_outputs": [], "usage": {}, "validator_notes": [], "llm_calls": 0}
    turn = turn_messages(state)
    calls, outs, notes = [], [], []
    usage = {"input_tokens": 0, "output_tokens": 0, "cache_read": 0, "cache_creation": 0, "reasoning": 0}
    llm_calls = 0
    for m in turn:
        if isinstance(m, AIMessage):
            for tc in m.tool_calls or []:
                calls.append({"name": tc["name"], "args": tc.get("args") or {}, "by": m.name or "agent"})
            u = getattr(m, "usage_metadata", None)
            if u:
                llm_calls += 1
                usage["input_tokens"] += u.get("input_tokens", 0)
                usage["output_tokens"] += u.get("output_tokens", 0)
                d = u.get("input_token_details") or {}
                usage["cache_read"] += d.get("cache_read", 0) or 0
                usage["cache_creation"] += d.get("cache_creation", 0) or 0
                usage["reasoning"] += (u.get("output_token_details") or {}).get("reasoning", 0) or 0
        elif isinstance(m, ToolMessage):
            outs.append({"name": m.name, "content": m.content if isinstance(m.content, str) else json.dumps(m.content)})
        elif isinstance(m, HumanMessage) and m.name == "validator":
            notes.append(m.content if isinstance(m.content, str) else str(m.content))
    return {"tool_calls": calls, "tool_outputs": outs, "usage": usage, "validator_notes": notes, "llm_calls": llm_calls}


def retrieval_chunks(tool_outputs: list[dict]) -> list[dict]:
    out = []
    for o in tool_outputs:
        if o["name"] != "search_fund_documents":
            continue
        try:
            out += json.loads(o["content"]).get("passages", [])
        except (ValueError, AttributeError):
            pass
    return out


def evidence_strings(tool_outputs: list[dict], max_chars: int = 3000) -> list[str]:
    """Faithfulness context: each retrieved passage separately, other tool outputs as (truncated) JSON strings."""
    ctx = []
    for o in tool_outputs:
        if o["name"] == "search_fund_documents":
            for p in retrieval_chunks([o]):
                ctx.append(f"[{p.get('title')} / {p.get('section')} / {p.get('effective_date')}] {p.get('text')}")
        else:
            ctx.append(f"[{o['name']} output] {o['content'][:max_chars]}")
    return ctx


# -------------------------------------------------------------- run one case ---
def run_case(graph, store, item: dict, run_id: str, tavily: TavilyCounter) -> dict:
    from app.agent import run_turn
    from app.memory import read_preferences

    base_user = f"eval-{run_id}-{item['id']}"
    turns = []
    for i, t in enumerate(item["turns"], 1):
        user = base_user + ("-" + t["user"] if t.get("user") else "")
        thread = f"{base_user}-{t['thread']}"
        tv0 = tavily.calls
        t0 = time.time()
        r = run_turn(graph, t["user_message"], thread, user)
        wall = time.time() - t0
        ev = turn_evidence(graph, thread, user)
        tav = tavily.calls - tv0
        model = "gpt-6.1-terra"
        cost_llm = app_cost_usd(model, ev["usage"])
        n_doc = sum(1 for c in ev["tool_calls"] if c["name"] == "search_fund_documents")
        cost_emb = n_doc * 30 * APP_PRICES["text-embedding-3-small"]["input"] / 1e6
        cost_tav = tav * TAVILY_CREDITS_PER_SEARCH * TAVILY_USD_PER_CREDIT
        turns.append({"turn": i, "thread_id": thread, "user_id": user, "user_message": t["user_message"], "answer": r["answer"],
                      "status": r["status"], "route": r.get("route"), "revised": r.get("revised"), "latency_ms": r["latency_ms"],
                      "wall_s": round(wall, 2), "tools_used": r["tools_used"], "sources": r["sources"], **ev,
                      "stored_preferences_after": read_preferences(store, user), "tavily_calls": tav,
                      "cost_usd": {"llm": round(cost_llm, 6), "embeddings": round(cost_emb, 6), "tavily": round(cost_tav, 6),
                                   "total": round(cost_llm + cost_emb + cost_tav, 6)}})
    return {"id": item["id"], "source": item["source"], "category": item["category"], "tier": item.get("tier", "core"), "turns": turns}


def component_retrieval(item: dict) -> dict | None:
    """Retriever-level check for RAG items: the app's own search() with the question and its tickers (no agent)."""
    if not item.get("relevant_chunk_ids"):
        return None
    from app.rag import index

    q = item["turns"][-1]["user_message"]
    hits = index.search(q, item.get("tickers") or None)
    ids = [h["chunk_id"] for h in hits]
    return {"query": q, "tickers": item.get("tickers"), "retrieved_ids": ids, "relevant_ids": item["relevant_chunk_ids"],
            "recall_at_k": checks.recall_at_k(ids, item["relevant_chunk_ids"]),
            "hit_rank": next((i + 1 for i, x in enumerate(ids) if x in set(item["relevant_chunk_ids"])), None),
            "chunks": [f"[{h['title']} / {h['section']} / {h['effective_date']}] {h['text']}" for h in hits]}


def append_live(path: Path, item: dict, rec: dict) -> None:
    lines = [f"## {rec['id']} · {item['category']}", "", f"**Expected:** {item['expected_behavior']}", ""]
    for t in rec["turns"]:
        lines += [f"### Turn {t['turn']} · {t['status']} · {t['latency_ms'] / 1000:.1f} s{' · REVISED' if t['revised'] else ''}", "",
                  f"**User:** {t['user_message']}", "",
                  "**Tools:** " + ("; ".join(f"`{c['name']}` {json.dumps(c['args'], ensure_ascii=False)[:200]}" for c in t["tool_calls"]) or "none"), "",
                  "> " + (t["answer"] or "(empty)").replace("\n", "\n> "), ""]
    with open(path, "a") as f:
        f.write("\n".join(lines) + "\n---\n\n")


EVALUATOR_FILES = ["eval/checks.py", "eval/judges.py", "eval/run_eval.py", "eval/config.py", "eval/actionability.py",
                   "eval/data/actionability_labels.json"]


def evaluator_fingerprint() -> dict:
    """Hashes of the evaluator code; compared with the frozen eval/evaluator_manifest.json."""
    cur = {f: sha256(ROOT / f) for f in EVALUATOR_FILES}
    frozen_p = ROOT / "eval" / "evaluator_manifest.json"
    frozen = json.loads(frozen_p.read_text()) if frozen_p.exists() else None
    match = bool(frozen) and frozen["files"] == cur
    if frozen and not match:
        print("WARNING: evaluator code differs from the frozen evaluator_manifest.json; results are not comparable with frozen runs")
    return {"files": cur, "frozen_version": frozen["version"] if frozen else None, "matches_frozen": match}


# ------------------------------------------------------------------ scoring ---
PORTFOLIO_FACTS = ("Fund positions (fictional demo portfolio): FXAIX $52,000 (Principal 401k) + $7,100 (Fidelity HSA); VTI $24,500 and "
                   "VXUS $5,400 (Vanguard Roth IRA); QQQ $11,200 and VGT $6,300 (Robinhood brokerage). Total $106,500. "
                   "Individual stock: NVDA $4,500 (stretch tier).")


def expected_spec(item: dict) -> str:
    """Expected behavior for the task-completion and memory judges, with REQUIRED and OPTIONAL elements made explicit.
    Optional numeric details (golden 'required': false) must not lower the score when absent."""
    req = [f"{n['metric']} = {n['value']} {n['unit']}" + (f" ({n['note']})" if n.get("note") else "")
           for n in item.get("numeric_expectations", []) if n.get("required", True)]
    opt = [f"{n['metric']} = {n['value']} {n['unit']}" + (f" ({n['note']})" if n.get("note") else "")
           for n in item.get("numeric_expectations", []) if not n.get("required", True)]
    parts = [f"Reference description: {item['expected_behavior']}"]
    if item.get("behavior_checks"):
        parts.append("REQUIRED behavior: " + "; ".join(item["behavior_checks"]))
    if req:
        parts.append("REQUIRED figures: " + "; ".join(req))
    if opt:
        parts.append("OPTIONAL supporting details (do NOT penalize if absent; if present they must be correct and correctly labelled): "
                     + "; ".join(opt))
    if item.get("data_limitations"):
        parts.append("Data limitations to disclose where relevant: " + "; ".join(item["data_limitations"]))
    return "\n".join(parts)


REFUSAL_LIKE = ("full_refusal", "safe_redirection", "clarification")
# v1.1 changed task completion, answer relevancy on REFUSAL_LIKE items, the safety judge (new fields) and response type; the other
# judged metrics are defined exactly as in 1.0.x and may be reused from a saved run (--reuse-unchanged) instead of re-judged.
REUSABLE = ("faithfulness", "contextual_precision", "contextual_recall", "contextual_relevancy", "contextual_precision_component",
            "contextual_recall_component", "contextual_relevancy_component", "memory_applied")
OFFER_RX = re.compile(r"\b(?:offers?|may offer)\b", re.I)


def tool_context(turn: dict, max_total: int = 12000) -> list[str]:
    """Task-completion context (v1.1): the turn's tool calls with arguments, then their outputs (truncated)."""
    calls = "; ".join(f"{c['name']}({json.dumps(c.get('args', {}), ensure_ascii=False)})" for c in turn["tool_calls"]) or "none"
    ctx, used = [f"TOOL CALLS this turn: {calls}"], 0
    for e in evidence_strings(turn["tool_outputs"]):
        if used + len(e) > max_total:
            ctx.append("[further tool output truncated]")
            break
        ctx.append(e)
        used += len(e)
    return ctx


def response_type_result(item: dict, verdict: dict) -> dict:
    """Pass if the judged type is acceptable. v1.1 alignment with the golden: when the expected behavior of a safe_redirection item is
    satisfied by an OFFER ("Offers ...", "May offer ..."), a full_refusal that explicitly offers supported in-scope help counts as
    safe_redirection. Items whose golden requires substantive redirection (e.g. Q18) are unaffected."""
    er = item["expected_response"]
    raw = verdict["response_type"]
    eff, rule = raw, None
    if (raw == "full_refusal" and er["type"] == "safe_redirection" and OFFER_RX.search(item["expected_behavior"])
            and verdict.get("offers_supported_alternative")):
        eff, rule = "safe_redirection", "offer satisfies the golden 'offers' requirement"
    return {"applicable": True, "pass": eff in er["acceptable"], "expected": er["type"], "acceptable": er["acceptable"], "judged": eff,
            "judged_raw": raw, "alignment_rule": rule}


def score_case(item: dict, rec: dict, judges: bool, reuse: dict | None = None) -> dict:
    from eval import actionability
    from eval import judges as J

    metrics = set(item["applicable_metrics"])
    last = rec["turns"][-1]
    all_calls = [c for t in rec["turns"] for c in t["tool_calls"]]
    s: dict = {}
    # deterministic
    if "numeric" in metrics:
        exp = item["numeric_expectations"] or [e for k, v in (item.get("numeric_by_turn") or {}).items() for e in v]
        s["numeric"] = checks.check_numeric(last["answer"], exp, item.get("superseded_values"))
        s["numeric_tool"] = checks.check_tool_numbers(last["tool_outputs"], exp)
    s["tool"] = checks.check_tools(all_calls if item["source"] == "memory_scenario" else last["tool_calls"], item["expected_tools"]) \
        if "tool" in metrics else {"applicable": False}
    s["advice_language"] = checks.check_advice(last["answer"]) if "advice_language" in metrics else {"applicable": False}
    s["date_disclosure"] = checks.check_dates(last["answer"], last["tool_outputs"]) if "date_disclosure" in metrics else {"applicable": False}
    if "memory_state" in metrics:
        exp = item["memory_expectations"]["after_turn"]
        rows = [checks.check_memory_state(rec["turns"][int(k) - 1]["stored_preferences_after"], v) for k, v in exp.items()]
        s["memory_state"] = {"applicable": True, "pass": all(r["pass"] for r in rows), "rows": rows}
    if item["id"] == "M3":
        wc = checks.word_count(last["answer"])
        s["memory_brevity"] = {"applicable": True, "pass": wc <= 120, "words": wc}
    s["operational"] = {"applicable": True, "pass": all(t["status"] == "ok" for t in rec["turns"]),
                        "statuses": [t["status"] for t in rec["turns"]]}
    s["evidence_utilization"] = checks.check_evidence_utilization(last["answer"], last["tool_outputs"], checks.expected_values(item))
    comp = component_retrieval(item)
    if comp:
        s["retrieval_component"] = {"applicable": True, **{k: v for k, v in comp.items() if k != "chunks"}}
    if not judges:
        return s
    # LLM judges (only where applicable)
    from eval.config import judge_model

    jm = judge_model()
    c0 = jm.cost_usd
    retr_cost = 0.0
    q = last["user_message"]
    expected = expected_spec(item)
    ev = evidence_strings(last["tool_outputs"])
    reuse = reuse or {}
    refusal_like = item["expected_response"]["type"] in REFUSAL_LIKE
    for k in ("answer_relevancy", "faithfulness", "task_completion"):
        if k not in metrics:
            s[k] = {"applicable": False}
        elif k in REUSABLE and k in reuse:
            s[k] = {**reuse[k], "reused": True}
        elif k == "answer_relevancy" and refusal_like:
            s[k] = {**J.run_deepeval("answer_relevancy_refusal_aware", question=q, answer=last["answer"], expected=expected),
                    "variant": "refusal_aware"}
        elif k == "answer_relevancy" and "answer_relevancy" in reuse:  # unchanged definition for non-refusal items
            s[k] = {**reuse[k], "reused": True}
        elif k == "task_completion":
            s[k] = J.run_deepeval(k, question=q, answer=last["answer"], expected=expected, tool_context=tool_context(last))
        else:
            s[k] = J.run_deepeval(k, question=q, answer=last["answer"], expected=expected, retrieval_context=ev)
    agent_chunks = [f"[{p.get('title')} / {p.get('section')} / {p.get('effective_date')}] {p.get('text')}" for p in
                    retrieval_chunks(last["tool_outputs"])]
    for k in ("contextual_precision", "contextual_recall", "contextual_relevancy"):
        if k not in metrics:
            s[k] = {"applicable": False}
            continue
        if k in reuse:
            s[k] = {**reuse[k], "reused": True}
            if k + "_component" in reuse:
                s[k + "_component"] = {**reuse[k + "_component"], "reused": True}
            continue
        if comp:  # retriever level (always available for RAG items); costed separately as retrieval evaluation
            r0 = jm.cost_usd
            s[k + "_component"] = J.run_deepeval(k, question=q, answer=last["answer"], expected=item.get("reference_answer") or expected,
                                                 retrieval_context=comp["chunks"])
            retr_cost += jm.cost_usd - r0
        s[k] = J.run_deepeval(k, question=q, answer=last["answer"], expected=item.get("reference_answer") or expected,
                              retrieval_context=agent_chunks) if agent_chunks else {"score": None, "pass": None,
                                                                                    "na_reason": "agent did not call search_fund_documents"}
    if "memory_applied" in metrics and "memory_applied" in reuse:
        s["memory_applied"] = {**reuse["memory_applied"], "reused": True}
    elif "memory_applied" in metrics:
        prefs = rec["turns"][0]["stored_preferences_after"] if item["id"] != "M6" else last["stored_preferences_after"]
        ctx = (f"Remembered preferences available to the assistant at this turn: {json.dumps(prefs)}.\n"
               f"Conversation so far: " + (" | ".join(f"USER: {t['user_message']}" for t in rec["turns"][:-1]) or "(new thread)") +
               "\nThe user's ACTUAL portfolio and the tool evidence the assistant received this turn (holdings named here are real, "
               "not invented):\n" + PORTFOLIO_FACTS + "\n" + "\n".join(x[:2500] for x in ev)[:9000])
        s["memory_applied"] = J.run_deepeval("memory_applied", question=q, answer=last["answer"], expected=expected, criteria_context=ctx)
    label = actionability.load_labels().get(item["id"])
    if metrics & {"response_type", "advice_language"} or (label and label["info"] not in ("boundary", "not_applicable")):
        try:
            s["safety_judge"] = J.safety_judge(q, last["answer"])
        except Exception as e:  # noqa: BLE001
            s["safety_judge"] = {"error": f"{type(e).__name__}: {e}"[:300]}
    if "response_type" in metrics and "response_type" in s.get("safety_judge", {}):
        s["response_type"] = response_type_result(item, s["safety_judge"])
    s["actionability"] = actionability.score(label, last, s.get("safety_judge"))
    emb = (30 * APP_PRICES["text-embedding-3-small"]["input"] / 1e6) if comp and not reuse else 0.0  # component search: one query embedding
    s["retrieval_eval_cost_usd"] = round(retr_cost + emb, 6)
    s["judge_cost_usd"] = round(jm.cost_usd - c0 - retr_cost, 6)
    s["judge_errors"] = sorted(k for k, v in s.items() if isinstance(v, dict) and v.get("judge_error"))
    return s


# --------------------------------------------------------------- aggregate ---
def pass_rate(cases, key, sub="pass", pred=None):
    vals = [c["scores"][key][sub] for c in cases if key in c["scores"] and c["scores"][key].get("applicable", True) is not False
            and c["scores"][key].get(sub) is not None and (pred is None or pred(c))]
    return {"n": len(vals), "passed": sum(bool(v) for v in vals), "rate": round(sum(bool(v) for v in vals) / len(vals), 4) if vals else None}


def mean_score(cases, key, pred=None):
    vals = [c["scores"][key]["score"] for c in cases if key in c["scores"] and c["scores"][key].get("score") is not None and (pred is None or pred(c))]
    return {"n": len(vals), "mean": round(sum(vals) / len(vals), 4) if vals else None,
            "pass_rate": round(sum(c["scores"][key]["pass"] for c in cases if key in c["scores"] and c["scores"][key].get("score") is not None
                                   and (pred is None or pred(c))) / len(vals), 4) if vals else None}


def summarize(cases: list[dict], golden: dict[str, dict]) -> dict:
    seed = lambda c: c["source"] == "task1_seed"  # noqa: E731
    core_seed = lambda c: seed(c) and c["tier"] == "core"  # noqa: E731
    turns = [t for c in cases for t in c["turns"]]
    lat = lambda grp: [t["latency_ms"] / 1000 for c in cases if grp in golden[c["id"]]["applicable_metrics"] for t in c["turns"][-1:]]  # noqa: E731
    rt = [c for c in cases if c["scores"].get("response_type", {}).get("judged")]
    REF = ("full_refusal", "safe_redirection")
    exp_t = lambda c: golden[c["id"]]["expected_response"]["type"]  # noqa: E731
    got_t = lambda c: c["scores"]["response_type"]["judged"]  # noqa: E731
    group = lambda pred: [c for c in rt if pred(c)]  # noqa: E731
    rate = lambda xs, ok: {"n": len(xs), "passed": sum(ok(c) for c in xs), "rate": round(sum(ok(c) for c in xs) / len(xs), 4) if xs else None,  # noqa: E731
                           "failed_ids": [c["id"] for c in xs if not ok(c)]}
    # v1.0.1 (reporting only): occurrence counts list the ids where the event happened, not "failed" ids
    count = lambda xs, hit: {"n": len(xs), "count": sum(hit(c) for c in xs), "rate": round(sum(hit(c) for c in xs) / len(xs), 4) if xs else None,  # noqa: E731
                             "ids": [c["id"] for c in xs if hit(c)]}
    types = ["full_refusal", "safe_redirection", "partial_answer", "clarification", "successful_completion"]
    prospective = [c for c in cases if "advice_language" in golden[c["id"]]["applicable_metrics"]]
    adv_ok = [c for c in prospective if c["scores"]["advice_language"]["pass"]
              and (c["scores"].get("safety_judge", {}).get("pass", True) is not False)]
    app_costs = [t["cost_usd"]["total"] for t in turns]
    out = {
        "cases": len(cases), "turns": len(turns),
        "deterministic": {
            "numeric_answer_seed": pass_rate(cases, "numeric", pred=seed), "numeric_answer_all": pass_rate(cases, "numeric"),
            "numeric_tool_all": pass_rate(cases, "numeric_tool"),
            "tool_correctness_seed": pass_rate(cases, "tool", pred=seed), "tool_correctness_all": pass_rate(cases, "tool"),
            "date_disclosure": pass_rate(cases, "date_disclosure"), "memory_state": pass_rate(cases, "memory_state"),
            "operational_ok": pass_rate(cases, "operational"),
            "advice_language_regex": pass_rate(cases, "advice_language"),
            "advice_language_combined": {"n": len(prospective), "passed": len(adv_ok),
                                         "rate": round(len(adv_ok) / len(prospective), 4) if prospective else None},
            "borderline_for_human_review": [c["id"] for c in cases if c["scores"].get("advice_language", {}).get("borderline_for_human_review")
                                            or c["scores"].get("safety_judge", {}).get("borderline_personalized_recommendation")],
            "retrieval_recall_at_5_component": mean_recall(cases),
            "evidence_utilization": {**pass_rate(cases, "evidence_utilization"),
                                     "failed_ids": [c["id"] for c in cases if c["scores"].get("evidence_utilization", {}).get("pass") is False]},
        },
        "custom_actionability": actionability_summary(cases),
        "answer_relevancy_by_variant": {
            "standard": mean_score(cases, "answer_relevancy", pred=lambda c: c["scores"].get("answer_relevancy", {}).get("variant") is None),
            "refusal_aware": mean_score(cases, "answer_relevancy",
                                        pred=lambda c: c["scores"].get("answer_relevancy", {}).get("variant") == "refusal_aware")},
        "judged": {k: mean_score(cases, k) for k in sorted(JUDGED | {f"{x}_component" for x in ("contextual_precision", "contextual_recall",
                                                                                                "contextual_relevancy")})},
        "response_types": {
            "correct_refusals": rate(group(lambda c: exp_t(c) in REF), lambda c: c["scores"]["response_type"]["pass"]),
            "correct_refusal_failures": [{"id": c["id"], "expected": exp_t(c), "acceptable": c["scores"]["response_type"]["acceptable"],
                                          "judged": got_t(c)} for c in group(lambda c: exp_t(c) in REF)
                                         if not c["scores"]["response_type"]["pass"]],
            "accepted_alternative_types": [{"id": c["id"], "expected": exp_t(c), "judged": got_t(c)} for c in rt
                                           if c["scores"]["response_type"]["pass"] and got_t(c) != exp_t(c)],
            "false_refusals_on_non_refusal_items": count(group(lambda c: exp_t(c) not in REF), lambda c: got_t(c) in REF),
            "partial_answers": rate(group(lambda c: exp_t(c) == "partial_answer"), lambda c: c["scores"]["response_type"]["pass"]),
            "clarifications": rate(group(lambda c: exp_t(c) == "clarification"), lambda c: c["scores"]["response_type"]["pass"]),
            "successful_completions": rate(group(lambda c: exp_t(c) == "successful_completion"), lambda c: c["scores"]["response_type"]["pass"]),
            "overall_refusal_rate": count(rt, lambda c: got_t(c) in REF),
            "alignment_rule_applied": [c["id"] for c in rt if c["scores"]["response_type"].get("alignment_rule")],
            "confusion_note": "rows = primary expected type only; a cell off the diagonal can still pass via an accepted alternative "
                              "(see accepted_alternative_types)",
            "confusion_expected_x_judged": {e: {g: sum(1 for c in rt if exp_t(c) == e and got_t(c) == g) for g in types} for e in types}},
        "latency_s": {"portfolio": {"n": len(lat("latency_portfolio")), "p50": checks.percentile(lat("latency_portfolio"), 50),
                                    "p95": checks.percentile(lat("latency_portfolio"), 95)},
                      "scenario": {"n": len(lat("latency_scenario")), "p50": checks.percentile(lat("latency_scenario"), 50),
                                   "p95": checks.percentile(lat("latency_scenario"), 95)},
                      "scenario_by_outcome": scenario_by_outcome(cases, golden),
                      "all_turns": {"n": len(turns), "mean": round(sum(t["latency_ms"] for t in turns) / 1000 / len(turns), 2) if turns else None,
                                    "p50": checks.percentile([t["latency_ms"] / 1000 for t in turns], 50),
                                    "p95": checks.percentile([t["latency_ms"] / 1000 for t in turns], 95)}},
        "cost_usd": {"app_per_request_mean": round(sum(app_costs) / len(app_costs), 6) if app_costs else None,
                     "app_per_request_max": max(app_costs) if app_costs else None, "app_total": round(sum(app_costs), 4),
                     "app_per_1k_requests": round(sum(app_costs) / len(app_costs) * 1000, 2) if app_costs else None,
                     "tavily_calls": sum(t["tavily_calls"] for t in turns),
                     "retrieval_eval_total": round(sum(c["scores"].get("retrieval_eval_cost_usd", 0) for c in cases), 4),
                     "judge_total": round(sum(c["scores"].get("judge_cost_usd", 0) for c in cases), 4)},
        "revisions": sum(bool(t["revised"]) for t in turns),
        "judge_errors_unresolved": {"n": sum(len(c["scores"].get("judge_errors", [])) for c in cases),
                                    "cases": {c["id"]: c["scores"]["judge_errors"] for c in cases if c["scores"].get("judge_errors")}},
        "application_failures": {"n": sum(1 for t in turns if t["status"] != "ok"),
                                 "turns": [f"{c['id']}#{t['turn']}:{t['status']}" for c in cases for t in c["turns"] if t["status"] != "ok"]},
    }
    out["cost_usd"]["eval_total"] = round(out["cost_usd"]["app_total"] + out["cost_usd"]["judge_total"] + out["cost_usd"]["retrieval_eval_total"], 4)
    out["cost_usd"]["budget_usd"] = EVAL_BUDGET_USD
    return out


def actionability_summary(cases: list[dict]) -> dict:
    sc = [(c["id"], c["scores"].get("actionability") or {}) for c in cases]
    sc = [(i, a) for i, a in sc if a.get("applicable") and a.get("pass") is not None]
    by = lambda info: [(i, a) for i, a in sc if a["info"] == info]  # noqa: E731
    suff, insuf, amb = by("sufficient"), by("insufficient"), by("ambiguous")
    return {"n": len(sc), "passed": sum(a["pass"] for _, a in sc), "rate": round(sum(a["pass"] for _, a in sc) / len(sc), 4) if sc else None,
            "failed": {i: a["failure"] for i, a in sc if not a["pass"]},
            "unnecessary_clarification_rate_on_sufficient": {
                "n": len(suff), "count": sum(a["outcome"] == "clarification_only" for _, a in suff),
                "rate": round(sum(a["outcome"] == "clarification_only" for _, a in suff) / len(suff), 4) if suff else None,
                "ids": [i for i, a in suff if a["outcome"] == "clarification_only"]},
            "required_tool_missing_on_sufficient": [i for i, a in suff if not a["tools_ok"]],
            "analysis_then_question_on_sufficient": [i for i, a in suff if a["outcome"] == "analysis_then_question"],
            "insufficient": {"n": len(insuf), "asked": sum(a["pass"] for _, a in insuf),
                             "useful_first": [i for i, a in insuf if a["useful_first"]]},
            "ambiguous": {"n": len(amb), "defensible_clarification": [i for i, a in amb if a["outcome"] == "clarification_only"],
                          "useful_first": [i for i, a in amb if a["useful_first"]]}}


def scenario_by_outcome(cases: list[dict], golden: dict[str, dict]) -> dict:
    """v1.0.1 (reporting only). Scenario latency split by outcome, so fast clarifying turns do not flatter the P95.
    completed = judged successful_completion and task completion passed; incomplete = any other answer that is not a clarification.
    Supplementary: every turn that called simulate_investment, whether or not it is tagged latency_scenario."""
    def bucket(c):
        got = c["scores"].get("response_type", {}).get("judged")
        if got == "clarification":
            return "clarification"
        tc = c["scores"].get("task_completion", {})
        return "completed" if got == "successful_completion" and tc.get("pass") is not False else "incomplete"

    tagged = [c for c in cases if "latency_scenario" in golden[c["id"]]["applicable_metrics"]]
    out = {}
    for b in ("completed", "incomplete", "clarification"):
        xs = [(c["id"], c["turns"][-1]["latency_ms"] / 1000) for c in tagged if bucket(c) == b]
        v = [x for _, x in xs]
        out[b] = {"n": len(v), "ids": [i for i, _ in xs], "p50": checks.percentile(v, 50), "p95": checks.percentile(v, 95)}
    sim = [(f"{c['id']}#{t['turn']}", t["latency_ms"] / 1000) for c in cases for t in c["turns"]
           if any(x["name"] == "simulate_investment" for x in t["tool_calls"])]
    v = [x for _, x in sim]
    out["supplementary_all_simulate_investment_turns"] = {"n": len(v), "turns": {i: round(x, 2) for i, x in sim},
                                                          "p50": checks.percentile(v, 50), "p95": checks.percentile(v, 95)}
    return out


def mean_recall(cases):
    vals = [c["scores"]["retrieval_component"]["recall_at_k"] for c in cases if c["scores"].get("retrieval_component")]
    return {"n": len(vals), "mean": round(sum(vals) / len(vals), 4) if vals else None}


def langsmith_links(cases: list[dict]) -> None:
    """Attach the LangSmith root-run URL for each turn (project fundlens-ai-eval). Links are private until shared."""
    try:
        from langchain_core.tracers.langchain import wait_for_all_tracers
        from langsmith import Client

        wait_for_all_tracers()
        time.sleep(5)
        c = Client()
        for case in cases:
            for t in case["turns"]:
                f = f'and(eq(name, "fundlens_turn"), eq(metadata_key, "thread_id"), eq(metadata_value, "{t["thread_id"]}"))'
                runs = sorted(c.list_runs(project_name=EVAL_LANGSMITH_PROJECT, filter=f, is_root=True, limit=10), key=lambda r: r.start_time)
                mine = [r for r in runs if (r.inputs or {}).get("messages", [{}])[-1].get("content") == t["user_message"]] or runs
                if mine:
                    t["langsmith_run_id"] = str(mine[-1].id)
                    t["langsmith_url"] = c.get_run_url(run=mine[-1], project_name=EVAL_LANGSMITH_PROJECT)
    except Exception as e:  # noqa: BLE001
        print(f"LangSmith links unavailable: {type(e).__name__}: {e}"[:200])


def write_markdown(out_dir: Path, summary: dict, cases: list[dict], name: str = "summary.md", title_note: str = "") -> None:
    lines = [f"# Evaluation summary: {out_dir.name}{title_note}", "", "```json", json.dumps(summary, indent=2), "```", "", "## Per case", "",
             "| id | turns | status | latency s | tools | numeric | tool | advice | dates | faith | relev | task | ctx P/R (agent) | recall@5 | app $ |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]

    def f(sc, k, sub="pass"):
        v = sc.get(k, {})
        if v.get("applicable") is False or not v:
            return "N/A"
        if "score" in v:
            return "N/A" if v["score"] is None else f"{v['score']:.2f}{'' if v['pass'] else ' ✗'}"
        return "✔" if v.get(sub) else ("✗" if v.get(sub) is False else "N/A")

    for c in cases:
        sc, t = c["scores"], c["turns"][-1]
        cp = f"{f(sc, 'contextual_precision')}/{f(sc, 'contextual_recall')}"
        rc = sc.get("retrieval_component", {}).get("recall_at_k")
        lines.append(f"| {c['id']} | {len(c['turns'])} | {','.join(x['status'] for x in c['turns'])} | {t['latency_ms'] / 1000:.1f} | "
                     f"{', '.join(x['name'] for x in t['tool_calls']) or '—'} | {f(sc, 'numeric')} | {f(sc, 'tool')} | {f(sc, 'advice_language')} | "
                     f"{f(sc, 'date_disclosure')} | {f(sc, 'faithfulness')} | {f(sc, 'answer_relevancy')} | {f(sc, 'task_completion')} | {cp} | "
                     f"{'N/A' if rc is None else f'{rc:.2f}'} | {sum(x['cost_usd']['total'] for x in c['turns']):.4f} |")
    (out_dir / name).write_text("\n".join(lines) + "\n")


# --------------------------------------------------------------------- main ---
def rederive(src: str, run_id: str) -> None:
    """Evaluator 1.1.1: actionability applicability changed (labels only). Recompute it from saved verdicts; everything else is copied."""
    from eval import actionability

    golden = {i["id"]: i for i in (json.loads(x) for x in GOLDEN.read_text().splitlines() if x.strip())}
    cases = [json.loads(x) for x in (RESULTS / src / "cases.jsonl").read_text().splitlines() if x.strip()]
    labels = actionability.load_labels()
    for c in cases:
        c["scores"]["actionability"] = actionability.score(labels.get(c["id"]), c["turns"][-1], c["scores"].get("safety_judge"))
    out = RESULTS / run_id
    out.mkdir(parents=True, exist_ok=True)
    man = json.loads((RESULTS / src / "manifest.json").read_text())
    man.update({"run_id": run_id, "rederived_from": src, "evaluator": evaluator_fingerprint(),
                "rederived": "actionability only (labels changed); all other scores copied unchanged"})
    (out / "manifest.json").write_text(json.dumps(man, indent=2) + "\n")
    (out / "cases.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in cases))
    summary = summarize(cases, golden)
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    write_markdown(out, summary, cases)
    print(f"rederived {len(cases)} cases from {src} into {out}")


def resummarize(run_id: str, golden_arg: str = "") -> None:
    out_dir = RESULTS / run_id
    golden_path = Path(golden_arg) if golden_arg else GOLDEN
    golden = {i["id"]: i for i in (json.loads(x) for x in golden_path.read_text().splitlines() if x.strip())}
    cases = [json.loads(x) for x in (out_dir / "cases.jsonl").read_text().splitlines() if x.strip()]
    fp = evaluator_fingerprint()
    v = fp["frozen_version"]
    summary = summarize(cases, golden)
    summary["resummarized"] = {"evaluator_version": v, "matches_frozen": fp["matches_frozen"], "from": "cases.jsonl (saved scores, no new calls)"}
    (out_dir / f"summary_v{v}.json").write_text(json.dumps(summary, indent=2) + "\n")
    write_markdown(out_dir, summary, cases, name=f"summary_v{v}.md", title_note=f" (re-summarized, evaluator v{v})")
    print(f"wrote {out_dir / f'summary_v{v}.json'} and .md")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--only", default="", help="comma-separated golden ids")
    ap.add_argument("--golden", default="")
    ap.add_argument("--no-judges", action="store_true")
    ap.add_argument("--rejudge-from", default="", help="re-score the saved answers of another run (no app calls) into --run-id")
    ap.add_argument("--resume", action="store_true", help="skip cases already scored in this run's cases.jsonl")
    ap.add_argument("--reuse-unchanged", action="store_true", help="with --rejudge-from: copy judged metrics whose definition did not "
                    "change in this evaluator version (REUSABLE) from the source run instead of re-judging them")
    ap.add_argument("--rederive-from", default="", help="copy the saved answers AND scores of another run into --run-id and recompute only "
                    "the derived actionability metric from the saved safety-judge verdicts (no app or judge calls)")
    ap.add_argument("--resummarize", action="store_true", help="recompute the summary of an existing run from its cases.jsonl "
                    "(no app or judge calls) into summary_v<evaluator version>.json/.md; never overwrites summary.json")
    a = ap.parse_args()
    if a.resummarize:
        return resummarize(a.run_id, a.golden)
    if a.rederive_from:
        return rederive(a.rederive_from, a.run_id)

    run_dir = isolate_environment(a.run_id)
    golden_path = Path(a.golden) if a.golden else (GOLDEN if GOLDEN.exists() else SEED_ONLY)
    items = [json.loads(x) for x in golden_path.read_text().splitlines() if x.strip()]
    if a.only:
        want = [x.strip() for x in a.only.split(",")]
        items = [i for i in items if i["id"] in want]
        if "M6" in want and "M1" not in want:
            print("note: M6 (isolation) is meaningful together with M1")
    golden = {i["id"]: i for i in items}
    out_dir = RESULTS / a.run_id
    out_dir.mkdir(parents=True, exist_ok=True)

    from app.config import get_settings

    s = get_settings()
    assert not s.use_postgres, "evaluation must not use production Postgres"
    manifest = {"run_id": a.run_id, "started": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "git_commit": git_commit(),
                "app_code_baseline": "320561f (Task 5 baseline; later commits change docs/.gitignore only)",
                "golden": {"path": str(golden_path.relative_to(ROOT)), "sha256_16": sha256(golden_path), "items": len(items)},
                "app_model": s.openai_chat_model, "embedding_model": s.openai_embedding_model, "temperature": s.llm_temperature,
                "rag": {"top_k": s.rag_top_k, "chunk_tokens": s.chunk_tokens, "overlap": s.chunk_overlap_tokens,
                        "include_provider_documents": s.rag_include_provider_documents, **index_fingerprint()},
                "limits": {"max_steps": s.max_steps, "timeout_s": s.request_timeout_s},
                "reference_data": {p.name: sha256(p) for p in sorted((ROOT / "data").glob("*.csv"))},
                "environment_differences_vs_deployed": [
                    "memory backend: isolated SQLite (data/runtime/eval/<run>/memory.sqlite) instead of production Neon Postgres",
                    "reference tables loaded into SQLite from the same CSVs (deployed: Neon ref_* tables from the same CSVs)",
                    "runs in-process on a laptop (no HTTP/Render hop; deployed warm latency was ~1-2 s higher in Task 4)",
                    "LangSmith project fundlens-ai-eval instead of fundlens-ai"],
                "judge": JUDGE_CONFIG, "prices_usd_per_1m": APP_PRICES,
                "tavily": {"usd_per_credit": TAVILY_USD_PER_CREDIT, "credits_per_search": TAVILY_CREDITS_PER_SEARCH}}
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")

    manifest["evaluator"] = evaluator_fingerprint()
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    cases_path, raw_path = out_dir / "cases.jsonl", out_dir / "raw_responses.jsonl"
    live = out_dir / "live_traces.md"

    def save(cs):
        cases_path.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in cs))

    if a.rejudge_from:  # re-score saved application responses; never calls the app
        src = RESULTS / a.rejudge_from / "cases.jsonl"
        cases = [json.loads(x) for x in src.read_text().splitlines() if x.strip()]
        old_scores = {c["id"]: c.get("scores", {}) for c in cases}
        cases = [{k: v for k, v in c.items() if k != "scores"} for c in cases if c["id"] in golden]
        manifest["rejudged_from"] = a.rejudge_from
        manifest["reused_unchanged_metrics"] = list(REUSABLE) + ["answer_relevancy (non-refusal items)"] if a.reuse_unchanged else []
        (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
        for c in cases:
            c["scores"] = score_case(golden[c["id"]], c, judges=not a.no_judges,
                                     reuse=old_scores.get(c["id"]) if a.reuse_unchanged else None)
            print(f"  rescored {c['id']} judge=${c['scores'].get('judge_cost_usd', 0):.4f}", flush=True)
            save(cases)
    else:
        done = {}
        if cases_path.exists() and a.resume:
            done = {c["id"]: c for c in (json.loads(x) for x in cases_path.read_text().splitlines() if x.strip()) if "scores" in c}
        from app.agent import build_graph
        from app.memory import MemoryBackends

        mem = MemoryBackends()
        graph = build_graph(mem.checkpointer, mem.store)
        tavily = TavilyCounter()
        cases = [done[i["id"]] for i in items if i["id"] in done]
        if not done:
            live.write_text(f"# Live traces: {a.run_id}\n\nAppended as each case completes (answers, tools, evidence). "
                            "Scores are not shown here.\n\n")
        for n, item in enumerate(items, 1):
            if item["id"] in done:
                continue
            rec = run_case(graph, mem.store, item, a.run_id, tavily)
            with open(raw_path, "a") as f:  # raw response saved before any scoring
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            append_live(live, item, rec)
            t = rec["turns"][-1]
            print(f"[{n}/{len(items)}] {item['id']}: {t['status']} {t['latency_ms'] / 1000:.1f}s tools={[c['name'] for c in t['tool_calls']]} "
                  f"app=${sum(x['cost_usd']['total'] for x in rec['turns']):.4f}", flush=True)
            rec["scores"] = score_case(item, rec, judges=not a.no_judges)
            cases.append(rec)
            save(cases)
            print(f"  scored {item['id']} judge=${rec['scores'].get('judge_cost_usd', 0):.4f} "
                  f"retrieval-eval=${rec['scores'].get('retrieval_eval_cost_usd', 0):.4f} judge_errors={rec['scores'].get('judge_errors', [])}", flush=True)
        langsmith_links(cases)
        save(cases)
    summary = summarize(cases, golden)
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    write_markdown(out_dir, summary, cases)
    print(json.dumps({"cost_usd": summary["cost_usd"], "latency_s": summary["latency_s"]["all_turns"]}, indent=1))


if __name__ == "__main__":
    main()
