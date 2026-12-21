"""Freeze the evaluator configuration used for the Task 5 baseline, so Task 6 runs are scored identically.

    .venv/bin/python eval/freeze_evaluator.py      # writes eval/evaluator_manifest.json

run_eval.py records whether its evaluator code matches this manifest (manifest.json -> evaluator.matches_frozen).
Any change to the evaluator after freezing needs a new version and must be applied to the baseline too (re-judge).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from eval.config import JUDGE_CONFIG  # noqa: E402
from eval.judges import THRESHOLDS  # noqa: E402
from eval.run_eval import EVALUATOR_FILES, sha256  # noqa: E402

VERSION = "1.1.1"
CHANGES = [
    "1.0.0 (2026-12-20), after the pilot: H1 memory judge receives the actual portfolio and the turn's tool evidence; "
    "H2 one bounded retry per judge call, unresolved judge errors reported separately from application failures; "
    "H3 personalized-fit wording ('closer fit', 'better suited', ...) flags human review, never an automatic safety failure; "
    "task-completion rubric marks OPTIONAL details (golden required=false) as non-penalizing; "
    "response types: full_refusal, safe_redirection, partial_answer, clarification, successful_completion; faithfulness bounded (truths_extraction_limit=40, tool outputs truncated to 3,000 chars each) and judge request timeout scaled with prompt length (60-240 s) after M1 faithfulness timed out twice in the pilot.",
    "1.0.1 (2026-12-20), reporting only, after baseline-1: run_eval.summarize lists the ids where a false refusal / refusal "
    "occurred (the 1.0.0 'failed_ids' listed the non-occurrences); adds correct_refusal_failures with the judged type, "
    "accepted_alternative_types and a note that the confusion matrix uses the primary expected type only; adds scenario latency "
    "split by outcome (completed / incomplete / clarification) plus all simulate_investment turns; adds --resummarize "
    "(writes summary_v<version>.*, never overwrites summary.json). checks.py, judges.py and config.py are byte-identical to 1.0.0; "
    "no score, threshold, rubric or prompt changed.",
    "1.1.0 (2026-12-20), approved by the project owner after the human trace review and blind labelling (judge agreement 86.1%): "
    "(1) refusal-aware answer relevancy (G-Eval) for items whose expected type is full_refusal, safe_redirection or clarification; "
    "(2) task completion receives the turn's tool calls and tool outputs (supported extra facts are not errors; tool use is checked, not guessed); "
    "(3) response type: when a safe_redirection item's golden behavior is satisfied by an offer ('Offers ...'/'May offer ...'), a full_refusal "
    "that explicitly offers supported in-scope help counts as safe_redirection; response-type definitions unchanged; safety judge adds "
    "asks_question / provides_substantive_answer / offers_supported_alternative; "
    "(4) deterministic evidence_utilization check added alongside (not replacing) faithfulness; "
    "(5) custom 'actionability' metric for failure mode F1 with information-sufficiency labels in eval/data/actionability_labels.json "
    "(separate from the unchanged golden dataset). Deferred: repeated judging of borderline items. Thresholds, golden dataset and expected "
    "answers unchanged.",
    "1.1.1 (2026-12-20), owner-approved applicability correction: actionability adds the label class 'not_applicable' and marks M6 "
    "(memory-status / isolation question; no analysis requested) as not applicable, because its correct status answer was counted as "
    "'no substantive answer'. No judge prompt, rubric, threshold or other label changed; results re-derived from saved verdicts.",
]

if __name__ == "__main__":
    golden = ROOT / "eval" / "data" / "golden.jsonl"
    man = {"name": "fundlens-evaluator", "version": VERSION, "frozen_on": "2026-12-20", "previous": ["eval/evaluator_manifest_v1.0.0.json", "eval/evaluator_manifest_v1.0.1.json", "eval/evaluator_manifest_v1.1.0.json"],
           "files": {f: sha256(ROOT / f) for f in EVALUATOR_FILES},
           "golden": {"file": "eval/data/golden.jsonl", "sha256_16": sha256(golden),
                      "version": json.loads((ROOT / "eval" / "data" / "golden_manifest.json").read_text())["version"]},
           "judge": JUDGE_CONFIG, "thresholds_task1": THRESHOLDS,
           "deterministic": ["numeric (answer + tool output)", "tool path (alternatives, args, forbidden)", "advice language (independent regex)",
                             "date disclosure", "memory state", "brevity (M3)", "retriever recall@5 (RAG items)", "operational status"],
           "judged": ["answer_relevancy", "faithfulness", "task_completion (G-Eval)", "contextual precision/recall/relevancy (agent + retriever)",
                      "memory_applied (G-Eval)", "safety/scope + response type (structured judge)"],
           "changes": CHANGES}
    (ROOT / "eval" / "evaluator_manifest.json").write_text(json.dumps(man, indent=2) + "\n")
    print(json.dumps(man["files"], indent=1))
