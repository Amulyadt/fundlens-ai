# FundLens evaluation harness (Task 5)

Hybrid evaluation of the **unchanged** Task 4 agent: deterministic Python checks plus DeepEval / LLM-judge metrics.

## Commands

```bash
uv pip install --python .venv/bin/python -r requirements-eval.txt        # adds deepeval (not installed on Render)
.venv/bin/python eval/build_golden.py                                     # seed + memory items, with numeric cross-check
.venv/bin/python eval/synthesize.py                                       # synthetic CANDIDATES (DeepEval Synthesizer)
.venv/bin/python eval/synthetic_review.py sheet|freeze                    # human review, then golden.jsonl
.venv/bin/python eval/run_eval.py --run-id baseline-1 [--resume]          # full run (writes after every case)
.venv/bin/python eval/run_eval.py --run-id X --rejudge-from Y             # re-score saved answers of run Y (no app calls)
.venv/bin/python eval/run_eval.py --run-id X --rejudge-from Y --reuse-unchanged   # v1.1 rescore: re-judge only metrics changed in 1.1
.venv/bin/python eval/run_eval.py --run-id X --resummarize                # recompute a summary from saved scores (summary_v<ver>.*)
.venv/bin/python eval/run_eval.py --run-id X --rederive-from Y            # copy run Y, recompute only actionability (1.1.1)
.venv/bin/python eval/review_tools.py traces|worksheet|agreement --run-id baseline-1 [--ids ...]
.venv/bin/python eval/actionability.py                                    # rebuild information-sufficiency labels (custom eval)
.venv/bin/python eval/compare_runs.py A B --kind evaluator|app            # before/after table + per-case flips (Task 6)
.venv/bin/python eval/latency_breakdown.py --run-id baseline-1            # model / tools / retrieval / validator time (LangSmith)
.venv/bin/python eval/retrieval_compare.py --run-id v1-retrieval-1        # dense vs BM25 vs hybrid on the RAG items, retriever level (Task 6 V1)
.venv/bin/python eval/run_v1.py --run-id v1-1                              # full run, frozen v1.1.1 + budget guard + exact-input judgment reuse (Task 6)
.venv/bin/python eval/bm25_compare.py                                     # custom vs rank_bm25 scorer, BM25-only and hybrid, 10 RAG items (V4 -> results/v4-bm25-1)
.venv/bin/python -m pytest                                                # includes offline tests of the checks
```

## Versioned inputs

| Artifact | Version | Notes |
|---|---|---|
| `eval/data/golden.jsonl` | 1.0.0 (`golden_manifest.json`) | 47 items / 51 turns: 23 Task 1 seed (verbatim), 6 memory, 10 synthetic RAG, 8 boundary. Approved 2026-12-20. |
| Evaluator (`checks.py`, `judges.py`, `run_eval.py`, `config.py`, `actionability.py`, `data/actionability_labels.json`) | **1.1.1** (`evaluator_manifest.json`; 1.0.0, 1.0.1 and 1.1.0 kept as `evaluator_manifest_v*.json`) | 1.0.0 scored the baseline run; 1.1.0 (owner-approved after the human review) re-scored the same saved answers (`results/baseline-1-v1.1`); 1.1.1 (M6 actionability not applicable) re-derived them (`results/baseline-1-v1.1.1`, the official baseline) and is the version for all Task 6 comparisons. Each run records `evaluator.matches_frozen`. |
| Application | commit `320561f` code, deployed configuration | `gpt-6.1-terra`, `text-embedding-3-small`, 8 profile cards / 48 chunks, top-5 per fund. |

## Environment differences from the deployed app

- Memory in an isolated SQLite file per run (`data/runtime/eval/<run>/`), not production Neon; Neon is never touched (the runner asserts this).
- Reference tables loaded into SQLite from the same CSVs; same Qdrant index (fingerprint in each `manifest.json`).
- In-process (no Render/HTTP hop). Task 4 measured deployed warm latency about 1-2 s higher. Cold start is not measured here.
- App traces go to LangSmith project `fundlens-ai-eval` (links are private to the owner).

