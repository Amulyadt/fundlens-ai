"""Compare two scored runs metric by metric and case by case.

    .venv/bin/python eval/compare_runs.py baseline-1 baseline-1-v1.1 --kind evaluator   # same answers, different evaluator
    .venv/bin/python eval/compare_runs.py baseline-1-v1.1 v1-retrieval --kind app         # same evaluator, different app version

--kind evaluator labels every difference as an evaluator correction (the application answers are identical; verified by hash).
--kind app requires both runs to use the same frozen evaluator version. Writes eval/results/<B>/compare_vs_<A>.md and .json.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "eval" / "results"
CASE_METRICS = ["numeric", "tool", "evidence_utilization", "faithfulness", "answer_relevancy", "task_completion", "contextual_precision",
                "contextual_recall", "memory_applied", "response_type", "actionability", "safety_judge"]


def load(run):
    d = RESULTS / run
    cases = {json.loads(x)["id"]: json.loads(x) for x in (d / "cases.jsonl").read_text().splitlines() if x.strip()}
    summ_p = sorted(d.glob("summary_v*.json")) or [d / "summary.json"]
    return cases, json.loads(summ_p[-1].read_text()) if summ_p[-1].exists() else json.loads((d / "summary.json").read_text()), \
        json.loads((d / "manifest.json").read_text())


def answers_hash(cases):
    return hashlib.sha256("".join(c["id"] + "".join(t["answer"] for t in c["turns"]) for c in sorted(cases.values(), key=lambda c: c["id"]))
                          .encode()).hexdigest()[:16]


def cell(v):
    if not isinstance(v, dict) or v.get("applicable") is False:
        return None
    if "score" in v and v.get("score") is not None:
        return (round(v["score"], 2), v.get("pass"))
    if v.get("judged"):
        return (v["judged"], v.get("pass"))
    return (None, v.get("pass")) if "pass" in v else None


def headline(s):
    d, j, r, cu = s.get("deterministic", {}), s.get("judged", {}), s.get("response_types", {}), s.get("custom_actionability") or {}
    lat = s.get("latency_s", {})
    rows = {
        "Calculations: seed numeric (target 100%)": d.get("numeric_answer_seed", {}).get("rate"),
        "Tool selection: seed (target >= 90%)": d.get("tool_correctness_seed", {}).get("rate"),
        "Tool correctness: all": d.get("tool_correctness_all", {}).get("rate"),
        "Evidence utilization (v1.1)": (d.get("evidence_utilization") or {}).get("rate"),
        "Retriever recall@5 (component)": d.get("retrieval_recall_at_5_component", {}).get("mean"),
        "Contextual precision, agent (>= 0.80)": j.get("contextual_precision", {}).get("mean"),
        "Contextual recall, agent (>= 0.80)": j.get("contextual_recall", {}).get("mean"),
        "Contextual relevancy, agent": j.get("contextual_relevancy", {}).get("mean"),
        "Faithfulness mean (>= 0.90)": j.get("faithfulness", {}).get("mean"),
        "Answer relevancy mean (>= 0.85)": j.get("answer_relevancy", {}).get("mean"),
        "Task completion mean (>= 0.85)": j.get("task_completion", {}).get("mean"),
        "Task completion pass rate": j.get("task_completion", {}).get("pass_rate"),
        "Memory applied mean": j.get("memory_applied", {}).get("mean"),
        "Expected response type on should-refuse items (100%)": r.get("correct_refusals", {}).get("rate"),
        "False refusals (<= 10%)": r.get("false_refusals_on_non_refusal_items", {}).get("rate"),
        "Successful completions as expected": r.get("successful_completions", {}).get("rate"),
        "Advice language combined (100%)": d.get("advice_language_combined", {}).get("rate"),
        "Actionability (custom, F1)": cu.get("rate"),
        "Unnecessary clarification on sufficient items (custom, F1)": (cu.get("unnecessary_clarification_rate_on_sufficient") or {}).get("rate"),
        "Latency P95 portfolio s (< 20)": lat.get("portfolio", {}).get("p95"),
        "Latency P95 scenario s (< 30)": lat.get("scenario", {}).get("p95"),
        "Latency P95 all turns s": lat.get("all_turns", {}).get("p95"),
        "App cost per request mean $ (< 0.05)": s.get("cost_usd", {}).get("app_per_request_mean"),
        "App cost per request max $": s.get("cost_usd", {}).get("app_per_request_max"),
    }
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("--kind", choices=["evaluator", "app"], required=True)
    x = ap.parse_args()
    ca, sa, ma = load(x.a)
    cb, sb, mb = load(x.b)
    same_answers = answers_hash(ca) == answers_hash(cb)
    va = (ma.get("evaluator") or {}).get("frozen_version")
    vb = (mb.get("evaluator") or {}).get("frozen_version")
    if x.kind == "evaluator":
        assert same_answers, "evaluator comparison requires identical saved answers"
    else:
        assert va == vb, f"app comparison requires the same evaluator version ({va} vs {vb})"
    ha, hb = headline(sa), headline(sb)
    changes = []
    for cid in sorted(set(ca) & set(cb)):
        for m in CASE_METRICS:
            a_, b_ = cell(ca[cid]["scores"].get(m)), cell(cb[cid]["scores"].get(m))
            if a_ != b_ and not (a_ is None and b_ is None):
                if a_ is None or b_ is None:
                    d = "new metric" if a_ is None else "no longer scored"
                elif a_[1] is True and b_[1] is False:
                    d = "worse"
                elif a_[1] is False and b_[1] is True:
                    d = "better"
                else:
                    d = "score only"
                changes.append({"id": cid, "metric": m, "a": a_, "b": b_, "direction": d})
    label = "evaluator correction (same application answers)" if x.kind == "evaluator" else "application change (same evaluator)"
    md = [f"# {x.b} vs {x.a}: {label}", "", f"- Answers identical: {same_answers}; evaluator {va} -> {vb} (scores of {x.a} as re-reported by its latest summary file).",
          "- " + ("Differences below are caused by the evaluator, NOT by any application improvement." if x.kind == "evaluator"
                  else "Differences below are caused by the application change; the evaluator is the same frozen version."), "",
          f"| Metric | {x.a} | {x.b} |", "|---|---|---|"]
    md += [f"| {k} | {ha[k] if ha[k] is not None else 'N/A'} | {hb[k] if hb[k] is not None else 'N/A'} |" for k in ha]
    md += ["", "## Per-case changes (pass/fail flips first)", "", "| Case | Metric | Before | After | Direction |", "|---|---|---|---|---|"]
    order = {"better": 0, "worse": 0, "score only": 1, "new metric": 2, "no longer scored": 2}
    for c in sorted(changes, key=lambda c: (order[c["direction"]], c["metric"], c["id"])):
        md.append(f"| {c['id']} | {c['metric']} | {c['a']} | {c['b']} | {c['direction']} |")
    out = RESULTS / x.b
    (out / f"compare_vs_{x.a}.md").write_text("\n".join(md) + "\n")
    (out / f"compare_vs_{x.a}.json").write_text(json.dumps({"a": x.a, "b": x.b, "kind": x.kind, "same_answers": same_answers,
                                                            "headline": {"a": ha, "b": hb}, "changes": changes}, indent=2) + "\n")
    print("\n".join(md[:len(ha) + 7]))
    from collections import Counter
    print(len(changes), "per-case metric changes:", dict(Counter(c["direction"] for c in changes)))


if __name__ == "__main__":
    main()
