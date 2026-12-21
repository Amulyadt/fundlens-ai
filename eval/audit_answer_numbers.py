"""Post-hoc audit (not part of the frozen evaluator): does every number in an answer appear in that turn's tool output or user message?

A miss is a flag for manual review, not proof of an error: model arithmetic, values carried over from an earlier turn and
date fragments also miss. Usage: python eval/audit_answer_numbers.py <run_id>  ->  eval/results/<run_id>/answer_number_audit.json
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

NUM = re.compile(r"(?<![\w.])\$?(-?\d{1,3}(?:,\d{3})+(?:\.\d+)?|-?\d+(?:\.\d+)?)")
DATES = re.compile(r"20\d\d-\d\d-\d\d|20\d\d|\b(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}\b")


def nums(text: str) -> set[float]:
    return {float(m.group(1).replace(",", "")) for m in NUM.finditer(text or "")}


def matches(a: float, src: set[float]) -> bool:
    return any(abs(a - s) <= max(0.006, abs(s) * 0.0006) or a == round(s, 1) or (abs(s) >= 100 and a == round(s)) for s in src)


def main(run: str) -> None:
    out = Path("eval/results") / run
    checked, flags = 0, []
    for line in (out / "cases.jsonl").open():
        case = json.loads(line)
        for t in case["turns"]:
            src = nums(t["user_message"])
            for o in t.get("tool_outputs", []):
                src |= nums(o["content"])
            for a in sorted(nums(DATES.sub("", t["answer"] or ""))):
                if abs(a) <= 10 and a == int(a):
                    continue  # small integers: counts and list numbering
                checked += 1
                if not matches(a, src):
                    flags.append({"id": case["id"], "turn": t["turn"], "value": a})
    report = {"run_id": run, "numbers_checked": checked, "unmatched": flags,
              "method": "numbers in the answer vs numbers in the same turn's tool outputs and user message (rounding tolerated)"}
    (out / "answer_number_audit.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
