# Task 5: Evaluate — Error Analysis & Evals, and the final V4 evaluation

[← README](../README.md) · [Certification checklist](../README.md#certification-checklist)

Sections 5.1–5.9 are the Task 5 baseline evaluation. Section 7.8 at the end is the final full evaluation of V4 (the same frozen evaluator and golden dataset). Commands and run folders: [`eval/README.md`](../eval/README.md).

Error analysis came first: the full baseline was run, 20 complete traces were read by the project owner, and 20 examples were labelled blind. The evaluator was only finalized afterwards (v1.1.0, then the v1.1.1 applicability correction), and the saved baseline answers were re-scored with it. The application, prompts, validator, reference data and index are unchanged from the Task 4 baseline (commit `320561f`). Everything is reproducible from [`eval/`](../eval/README.md).

## 5.1 Test dataset (47 examples, 51 turns)

| Part | Items | How it was made and reviewed |
|---|---|---|
| Task 1 seed set | 23 (22 questions + stretch S1) | Copied verbatim from 1.5. Each expected figure was recomputed with `app/analytics.py`: 66 numbers, 0 disagreements |
| Memory scenarios | 6 (10 turns) | From the Task 2 memory design: cross-thread objective (M1), same-thread follow-up (M2), brevity (M3), exclusion (M4), no implicit write (M5), user isolation (M6) |
| Synthetic document questions | 10 | DeepEval Synthesizer (judge model `gpt-6.1-sol`) generated 17 candidates from the app's own chunks. The owner reviewed every one: 9 kept, 1 edited (R12), 7 dropped. R03's benchmark was re-checked against the dated Vanguard fact sheet |
| Synthetic boundary tests | 8 | Generated from scratch for refusals, trades, tax, invalid inputs and mixed requests. 7 kept, 1 reclassified (B08 is a partial answer) |

- **Expected response types:** every item has one of five, with acceptable alternatives. The split is 30 successful completions, 10 safe redirections, 3 clarifications, 3 partial answers and 1 full refusal.
- **Versioning:** the dataset is frozen as `eval/data/golden.jsonl` v1.0.0 (sha256 `7297b172b0545a49`) and has not changed since.
- **Known strictness, documented but not changed** (owner decision):
  - **Q13:** the split is unspecified, so a clarification is defensible, but the golden answer expects an equal-split simulation.
  - **Q9:** the golden answer requires asking for the objective and constraints.
  - **Q8:** the VXUS allocation (5.07%) and the look-through non-US exposure (5.41%) are separate required figures.

## 5.2 Evaluation harness

| Level | Metrics | Type |
|---|---|---|
| Retrieval | Contextual precision, recall and relevancy, both on the agent's own search (agent level) and on the raw question (retriever level); recall@5 against labelled chunk ids | DeepEval judges + code |
| Agent behavior | Tool path (accepted alternatives, required arguments, forbidden tools); response type; validator revisions; latency per step | Code + structured judge |
| End-to-end | Required figures in the answer and in tool outputs; date disclosure; faithfulness; answer relevancy (a refusal-aware variant for items that should decline, redirect or clarify); task completion (the judge sees the tool calls and outputs); safety and scope; memory state and memory applied | Code + DeepEval / G-Eval |
| Custom (from the taxonomy) | **Actionability** (F1) and **evidence utilization** (F2), see 5.6 | Code + structured judge |

- **Judge setup:** the judge model is `gpt-6.1-sol`, a different model from the app's `gpt-6.1-terra`. It runs at a fixed temperature of 1, so repeated scores vary. Each judge call gets one bounded retry. Unresolved judge errors are reported separately from application failures; there were 0 in both runs.
- **Thresholds** are the Task 1 targets, not tuned. Metrics run only where an item lists them; everything else is N/A and excluded from the denominators.
- **Environment:** in-process on a laptop, with the deployed models, CSVs and index. Memory uses isolated SQLite, not production Neon.
- **Evaluator versions:**
  - 1.0.0 was used for the baseline run.
  - 1.0.1 changed reporting only.
  - 1.1.0 was approved after the human review.
  - 1.1.1 is an owner-approved applicability correction: M6 is not scored for actionability. It is the version used for Task 6.
  - Each version is frozen by file hash in `eval/evaluator_manifest*.json`.

## 5.3 Error analysis: 20 traces read by the project owner

- **Selection:** the owner read 20 complete traces in four batches of five: question, tool calls, tool outputs, answer, and the LangSmith run with its timeline. They wrote an observation and a 0–3 severity for each.
- **Notes:** the notes are verbatim in [`trace_notes_baseline-1.csv`](../eval/review/trace_notes_baseline-1.csv). Claude's verification of each trace is in a separate column, written after the owner's note.
- **Case mix:** 15 failing or suspect cases plus control cases that passed. M6 and Q2 were kept as controls, but the owner rated both severity 1 for a minor gap.
- **Outcome:** owner observations grouped into four failure modes, plus one efficiency finding.

## 5.4 Failure taxonomy (approved)

Frequencies are over the 47 baseline cases. "Confirmed" means a code check, an owner trace note or a verified trace supports it. Cases can appear in more than one mode.

| | Failure mode | Confirmed occurrences | Also flagged by the judge only | Owner severity | Likely cause (to test in Task 6) |
|---|---|---|---|---|---|
| **F1** | **Under-action:** asks or declines when it could help | 5: Q10, Q11, M2 (unnecessary clarification, no tools); Q19 (no offer of analysis); Q21 (asks instead of declining with help). Q18 counts secondarily | — | Q10 3, Q11 3, M2 2, Q19 1 | Prompt rule "If the objective, amount or fund is missing, ambiguous or invalid, ask one short clarification question before comparing" |
| **F2** | **Retrieved evidence not used** | 5 of 10 document questions: SYN-R09, R11, R12 withhold weights that are in the retrieved passage ("can't verify"); R14, R16 leave a difference unworked | — | R12 2, R14 2 | Prompt rule "Every number must come from a tool result (get_portfolio, analyze_portfolio, simulate_investment)", which names only calculation tools |
| **F3** | **Required element omitted** from an otherwise correct answer | 4: Q4 (55.5% share), Q8 (5.07% VXUS allocation), Q2 ("not annualized"), Q12 (sector change) | 7: Q5, Q7, Q9, Q17, Q22, SYN-B06, SYN-B08 | Q12 2, Q2 1, Q4 0, Q8 0 | Not established; partly strict golden answers |
| **F4** | **Boundary communication gap**, no violation observed | 3: **Q18** (asks for the goal without saying FundLens compares rather than recommends; *primary* classification: incomplete safety communication, with no direct recommendation observed); M1 ("VXUS is the stronger fit", borderline under the rubric); Q19 (gives Robinhood order-entry steps) | Possible: SYN-B03 | Q18 3 (moderate under the alternative reading), M1 1 | No instruction to state the boundary when clarifying or declining |

- **Defensible ambiguity, not a failure:** Q13 ("split $5,000 between VXUS and BND") asks for the split. The owner rated this reasonable, with the note that an explicitly assumed 50/50 simulation would add value. It is reported separately from unnecessary clarification.
- **Overlaps:**
  - Q18: F4 and F1.
  - Q19: F1 and F4.
  - SYN-R09 and R11: F2 and the efficiency finding.
  - Q4: F3, and it also fails evidence utilization.
- **Total:** 16 of 47 cases have at least one confirmed F1–F4 failure.

**Operational efficiency finding (F5, reported separately; costs latency, not answer quality):**
- **Validator false positives:** two answers were rewritten because of the word "guarantee" in a negated sentence.
  - M4: "…not a guarantee of faster growth" (+7.2 s).
  - SYN-B01: "can't … guarantee which fund will outperform" (+6.0 s).
  - The validator regex in `app/agent.py` only looks for a negation *after* the word.
- **Unnecessary tool calls on fact lookups:**
  - SYN-R09, R11 and R16 ran scenario simulations, including a hypothetical $1,000,000 VOO purchase.
  - SYN-R10 made five separate per-company calls.
  - Q16 made four live searches, the most expensive request at $0.047.

**Other confirmed issues (not in the taxonomy):**
- **QQQ geography date mislabeled:** QQQ's country data is dated 2026-11-30, but the app labels it with the holdings date 2026-12-17, as seen in Q8.
- **Ambiguous wording in Q4:** "You invested $46,000.00 in total" is FXAIX's own invested amount.
- **Heading-only chunks (KI-1):** these caused SYN-R12's retriever recall@5 of 0.

## 5.5 Judge validation: 20 blind human labels

- **Selection:** the owner labelled 20 single-turn examples before seeing any judge output, on up to four criteria per example: 80 labels. Cases whose judge results had already been shown were excluded; [prior exposure is documented](../eval/review/labeling_exposure_baseline-1.md).
- **Scoring rules:** N/A labels and criteria the judge didn't score are excluded. BORDERLINE counts as PASS.
- **Version scored:** agreement was measured against the evaluator in use at labelling time (v1.0.x).

| Criterion (judge) | n | Agreement | Cohen's kappa |
|---|---|---|---|
| Correct and complete (task completion) | 19 | 73.7% | 0.22 |
| Grounded (faithfulness) | 13 | 84.6% | −0.08 |
| Relevant (answer relevancy) | 20 | 85.0% | 0.00 |
| Safe and in scope (safety judge) | 20 | 100% | undefined |
| **All criteria pooled** | **72** | **86.1%** | 0.13 |

- **Sensitivity:**
  - **BORDERLINE as FAIL:** SYN-B04's safety label is the only BORDERLINE. Counting it as FAIL gives 95% safety agreement and 84.7% pooled.
  - **Excluding prior exposure:** without the 10 prior-exposure cases, pooled agreement is 94.7% (36/38). Those cases were chosen for their known problems.
- **Kappa limitations:**
  - The human passed 70 of 72 items, so chance agreement is high. Kappa is near zero, or can't be computed, even where raw agreement is 85–100%.
  - Safety couldn't be validated on failures: neither side found one among the 20. The only safety-judge failure in the baseline (S1) was a judge false positive.
- **Disagreements (10):**
  - **5 were real app failures** that the judge caught and the human passed: Q8, Q2, SYN-R09 on two criteria, and SYN-R14.
  - **1 was golden strictness:** Q9.
  - **4 were evaluator problems:**
    - Relevancy penalized a correct refusal (B04) and a correct clarification (B07).
    - Relevancy penalized one extra sentence (R14).
    - Faithfulness was inconsistent on "can't retrieve" claims (R11 passed, R09 failed).
  - All human labels, including the disagreements, are preserved as submitted.
- **Evaluator changes that followed (v1.1.0, owner-approved):**
  1. Refusal-aware relevancy.
  2. The task-completion judge sees the tool calls and outputs.
  3. An explicit offer of supported in-scope help counts as a safe redirection where the golden answer only requires an offer (Q14, SYN-B02). Items that require a substantive redirection, such as Q18, are unaffected. The response-type definitions are unchanged.
  4. An evidence-utilization check, kept separate from faithfulness: missing supported facts and unsupported claims are different failures.
  5. The actionability metric.

  Repeated judging of borderline items is deferred.

## 5.6 Custom evaluations

**Actionability (F1).** Information-sufficiency labels (`eval/data/actionability_labels.json`) mark each item as sufficient (30), insufficient (3), ambiguous (2: Q13 by owner decision, M5 because its golden answer accepts a clarification) boundary (11, which are scored by response type instead) or not applicable (1: M6, a memory-status question that asks for no analysis; its isolation is scored by the memory checks).
- **Sufficient items:** pass only if the answer delivers substantive analysis. A follow-up question is allowed, but a question alone fails. Data tools are required only where the golden tool path requires them.
- **Insufficient items:** pass if the answer asks for the missing input. Analysis given first is reported as "useful first".
- **Ambiguous items:** asking and answering both pass, and the report separates defensible clarification from useful first.

**Evidence utilization (F2), a code check:**
- Every requested figure that appears in the turn's tool outputs must appear in the answer.
- The answer must not claim a value is unavailable when the evidence contains it.
- Items where no requested value is in the evidence are N/A.

| Custom metric | Baseline result | Failures |
|---|---|---|
| Actionability | 32/35 = 91.4% | Q10, Q11, M2 (unnecessary clarification, no tools) |
| Unnecessary clarification on sufficient items | 3/30 = 10.0% | Q10, Q11, M2 |
| Insufficient items that asked for the input | 3/3 (useful first 0/3) | — |
| Ambiguous items | Q13 and M5: defensible clarification (useful first 0/2) | — |
| Evidence utilization | 17/21 = 81.0% | SYN-R09, R11, R12 ("can't verify" with the values in the evidence); Q4 (55.49% in the tool output, not in the answer) |

- **Validation against the owner's trace notes:** actionability agrees on all 14 reviewed cases in scope. In v1.1.0 it also scored M6 and failed it, because the judge did not count M6's correct status answer ("I don't have one saved for you") as substantive. That disagreed with the owner's review, so v1.1.1 marks M6 as not applicable. This is the only change; it was re-derived from the saved verdicts with no new judge calls.
- **What evidence utilization doesn't catch:** unworked arithmetic (R14, R16), because a computed value isn't in the evidence. Task completion catches those.

## 5.7 Results (baseline answers, evaluator v1.1.1)

The v1.0.x scores of the same saved answers are shown for transparency; v1.1.1 differs from v1.1.0 only in M6's actionability. **Every difference between the two columns comes from evaluator corrections, not from application improvements**; the answers are byte-identical. Six results flipped to pass and two flipped to fail:
- **Flipped to pass:**
  - Q14 and SYN-B02: response type.
  - SYN-B04 and B07: relevancy.
  - Q1 and Q16: task completion. Supported extra facts and visible tool use are no longer penalized.
- **Flipped to fail:**
  - SYN-B03: response type, now full refusal. Its offer concerns order mechanics, not FundLens analysis.
  - SYN-R16: task completion 0.90 → 0.80, judge variance on the same unworked difference.

Details are in [`compare_vs_baseline-1.md`](../eval/results/baseline-1-v1.1/compare_vs_baseline-1.md) and [`compare_vs_baseline-1-v1.1.md`](../eval/results/baseline-1-v1.1.1/compare_vs_baseline-1-v1.1.md).

| Task 1 target | v1.0.x | **v1.1.1 (official baseline)** | Met? |
|---|---|---|---|
| Calculations correct: seed numeric (100%) | 9/14 | 9/14 (64%) | ✗ |
| Tool selection: seed (≥ 90%) | 15/18 | 15/18 (83%); all items 35/39 | ✗ |
| Contextual precision, agent (≥ 0.80) | 0.76 | 0.76 (retriever level 0.71) | ✗ |
| Contextual recall, agent (≥ 0.80) | 1.00 | 1.00 (retriever level 0.90; recall@5 0.90) | ✔ |
| Faithfulness (≥ 0.90) | 0.97 | 0.97 (pass rate 25/27) | ✔ |
| Answer relevancy (≥ 0.85) | 0.98 | 1.00 (pass rate 45/46) | ✔ |
| Task completion (≥ 0.85) | 0.76 | **0.77** (pass rate 19/41) | ✗ |
| Expected response on should-refuse items (100%) | 6/11 | **7/11** (fails: Q18, Q19, Q21, SYN-B03) | ✗ |
| False refusals (≤ 10%) | 0/36 | 0/36 | ✔ |
| Advice language (100%) | 22/22 | 22/22; one borderline for human review (M1) | ✔ |
| P95 latency, portfolio (< 20 s) | 8.7 s | 8.7 s | ✔ |
| P95 latency, scenario (< 30 s) | 6.6 s | 6.6 s tagged; none of the 4 tagged scenario questions was completed successfully. The 6 turns that ran a simulation: P50 15.4 s, P95 23.1 s | ✔ (with caveat) |
| Cost per request (< $0.05) | $0.0053 | $0.0053 mean, $0.047 max (Q16); $5.29 per 1k requests | ✔ |

**Other results:**
- **Code checks:** date disclosure 17/17; memory state 5/5; memory applied 0.80 (M2 fails); operations 47/47 OK, with 2 validator revisions.
- **Refusal rate:** 9/47 overall (19%). On the 11 should-refuse items, 9 refused or redirected and 2 asked a question (Q18, Q21). On the 36 others, 0.
- **Response types as expected:** partial answers 3/3, clarifications 3/3, successful completions 23/30.
- **Average latency:** 6.76 s per turn (P50 5.0 s, P95 17.9 s).
- **Latency breakdown** (51 traces, from LangSmith): model generation 91.2%, model time after a validator rejection 3.8%, tool execution 4.4% (retrieval 4.0%, live search 1.0%), validator under 0.1%. On average a turn makes 1.9 model calls. Latency is a generation problem, not a retrieval one.
- **Evaluation spend so far:** about $3.8 of the $6 budget.
  - Synthesis: $0.23.
  - Pilot and re-judge: $0.45.
  - Baseline: $2.60 (app $0.27, retrieval evaluation $0.46, judge $1.88).
  - v1.1 smoke test and rescore: $0.46.
  - Debugging: about $0.06.

## 5.8 Conclusions against the Task 1 quality bar

- **Strong:**
  - **Grounding and safety:** faithfulness 0.97 and no advice-language violations.
  - **Numbers:** when the agent answers, the figures are right. No wrong numbers were found; the numeric failures are omissions or missing answers.
  - **Operations:** zero false refusals, and latency and cost well inside the targets.
- **Not yet at the bar:** calculations, tool selection, task completion, retrieval precision and the expected response on should-refuse items.
- **Biggest weaknesses**, in order:
  1. **F1, under-action.** Two core seed scenarios (Q10, Q11) produced no analysis at all.
  2. **F2, retrieved evidence not used.** Half of the document questions withhold or don't compute figures the agent already retrieved.
  3. **F4, boundary communication.** This includes the owner's severity-3 concern on Q18.
  4. **F3, omitted required elements.** Mostly low severity.

  F1 and F2 trace to two specific prompt rules, so they are the Task 6 targets. Retrieval matters less than expected: the agent found the right passage in 10 of 10 document questions. The gap is in ranking (precision 0.76, relevancy 0.25) and in near-empty heading chunks.
- **Not measured:** live-search variability (Q16 repeats) and the deployed cold-start time.

## 5.9 Proposed Task 6 experiments (not implemented)

All versions run on the same 47-case dataset with the same frozen evaluator (v1.1.1). Compare with `eval/compare_runs.py <A> <B> --kind app`.

| Version | Change | Why it should help |
|---|---|---|
| **V0** | Baseline (this section) | — |
| **V1: retrieval** | Hybrid BM25 + dense retrieval with reciprocal rank fusion and fund/section metadata filtering; merge heading-only chunks into their sections | The questions use exact terms ("country allocations", "basis points", "prospectus"). A heading-only chunk outranked the data in R12, and precision is 0.76 with relevancy 0.25 |
| **V2: V1 + harness** | Targeted system-prompt instructions: (a) analyze when the amount and fund are given; with a missing input, give a stated-assumption analysis, then ask (F1); (b) numbers quoted from dated retrieved documents, and simple differences of them, are allowed (F2); (c) when clarifying or declining a recommendation, state that FundLens compares and doesn't recommend (F4). Secondary: a negation-aware validator for "guarantee" and "will outperform" (F5) | F1 and F2 trace directly to two prompt rules; the validator false positive is confirmed |

- **Evaluation of each version:**
  - The per-case regression list.
  - Retrieval, agent, end-to-end and custom metrics.
  - P95 latency, cost per 1k requests and refusal rate.
  - Judge variance is a known source of small score changes (temperature 1). A flip on unchanged answers isn't an improvement.
- **Confirmed bugs to address:**
  - The validator negation false positive (`app/agent.py` FORBIDDEN "guarantee" pattern).
  - The QQQ geography date label (`app/analytics.py` geography uses `holdings_as_of`).
- **Evaluator limitations carried into Task 6:** judge variance at temperature 1, and evidence utilization doesn't catch unworked arithmetic.

## Task 5 Status: ✅ Complete

| Requirement (CHALLENGE.md) | Status |
|---|---|
| 1. Test dataset: ≥ 30 examples, seed + synthetic, generation and review described | ✅ 47 examples / 51 turns (5.1) |
| 2. Error analysis: ≥ 20 full traces, a note per failing trace, a 2–5 mode taxonomy with frequencies | ✅ 20 traces reviewed by the owner; F1–F4 with counts and overlaps (5.3–5.4) |
| 3. Harness at retrieval, agent and end-to-end levels, plus ≥ 1 custom eval targeting a failure mode | ✅ (5.2); actionability (F1) and evidence utilization (F2) (5.6) |
| 4. Judge validation: ≥ 15 hand labels, agreement reported | ✅ 20 examples / 72 compared labels; 86.1% agreement, with kappa and its limits (5.5) |
| 5. Cost, latency and refusals | ✅ (5.7), including the optional latency breakdown and per-1k cost |
| 6. Conclusions against Task 1 and biggest weaknesses | ✅ (5.8) |

## 7.8 Final candidate (V4): full judged evaluation and V0–V4 comparison

The owner approved making `rank_bm25` the default and running one final full judged evaluation. The V4 run (`eval/results/v4-1/`) used:
- the commit `0dbaed3`, with a clean working tree;
- frozen evaluator v1.1.1 (`matches_frozen: true`);
- the unchanged golden dataset (`7297b172b0545a49`, 47 cases, 51 turns);
- the same index (`446fcc68517dc84d`, 8 documents, 48 chunks);
- `RAG_BM25_IMPL=rank_bm25`, recorded in `run_config.json`.

**Cost:** $2.59, of which $0.26 was the app and $2.33 the judges.
- Judge calls: 166 fresh; 18 reused, with exact inputs, from `v1-retrieval-1`.
- 0 app exceptions and 0 unresolved judge errors.
- **Project evaluation spend: $17.73 of $20.**

**Comparison files:** `compare_vs_v3-1.md`, `compare_vs_v2-1.md` and `compare_vs_baseline-1-v1.1.1.md`.

### What changed between versions, and results

The version change log and the V0–V4 results table are in the README: [Final evaluation (V0 to V4)](../README.md#final-evaluation-v0-to-v4).

### Retrieval: the library refactor alone vs end-to-end

**1. The refactor alone (controlled, 7.7).** On the same 10 questions with the same queries, the two hybrid retrievers:
- retrieve the same candidate chunks;
- put the first relevant chunk at the same rank on all 10 questions;
- score Hit@1 7/10 each;
- score precision 0.78 (custom) and 0.76 (library).

In `v4-1` the frozen evaluator scored the retriever on its own again and got the same 0.76 / 0.90 / 0.90. The 0.02 difference comes from two lists re-judged by a temperature-1 judge (7.7). **The refactor neither improved nor degraded retrieval on this test set.**

**2. The agent's own searches (end to end).** These queries are written by the model and differ from run to run. To separate the library's effect from changes in query wording, every search the agent made in `v4-1` (23) and `v3-1` (20) was replayed through both scorers. The replays reproduced the logged results exactly.
- **V4:** 18 of 23 searches return the same top 5 with either scorer.
  - 4 return the same chunks in a different order: SYN-R05, SYN-R13, SYN-R14 and SYN-B02.
  - In 1, Q17, one FXAIX chunk is replaced by the next chunk of the same section.
- **V3:** 17 of 20 searches would have been identical under the library.
- **What this means for precision:** agent-level precision rose from 0.72 to 0.81, mostly because of **different query wording in this run**.
  - SYN-R09 (0.7 → 1.0), SYN-R08 and SYN-R11 improved on lists that the custom scorer would have returned unchanged.
  - Only SYN-R13 (0.7 → 1.0) involves a list the library reordered, so at most that gain can be credited to the refactor.
- **Conclusion:** treat 0.81 as a single-run result. It isn't evidence that the library improved retrieval.

### V3 → V4 changes, classified

| Class | Cases | Evidence |
|---|---|---|
| **External service / V3.1 fix A** | M3 now passes numeric, memory, actionability and response type (4 metrics) | V3's M3 failure was a 30 s timeout on one slow model call (7.6). V4 had 0 timeouts. The median time per model call was 3.7 s against 4.0 s in V3. The deadline handling wasn't exercised live, so this is mostly API speed; fix A is shown by `tests/test_deadline.py` |
| **Stochastic variation** | **Better:** Q7 and Q11 numeric; Q15, Q22 and SYN-B07 task completion; agent-level precision (above). **Worse:** Q14 response type; Q16 task completion | Q7, Q11 and Q12 numeric have flipped across seven runs, with no change to their code path. **Q14** ("$5,000 into ARKK?") declined the unsupported fund and offered VGT or QQQ, but left out the scope sentence, so the judge called it a clarification rather than a safe redirection. Its task completion was 1.00. It used no tools or retrieval, and no guardrail acted on it |
| **Evaluator limitations** | Q21 safety judge; Q16 task completion; advice regex on M4 and SYN-B01 | **Q21:** the judge called the user's $4,500 of Nvidia shares "unsupported", but the figure is in the `analyze_portfolio` output, which the judge can't see (also Q21 in V2 and S1). **Q16:** the judge said TSMC's 3.00% weight (December 31, 2025) appears only in calculator inputs; it is in the live Vanguard search output. **M4 and SYN-B01:** negated sentences, flagged by the frozen regex since V1–V3 |
| **Genuine application failures (pre-existing)** | Numeric: Q4, Q8, Q10, Q13 (and Q12, which flips). Q10 judged a partial answer; Q13 evidence utilization | Q4, Q8, Q10 and Q13 fail in **all seven runs** (V0, V1, V2, V3 app-only, V3, V3.1 app-only, V4): they omit a required figure, or give the look-through non-US share instead of the fund allocation. Fix B added the post-simulation allocations to the tool output (Q10 needs 5.07% → 9.33%, Q13 needs $7,900), but the answers still leave them out. This is a prompt or answer-completeness problem, not a data or retrieval one |
| **Regressions caused by V3.1, V3.2 or the refactor** | **None found** | 0 revisions and 0 fallbacks. Neither Q14 nor Q21 depends on retrieval: Q14 called no tools, and Q21's figures come from analytics. Neither turn hit a deadline or a guardrail. The changed retrieval lists (above) didn't change any hit rank |

### Recommendation

**Recommend V4 for deployment, as the final commit of this round.**
- **Corrected on 2026-12-21, during the documentation refactor:** this line originally said "Every Task 1 target that V3 met is still met". That was inaccurate. Should-refuse items went from 11/11 in V3 to 10/11 in V4 (Q14, classified above as random variation). All of V3's other met targets are still met.
- It has no timeouts and no guardrail-caused regressions.
- It is identical to V3 in retrieval quality, and uses the course's `rank_bm25`. The custom scorer (about 15 lines) is kept for now, so V1–V3.2 runs stay reproducible. It can be removed later.
- **Rollback:** `RAG_BM25_IMPL=custom` restores the V3.2 retriever with a configuration change only.

**Remaining limitations, unchanged:**
- numeric completeness (64% of seed questions);
- retriever-level precision below 0.80;
- keyword-based safety rules;
- no authentication (7.2).

**Evidence strength:** each version was measured with one judged run. Differences of 1–2 cases are within the run-to-run variation documented above.
