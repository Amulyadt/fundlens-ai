"""Task 6 V2: provenance audit of `calculate` calls in a saved run (no API calls).

`calculate` does correct arithmetic on whatever numbers the model passes in, and echoes them in its output, so the evaluator's
numeric and evidence checks (which read all tool-output text) cannot tell a correctly extracted input from an invented one.
This audit checks each input value against the tool outputs that came BEFORE that call in the same turn.

    .venv/bin/python eval/audit_calculate.py v2-targeted     # writes eval/results/<run>/calculate_audit.json
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NUM = re.compile(r"-?\d[\d,]*\.?\d*")


def numbers(text: str) -> set[float]:
    out = set()
    for m in NUM.findall(text or ""):
        try:
            out.add(round(float(m.replace(",", "")), 6))
        except ValueError:
            pass
    return out


def audit(run_id: str) -> dict:
    rows = []
    for line in (ROOT / "eval/results" / run_id / "raw_responses.jsonl").read_text().splitlines():
        rec = json.loads(line)
        for t in rec["turns"]:
            calls, outs = t.get("tool_calls") or [], t.get("tool_outputs") or []
            for i, c in enumerate(calls):
                if c["name"] != "calculate":
                    continue
                before = set().union(*[numbers(o.get("content", "")) for o in outs[:i] if o.get("name") != "calculate"] or [set()])
                for v in (c["args"] or {}).get("values") or []:
                    val = v.get("value")
                    rows.append({"id": rec["id"], "turn": t["turn"], "operation": c["args"].get("operation"), "label": v.get("label"),
                                 "value": val, "source": v.get("source"), "as_of": v.get("as_of"),
                                 "found_in_earlier_tool_output": val is not None and round(float(val), 6) in before})
    found = sum(r["found_in_earlier_tool_output"] for r in rows)
    return {"run_id": run_id, "calculate_inputs": len(rows), "found_in_earlier_tool_output": found,
            "not_found": [r for r in rows if not r["found_in_earlier_tool_output"]], "rows": rows,
            "method": "exact numeric match (6 decimals) against numbers in tool outputs earlier in the same turn; a miss is a "
                      "flag for review, not proof of an invented input (e.g. a value restated in other units)"}


if __name__ == "__main__":
    res = audit(sys.argv[1])
    (ROOT / "eval/results" / sys.argv[1] / "calculate_audit.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: v for k, v in res.items() if k != "rows"}, indent=1))