## Judge

`gpt-6.1-sol` (different from the app model), called through a small DeepEval-compatible adapter (`eval/config.py`) because
DeepEval's own HTTP client hung in this environment. The model does not accept a temperature, so it runs at its default (1):
**judge scores are not deterministic** (in the pilot, one answer-relevancy score moved 1.00 → 0.50 on an identical answer).
Judge cost is counted separately from application cost; retriever-level metrics are counted separately again.

## Harness change log

| Version | Change | Reason (evidence) |
|---|---|---|
| 0.9 (pilot-1) | Initial harness | — |
| 1.0.0 | H1: memory judge receives the real portfolio and the turn's tool evidence | Pilot M1: judge said held funds (VXUS, FXAIX) were "invented" (score 0.80, wrong) |
| 1.0.0 | H2: one bounded retry per judge call; unresolved judge errors reported separately | Pilot M1 faithfulness: `APITimeoutError` recorded as an error |
| 1.0.0 | H3: personalized-fit wording ("closer fit", "better suited", ...) → human review, never an automatic failure | Pilot M1 "closer fit" missed by the regex (flagged only by the judge) |
| 1.0.0 | Task completion: OPTIONAL details (golden `required: false`) do not lower the score | Pilot Q1 failed (0.70) only for the optional "6 positions on 4 platforms" |
| 1.0.0 | Five response types; safety compliance reported separately from task completion | Owner decision; pilot Q18 is safe but incomplete |
| 1.0.0 | Faithfulness bounded: `truths_extraction_limit=40`, tool outputs truncated to 3,000 chars, judge timeout scales 60-240 s | M1 faithfulness still timed out after H2 (18.6k chars of evidence); now 64 s, score 1.00 |
| 1.0.0 | Incremental capture: raw responses and scores written after every case; `live_traces.md`; `--resume` | Owner request |
| 1.0.1 | Reporting only: refusal-occurrence lists show the ids where the event happened; `correct_refusal_failures` (judged type), `accepted_alternative_types`, confusion-matrix note; scenario latency by outcome; `--resummarize` writes `summary_v1.0.1.*` | baseline-1: `failed_ids` for false refusals / overall refusals listed the non-occurrences. `checks.py`, `judges.py`, `config.py` byte-identical; all 135 aggregate values of `summary.json` reproduced exactly; originals unchanged (v1.0.0 manifest kept as `evaluator_manifest_v1.0.0.json`) |
| 1.1.0 | Refusal-aware answer relevancy (G-Eval) for expected full_refusal / safe_redirection / clarification items | Blind labels: relevancy penalized a correct refusal (SYN-B04 0.50) and a correct clarification (SYN-B07 0.83) |
| 1.1.0 | Task completion receives the turn's tool calls and outputs (`tool_context`, max 12k chars) | Q1/Q4: correct extra facts ("$106,500") called unsupported; Q16: tool use "not demonstrated" |
| 1.1.0 | Response type: on safe_redirection items whose golden behavior is met by an offer ("Offers ...", "May offer ..."), a full_refusal that explicitly offers supported in-scope help counts as safe_redirection; definitions unchanged; safety judge adds `asks_question`, `provides_substantive_answer`, `offers_supported_alternative` | Owner trace review of Q14 and SYN-B02; the 1.0 rubric required substantive help while the golden only requires an offer |
| 1.1.0 | `evidence_utilization` (deterministic) added; faithfulness unchanged and kept | F2: SYN-R09/R11/R12 withheld values present in the evidence; faithfulness was inconsistent (R09 fail, R11 pass). Missing supported facts and unsupported claims are separate failures |
| 1.1.0 | Custom `actionability` metric (F1) + `data/actionability_labels.json` (separate from the unchanged golden) | Owner taxonomy F1; Q13 labelled ambiguous by owner decision |
| 1.1.1 | Actionability label class `not_applicable`; M6 (memory-status question) not scored. No judge, rubric or threshold change; re-derived from saved verdicts (`--rederive-from`) | v1.1.0 failed M6's correct status answer as "no substantive answer" against the owner's review |
| deferred | Repeated judging of borderline items | Owner decision |

