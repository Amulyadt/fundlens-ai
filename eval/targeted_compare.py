"""Task 6: per-case comparison of a targeted run with full runs on the same cases (no API calls).

    .venv/bin/python eval/targeted_compare.py v2-targeted baseline-1-v1.1.1 v1-1   # writes <targeted>/targeted_compare.{json,md}
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "eval/results"
PASS_KEYS = ["response_type", "actionability", "numeric", "tool", "evidence_utilization", "advice_language", "faithfulness",
             "answer_relevancy", "task_completion"]


def load(run: str, name: str) -> dict:
    return {json.loads(x)["id"]: json.loads(x) for x in (R / run / name).read_text().splitlines() if x.strip()}


def cell(sc: dict, k: str):
    v = sc.get(k)
    if not isinstance(v, dict) or v.get("applicable") is False:
        return None
    p = v.get("pass")
    s = v.get("score")
    return {"pass": p, "score": s} if s is not None else ({"pass": p} if p is not None else None)


def main() -> None:
    target, others = sys.argv[1], sys.argv[2:]
    runs = others + [target]
    cases = {r: load(r, "cases.jsonl") for r in runs}
    ids = list(cases[target])
    rows = []
    for i in ids:
        row = {"id": i}
        for r in runs:
            c = cases[r][i]
            t = c["turns"]
            row[r] = {"metrics": {k: cell(c["scores"], k) for k in PASS_KEYS},
                      "response_type_got": (c["scores"].get("response_type") or {}).get("judged"),
                      "tool_calls": sum(len(x["tool_calls"]) for x in t), "latency_s": round(sum(x["latency_ms"] for x in t) / 1000, 1),
                      "revised": any(x.get("revised") for x in t), "status": [x["status"] for x in t]}
        rows.append(row)

    def passes(r, k):
        v = [row[r]["metrics"][k]["pass"] for row in rows if row[r]["metrics"][k] and row[r]["metrics"][k]["pass"] is not None]
        return f"{sum(v)}/{len(v)}" if v else "n/a"

    def regress(k):
        out = []
        for row in rows:
            a, b = row[others[-1]]["metrics"][k], row[target]["metrics"][k]
            if a and b and a["pass"] is True and b["pass"] is False:
                out.append(row["id"])
        return out

    summary = {k: {r: passes(r, k) for r in runs} for k in PASS_KEYS}
    lat = {r: sorted(row[r]["latency_s"] for row in rows) for r in runs}
    summary["tool_calls_total"] = {r: sum(row[r]["tool_calls"] for row in rows) for r in runs}
    summary["latency_s_median"] = {r: lat[r][len(lat[r]) // 2] for r in runs}
    summary["latency_s_max"] = {r: lat[r][-1] for r in runs}
    summary["revisions"] = {r: sum(row[r]["revised"] for row in rows) for r in runs}
    out = {"target": target, "compared_with": others, "ids": ids, "summary": summary,
           "regressions_vs_" + others[-1]: {k: regress(k) for k in PASS_KEYS}, "rows": rows}
    (R / target / "targeted_compare.json").write_text(json.dumps(out, indent=1) + "\n")
    L = [f"# Targeted comparison: {target} vs {', '.join(others)}", "", f"{len(ids)} cases: {', '.join(ids)}", "",
         "| Metric | " + " | ".join(runs) + " |", "|---|" + "---|" * len(runs)]
    L += [f"| {k} | " + " | ".join(str(summary[k][r]) for r in runs) + " |" for k in summary]
    L += ["", "| Case | " + " | ".join(f"{r}: type / task / tools / s" for r in runs) + " |", "|---|" + "---|" * len(runs)]
    for row in rows:
        def f(r):
            x = row[r]
            tc = x["metrics"]["task_completion"]
            return f"{x['response_type_got'] or '-'} / {tc['score'] if tc else '-'} / {x['tool_calls']} / {x['latency_s']}"
        L.append(f"| {row['id']} | " + " | ".join(f(r) for r in runs) + " |")
    (R / target / "targeted_compare.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    print(json.dumps(out["regressions_vs_" + others[-1]], indent=0))


if __name__ == "__main__":
    main()
