"""Optional Task 5 latency breakdown from LangSmith traces (read-only, no model calls).

    .venv/bin/python eval/latency_breakdown.py --run-id baseline-1

For every turn of a run, sums wall time spent in model calls (agent node), tool execution (tools node; retrieval = search tools),
the validator (validate node) and revisions (agent calls after the first validate). Writes eval/results/<run>/latency_breakdown.json.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    a = ap.parse_args()
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
    import warnings
    warnings.filterwarnings("ignore")
    from langsmith import Client

    c = Client()
    cases = [json.loads(x) for x in (ROOT / "eval" / "results" / a.run_id / "cases.jsonl").read_text().splitlines() if x.strip()]
    rows = []
    for case in cases:
        for t in case["turns"]:
            if not t.get("langsmith_run_id"):
                continue
            runs = sorted(c.list_runs(trace_id=t["langsmith_run_id"]), key=lambda r: r.start_time)
            top = [r for r in runs if (r.dotted_order or "").count(".") == 1]
            dur = lambda r: ((r.end_time or r.start_time) - r.start_time).total_seconds()  # noqa: E731
            first_val = next((r.start_time for r in top if r.name == "validate"), None)
            agent = [r for r in top if r.name == "agent"]
            tools = [r for r in runs if r.run_type == "tool"]
            total = dur(runs[0]) if runs else 0
            row = {"case": case["id"], "turn": t["turn"], "total_s": round(total, 3),
                   "model_s": round(sum(dur(r) for r in agent if not first_val or r.start_time < first_val), 3),
                   "revision_model_s": round(sum(dur(r) for r in agent if first_val and r.start_time > first_val), 3),
                   "tools_s": round(sum(dur(r) for r in top if r.name == "tools"), 3),
                   "retrieval_s": round(sum(dur(r) for r in tools if r.name in ("search_fund_documents", "search_live_fund_data")), 3),
                   "live_search_s": round(sum(dur(r) for r in tools if r.name == "search_live_fund_data"), 3),
                   "validate_s": round(sum(dur(r) for r in top if r.name == "validate"), 3),
                   "model_calls": len(agent), "revised": t["revised"]}
            row["other_s"] = round(max(0.0, total - row["model_s"] - row["revision_model_s"] - row["tools_s"] - row["validate_s"]), 3)
            rows.append(row)
    keys = ["model_s", "revision_model_s", "tools_s", "retrieval_s", "live_search_s", "validate_s", "other_s"]
    tot = sum(r["total_s"] for r in rows)
    summary = {"turns": len(rows), "total_s": round(tot, 1),
               "share_pct": {k: round(100 * sum(r[k] for r in rows) / tot, 1) for k in keys},
               "mean_s": {k: round(sum(r[k] for r in rows) / len(rows), 3) for k in keys + ["total_s"]},
               "mean_model_calls": round(sum(r["model_calls"] for r in rows) / len(rows), 2),
               "note": "retrieval_s and live_search_s are subsets of tools_s; revision_model_s is model time after a validator rejection"}
    out = ROOT / "eval" / "results" / a.run_id / "latency_breakdown.json"
    out.write_text(json.dumps({"summary": summary, "turns": rows}, indent=2) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