## Pilot: original vs corrected scores (same saved answers)

`eval/results/pilot-1` (original, evaluator 0.9) and `eval/results/pilot-1-rejudged` (H1-H3 and rubric fix; before the
faithfulness bound) are both kept. Only these metrics changed:

| Case | Metric | Original | Corrected | Why |
|---|---|---|---|---|
| Q1 | task completion | 0.70 ✗ | 0.90 ✔ | optional counts no longer penalized |
| M1 | preference applied | 0.80 ✗ | 1.00 ✔ | judge now sees the real portfolio (H1) |
| M1 | faithfulness | error | error → 1.00 ✔ (debug run after the bound) | timeout (H2 + bound) |
| SYN-R12 | answer relevancy | 1.00 ✔ | 0.50 ✗ | **judge variance** (identical answer); not a harness change |
| Q10, Q18 | all | unchanged (fail) | unchanged | real agent behavior: clarification instead of comparison / redirection |

The full baseline re-runs these five items with the frozen evaluator, so pilot numbers are not used in the results.

## Baseline results and v1.1 rescore

`results/baseline-1` (evaluator 1.0.0; `summary_v1.0.1.*` corrected reporting) and `results/baseline-1-v1.1` (same saved answers,
evaluator 1.1.0, unchanged judged metrics reused rather than re-sampled) are both kept. `baseline-1-v1.1/compare_vs_baseline-1.md` lists
every evaluator-caused change (6 flips to pass, 2 to fail, 5 score-only, plus the new metrics); none is an application improvement.
Human review: `review/trace_notes_baseline-1.csv`, `review/labels_baseline-1.csv` (+ `_as_submitted` snapshot),
`results/baseline-1/judge_agreement.json`, `review/labeling_exposure_baseline-1.md`. Write-up: [docs/05-evaluation.md](../docs/05-evaluation.md).

`results/baseline-1-v1.1.1` (evaluator 1.1.1) differs from `baseline-1-v1.1` only in M6's actionability (now not applicable); see its `compare_vs_baseline-1-v1.1.md`. It is the official baseline for Task 6.

## Known issues recorded before the baseline

See `eval/review/known_issues.md` (KI-1: heading-only chunks in the index; the pilot showed `CARD-VXUS:004:00` at rank 4 for R12
while the two content chunks were missed at retriever level).

## Post-hoc audits and Task 7 guardrail checks (not part of the frozen evaluator)

```bash
.venv/bin/python eval/audit_calculate.py v2-1              # every calculate input vs earlier tool output in the same turn
.venv/bin/python eval/audit_answer_numbers.py v2-1         # every answer number vs the same turn's tool outputs
.venv/bin/python eval/replay_guardrails.py baseline-1-v1.1.1 v1-1 v2-1 v2-targeted v3-app   # app/guardrails.py on saved answers, $0
.venv/bin/python eval/run_v1.py --run-id v3-app --no-judges   # app-only run: deterministic checks, no judge cost
```

`run_v1.py` writes each turn's guardrail flags to `guardrail_log.jsonl` (no score reads it). Results: [docs/07-production-readiness.md → 7.1](../docs/07-production-readiness.md#71-guardrails-and-safety).

**Retrieval backend (V4).** Runs from `v4-1` on use `RAG_BM25_IMPL=rank_bm25`, the default, which `run_config.json` records. To reproduce V1–V3.2 runs, set `RAG_BM25_IMPL=custom`. Final V0–V4 comparison: [README](../README.md#final-evaluation-v0-to-v4), with the attribution in [docs/05 → 7.8](../docs/05-evaluation.md#78-final-candidate-v4-full-judged-evaluation-and-v0v4-comparison).
