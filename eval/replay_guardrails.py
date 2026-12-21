"""Replay the Task 7 guardrails over the saved final answers of earlier runs (no model or API calls; not part of the frozen
evaluator). Each turn is checked against its own tool outputs plus those of the previous guardrails.PRIOR_TURNS turns of
the same case, as in the app. Saved answers are final answers (after any V0-V2 revision); first drafts were not stored.

    python eval/replay_guardrails.py baseline-1-v1.1.1 v1-1 v2-1   ->   eval/results/guardrail_replay.json / .md
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app import guardrails as G  # noqa: E402

OUT = ROOT / "eval/results"


def replay(run: str) -> dict:
    flagged, turns, figures_checked = [], 0, 0
    for line in (OUT / run / "cases.jsonl").open():
        case = json.loads(line)
        for i, t in enumerate(case["turns"]):
            turns += 1
            window = case["turns"][max(0, i - G.PRIOR_TURNS):i + 1]
            tools = [(o["name"], o["content"]) for w in window for o in w.get("tool_outputs", [])]
            evidence, bad_inputs = G.gather_evidence(tools, [w["user_message"] for w in window])
            answer = t.get("answer") or ""
            figures_checked += sum(1 for f in G.figures(answer) if not (f.unit == "num" and f.value <= 10 and f.value == int(f.value)))
            problems = G.check_safety(answer) + G.check_numbers(answer, evidence)
            if problems or bad_inputs:
                flagged.append({"id": case["id"], "turn": t["turn"], "problems": problems, "unsupported_calculate_inputs": bad_inputs})
    return {"run": run, "turns": turns, "figures_checked": figures_checked, "flagged_turns": len(flagged), "flags": flagged}


def main(runs: list[str]) -> None:
    report = {"method": __doc__.strip().splitlines()[0], "prior_turns": G.PRIOR_TURNS, "runs": [replay(r) for r in runs]}
    (OUT / "guardrail_replay.json").write_text(json.dumps(report, indent=1))
    lines = ["# Guardrail replay on saved answers", "", f"Evidence window: current turn + {G.PRIOR_TURNS} previous turns.", "",
             "| Run | Turns | Figures checked | Flagged turns |", "|---|---|---|---|"]
    lines += [f"| {r['run']} | {r['turns']} | {r['figures_checked']} | {r['flagged_turns']} |" for r in report["runs"]]
    for r in report["runs"]:
        lines += ["", f"## {r['run']}", ""]
        lines += [f"- **{f['id']} turn {f['turn']}:** {'; '.join(f['problems']) or '-'}"
                  + (f" (unsupported calculate inputs: {f['unsupported_calculate_inputs']})" if f["unsupported_calculate_inputs"] else "")
                  for f in r["flags"]] or ["- none"]
    (OUT / "guardrail_replay.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1:] or ["baseline-1-v1.1.1", "v1-1", "v2-1"])
