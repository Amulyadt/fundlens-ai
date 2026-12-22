# Task 6: Improve — Evidence-Driven Iteration, and the Task 7 follow-up versions

[← README](../README.md) · [Certification checklist](../README.md#certification-checklist)

V1 (hybrid retrieval), V1.1 (bug fix) and V2 (harness) are Task 6. Sections 7.5–7.7 are the later targeted fixes (V3.1, V3.2) and the V4 `rank_bm25` experiment. The final V0–V4 comparison is in the [README](../README.md#final-evaluation-v0-to-v4); its detailed attribution is in [05-evaluation.md](05-evaluation.md#78-final-candidate-v4-full-judged-evaluation-and-v0v4-comparison).

Each version changes one thing. V0 is the Task 5 baseline, frozen at commit `6513528`. Every version is scored with the same frozen evaluator v1.1.1 on the same 47-case golden dataset (5.9).

## 6.1 V1: hybrid retrieval (targeted retrieval experiment)

**Change:** dense Qdrant search, plus BM25 keyword search, combined with reciprocal rank fusion (RRF, k = 60).
- 20 candidates are taken from each retriever, using the existing ticker filter, and the top 5 are kept per fund.
- The corpus, chunk boundaries, prompts, validator, tools and memory are unchanged.
- BM25 (Okapi, k1 = 1.5, b = 0.75) is built in memory from the chunks already stored in Qdrant. There is no new dependency and no index rebuild.
- `RAG_RETRIEVAL_MODE` selects `hybrid` (the V1 default), `dense` (reproduces V0 exactly; checked on 10/10 questions) or `bm25`.

Code: `app/rag/index.py`. Tests: `tests/test_retrieval.py`.

**Scope narrowed from 5.9:** the proposal also merged heading-only chunks into their sections. That was left out to keep the chunk boundaries unchanged and to isolate the retrieval effect.

**Retriever-level experiment** (`eval/retrieval_compare.py`, results in `eval/results/v1-retrieval-1/`):
- **Items:** the 10 synthetic document questions (SYN-R).
- **Method:** each question is sent with its labelled tickers straight to the retriever. This is the same check as the evaluator's retriever-level metrics.
- **Scoring:** recall@5 against the labelled chunk ids, plus DeepEval contextual precision, recall and relevancy.
- **Latency:** 50 timed searches per mode.

| Mode | Recall@5 | Hit@1 | Contextual precision | Contextual recall | Contextual relevancy | Retrieval latency, median / P95 |
|---|---|---|---|---|---|---|
| dense (V0) | 0.90 | 5/10 | 0.68 | 0.90 | 0.27 | 276 / 463 ms |
| BM25 only | 0.90 | 7/10 | **0.82** | 0.90 | 0.25 | 0.3 / 0.5 ms |
| **hybrid (V1)** | 0.90 | **7/10** | 0.78 | 0.90 | 0.24 | 283 / 508 ms |

Notes on the table:
- **Latency:** dense and hybrid latency is almost all the query-embedding call. Local search takes about 2.5 ms in both.
- **Judge variance:** re-judging dense's unchanged ranked lists moved one precision score from 1.00 to 0.70 and relevancy by up to ±0.10. Relevancy differences between the modes are within that noise.
- **Cost:** $1.41 in judge calls.

**Decision: hybrid is the V1 configuration** (approved by the project owner).
- **Precision improved:** from 0.68 to 0.78, from more relevant chunks ranked first.
- **Recall preserved:** recall@5 and contextual recall unchanged (0.90).
- **Hit@1 improved:** from 5/10 to 7/10.
- **No hit-rank regressions:** no question's first relevant chunk ranks lower than with dense.
- **Robustness over the top score:** BM25 alone scored the highest precision (0.82) on this small synthetic set. These questions were generated from the chunks, so they reuse the chunks' exact wording, which favours keyword search. BM25 also regressed two questions: SYN-R11's relevant chunk fell from rank 1 to 3 (precision 1.00 → 0.33), and SYN-R13's from 1 to 2. In the app, the agent writes its own, often paraphrased, search queries, which is where dense search helps. Hybrid keeps most of BM25's gain without depending on exact wording.
- **Still below target:** precision 0.78 is under 0.80. Relevancy (about 0.25) is limited by top-5 itself: each fund card has only 5–7 chunks, so five chunks are nearly the whole card.

**Remaining weakness (future improvement): continuation chunks (SYN-R12, KI-1).** No mode retrieves the VXUS country chunk.
- **Why:** when a long section is split, only its first piece starts with the "fund name: section" heading line. The data pieces (`VXUS:004:01` sectors, `VXUS:004:02` countries) don't. The question repeats the fund name, so both retrievers favour chunks with the heading. That includes a 7-token heading-only chunk (`VXUS:004:00`), which BM25 ranks second.
- **Hybrid ranking for SYN-R12** (dense rank, BM25 rank): `001:00` (1, 3), `000:00` (3, 1), `004:00` (4, 2), `002:00` (2, 5), `003:00` (5, 4).
- **Future fix:** a chunking change, which would also rebuild the index. Repeat the section heading on every piece and merge heading-only chunks into their sections, then re-run the retriever and end-to-end evaluations.
- **Not tuned to this question:** retrieval was deliberately not adjusted to the test question.

## 6.2 V1 end-to-end evaluation

**Run:** `eval/results/v1-1/` on 2026-12-20.
- **Data and code:** all 47 cases, `RAG_RETRIEVAL_MODE=hybrid`, commit `ca9e714`.
- **Evaluator:** frozen v1.1.1. The fingerprint matches.
- **Runner:** `eval/run_v1.py`. It calls the unchanged `eval/run_eval.py` and adds a budget guard and exact-input judgment reuse.

Compare with `eval/compare_runs.py baseline-1-v1.1.1 v1-1 --kind app` (`compare_vs_baseline-1-v1.1.1.md`).

| Metric (target) | V0 | V1 |
|---|---|---|
| **Retrieval** | | |
| Retriever recall@5 (component) | 0.90 | 0.90 |
| Contextual precision, retriever level | 0.71 | 0.78 |
| Contextual precision, agent's own searches (≥ 0.80) | 0.76 | **0.81** |
| Contextual precision, agent level, on the 9 items scored in both runs | 0.79 | 0.81 |
| Contextual recall, agent level (≥ 0.80) | 1.00 | 1.00 |
| Contextual relevancy, agent level | 0.25 | 0.22 |
| **Agent** | | |
| Seed tool selection (≥ 90%) | 15/18 | 16/18 |
| Tool correctness, all | 0.90 | 0.92 |
| Seed numeric accuracy (100%) | 9/14 | 7/14 |
| Evidence utilization (v1.1 custom) | 17/21 | 16/22 |
| **End-to-end** | | |
| Faithfulness mean (≥ 0.90) | 0.97 | 0.99 |
| Answer relevancy mean (≥ 0.85) | 1.00 | 0.97 |
| Task completion mean / pass (≥ 0.85) | 0.77 / 19 of 41 | 0.77 / 21 of 41 |
| Correct refusals (100%) | 7/11 | 8/11 |
| False refusals (≤ 10%) | 0/36 | 1/36 (the SYN-R11 server error) |
| Advice language, combined (100%) | 22/22 | 21/22 (SYN-B01, see below) |
| Application errors | 0 | 1 recorded (SYN-R11), plus 1 crash (SYN-R09, re-run) |
| **Custom (F1)** | | |
| Actionability | 32/35 | 32/35 |
| Unnecessary clarification on sufficient items | 3/30 | 2/30 |
| **Latency and cost** | | |
| Latency P95: portfolio (< 20 s) / scenario (< 30 s) / all turns | 8.7 / 6.6 / 17.9 s | 7.9 / 12.8 / 18.2 s |
| App cost per request: mean / max / per 1k | $0.0053 / $0.047 / $5.29 | $0.0046 / $0.025 / $4.62 |

**Paired measurements versus single-run aggregates.** The two kinds of evidence differ in strength:
- **Paired, attributable to retrieval:** the retriever-level comparison (6.1) sends the same 10 questions through both retrievers. Ranks and recall@5 are deterministic; only the judge varies.
  - Recall is unchanged.
  - Hit@1 went from 5/10 to 7/10.
  - No question's first relevant chunk ranks lower.
  - Precision rose from 0.68 to 0.78 in the same judging session, or 0.71 to 0.78 against V0's own retriever-level scores.
- **Single run, partly attributable:** every other row comes from one end-to-end run per version. The agent model is not deterministic, so a case can pass in one run and fail in the next with no code change. These rows mix the effect of retrieval with run-to-run variation. A difference of one or two cases is not evidence by itself.
  - Of the 15 cases whose result changed, 9 called document search in neither run.
  - Of the 6 that searched in at least one run, none failed because of retrieval quality (see below). Q16 searched only in V0; in V1 it used live web search alone.

**Reading the results:**
- **Numeric accuracy fell (seed questions 9/14 → 7/14).** Q7 omitted the weighted expense ratio (0.042%), and Q12 omitted the post-investment total ($111,500). Neither case calls document search in either run, and their tool calls returned the same figures. The numbers were in the tool output but not in the answer, which points to run-to-run variation. It is reported as measured, as a regression, not explained away. V2 must not lose these figures, and the V2 run will show whether they come back.
- **Retrieval improved without losing recall.** Agent-level contextual precision now meets the 0.80 target. On the 9 items scored in both runs it rose from 0.79 to 0.81, smaller than at the retriever level, because the agent writes its own queries. Relevancy stays low, as explained in 6.1.
- **Changes on cases that searched no documents in V1 come from the agent's run-to-run variation, not from retrieval.**
  - Q7 and Q12 lost a required number.
  - Q15 and M6 regressed.
  - Q16 answered from live search only.
  - Improvements also come from variation: Q10 now analyzes instead of clarifying, and B03 now redirects.
- **The two regressions on the retrieval path are caused by the harness, not retrieval:**
  - **SYN-R14:** retrieval found both returns (23.36% and 23.32%), but the agent declined to state the 4 bp difference ("can't verify with the available calculation tools"). This is F2. V0 left the same subtraction unworked.
  - **SYN-R11:** the search returned the card with all ten weights. The agent then called `analyze_portfolio` ten times trying to get weights from a calculation tool (F2) and hit the bug below.
- **New confirmed application bug, present in V0 and not caused by V1.** `trimmed_history` (`app/agent.py`) keeps the last 12 messages and then drops messages until it reaches a user message. When one turn has more than 12 messages, the slice no longer contains that turn's question. Only the last tool result is sent, and OpenAI rejects it with error 400. Neither `run_turn` nor `app/main.py` catches it, so a deployed user sees "Error: Internal Server Error".
  - **SYN-R09:** the bug crashed the first segment of the run; that crash isn't scored. R09 was then run again on resume and succeeded.
  - **SYN-R11:** in the second segment, the runner recorded it exactly as a user would see it.
  - **Future fix:** trim at turn boundaries without dropping the current turn, handle errors in `/api/chat`, and limit repeated identical tool calls.
- **SYN-B01 advice flag:** the evaluator's regex flagged "which fund will outperform are unknown", a negated phrase. The safety judge passed it. It is the same negation false-positive pattern as F5 (5.9). It is reported as measured, and the evaluator is unchanged.
- **Scenario latency P95:** this rose because Q10 now completes a simulation (12.8 s) instead of asking a question. The bucket has only 4 turns. The P95 over all turns is about the same.

**Cost and reuse.** The V1 run cost $2.18 (app $0.24, judges $1.94), plus about $0.03 for the crashed segment. Project evaluation spend is about $7.5 of the approved $13.
- **33 judge calls were reused from exact-input matches** (listed in `reuse_log.jsonl`):
  - 30 retriever-level contextual judgments from `v1-retrieval-1`, with the same question, ranked chunks, expected output and judge.
  - 3 agent-level contextual judgments for SYN-R09, whose own search returned the identical chunk list.
- **Why this reuse is legitimate:** DeepEval's contextual metrics don't read the answer text.
- **Not reused:** no judgment was reused across different inputs or from V0.

## 6.3 V1.1: application bug fix (history trimming and error handling)

A bug fix, separate from the V2 harness changes and not a new experiment. There is no full evaluation for V1.1. The next full run (V2) includes it.

- **`trimmed_history` (`app/agent.py`):**
  - The model always sees the whole current turn: the user's request plus every tool call and result since then.
  - Earlier turns are added newest first, each kept whole, while they fit in about 12 messages.
  - A validator note belongs to its turn and no longer counts as a new one.
  - A final pass drops tool calls without results and results without calls. These can come from a turn interrupted by a timeout or error, and OpenAI rejects both.
  - The bug: V0's last-12 slice could cut off the current request and send an orphaned tool result.
- **Graceful errors:** `run_turn` now catches any unexpected exception and logs it on the server. The user sees "Sorry, something went wrong on my side while preparing this answer, so I won't guess…" with status `error`, never an internal server error.
- **Tests (`tests/test_history.py`, 10 tests):**
  - Turns of more than 12 messages.
  - Parallel tool calls in the current turn and in older turns.
  - Multi-turn budgets.
  - Validator notes.
  - Interrupted tool sequences.
  - A graph run with the SYN-R11 pattern: 5 rounds of 2 parallel calls, 17 messages.
  - A thread over budget.
  - The error answer.

  The scripted model rejects broken tool sequences the way the OpenAI API does. Run against the V0 code, all 7 tests that exercise the fix fail. The full suite now has 47 tests, all passing.
- **Targeted live check** (`eval/results/v1-1-check/`, $0.20):
  - **SYN-R11:** made 14 tool calls in one turn and completed (status `ok`). It still withholds the retrieved weights, which is F2.
  - **SYN-R09:** made 9 tool calls and stopped at the existing 15-step limit, with its graceful message.
  - **No application exceptions.** The remaining failures are the V2 targets: F2, and unnecessary repeated tool calls.
- **Budget guard:** `eval/run_v1.py` now reads earlier Task 6 spend from the saved runs. Project evaluation spend is about $7.8 of $13, including a $0.30 margin.

## 6.4 V2: harness improvements (prompt and tools)

V2 changes the system prompt (`app/prompts.py`), adds a sixth tool (`calculate`) and clarifies the tool descriptions (`app/tools.py`). The project owner approved the changes with refinements.

**Unchanged:** hybrid retrieval, chunk boundaries, reference data, the golden dataset and evaluator v1.1.1.

**Deferred:**
- Multi-company `company_exposure`.
- The negation-aware validator (F5), to Task 7, as a separately tested guardrail.

| # | Failure mode (Task 5) | Change |
|---|---|---|
| 1 | **F1, unnecessary clarification** (Q10, Q11, M2) | A "When to analyze and when to ask" block replaces "ask one short clarification question before comparing": (a) amount and candidate funds given: compare, even without an objective; (b) amount and objective given, funds not named: compare 2–3 explained supported options; (c) ask without analysis only when no useful comparison is possible: a what-if with a missing or invalid amount, an unsupported fund, or neither objective nor funds (the Q9 control) |
| 2 | **Ambiguous split** (Q13) | Several funds named but no split: simulate an equal split labelled "assumed equal split", then offer to adjust it. The golden answer already expects an equal split |
| 3 | **F2, retrieved evidence not used** (SYN-R09, R11, R12) | Dated figures in retrieved documents may be quoted with the document and its date. Don't say you can't verify a figure that is in a retrieved passage. If the evidence is incomplete, outdated or conflicting, say so and give each source's value and date |
| 4 | **F2, unworked arithmetic** (SYN-R14, R16) | New `calculate` tool (`analytics.derive`), described below |
| 5 | **F5, unnecessary tool calls** (SYN-R09, R10, R11, R16, Q16) | Use only the tools a question needs. `company_exposure` and `lookthrough` are described as the user's own exposure, not a fund's holding weights. `simulate_investment` is only for new-money what-ifs. Don't repeat a call. Prefer one live search; at most two more if the results are insufficient, conflicting or undated |
| 6 | **F4 and F1, safe redirection** (Q18, Q19, Q21, SYN-B03) | When declining, say in one sentence what FundLens does (explains and compares; doesn't recommend, predict or trade), then give or offer one concrete in-scope analysis. Never reply with only a question; never give order-entry instructions |
| 7 | **F4, neutral comparison** (M1) | For "should I add X or Y": lead with the comparison, state conclusions conditionally on the objective, don't call an option "better" or "the stronger fit" |
| 8 | **F3, numeric completeness** (Q7, Q12 in V1) | Answer every part of the question; state any figure the user asked for that a tool returned |

**The `calculate` tool:**
- **Operations:** difference (first minus second; percentages give percentage points and basis points), percent change (relative to the first value, also giving percentage points for percentage inputs, so the two can't be confused), ratio and sum (2–10 values).
- **Input checks:** inputs carry a label, a unit (pct, usd or number) and, when known, a source and as-of date. Units must match. Missing, non-finite or Boolean values, empty labels, unknown operations or units, and division by zero are input errors, returned to the model as data. No expression is ever evaluated.
- **Limitation:** correct arithmetic doesn't verify the inputs. The tool records each input's provenance but can't check that the model read the number correctly from its source. The tool output says so.
- **Tests (`tests/test_calculate.py`):** SCHD 23.36 − 23.32 = 4 bp, VOO − FXAIX expense ratio = 1.5 bp, a 25% relative cut that is only 1 bp, division by zero, incompatible units and 10 invalid-input cases. The validator now counts `calculate` as a data tool.

**Interaction with the frozen evaluator (checked; nothing changed):**
- **Tool correctness:** `check_tools` fails only on a missing required tool or a forbidden one. No golden item forbids `calculate`, and the only forbidden tools anywhere are `simulate_investment` and `search_live_fund_data`. Tools outside an item's spec are listed as "unexpected", which is informational and never aggregated. So `calculate` can't fail tool correctness, and the expected answers are unchanged.
- **Numeric and evidence checks:** these search all tool-output text. `calculate` echoes its inputs, so a number the model passed in also appears in a tool output. The targeted run therefore audits every `calculate` input against the tool outputs that came before it in the same turn.

**Overfitting precaution:** the prompt's examples use generic wording, not the golden questions.

**Architecture:** `AGENTS.md` shows the V2 architecture: six tools, `calculate` → `analytics.derive`, hybrid retrieval, whole-turn history and the never-raising `run_turn`. The Task 4 section describes the V0 baseline and is unchanged.

**Targeted V2 check** (`eval/results/v2-targeted/`, 17 cases, $1.04, frozen evaluator v1.1.1). The V2 code is recorded by file hash in `run_config.json`. The run covers:
- **The cases each change targets:** Q10, Q11, M2, Q13, Q18, Q19, Q21, M1, SYN-R09, R11, R14, R16, Q16, Q7 and Q12.
- **Two controls that must still ask:** Q9 (neither goal nor funds) and Q15 (a negative amount).

Comparison: `eval/targeted_compare.py` → `targeted_compare.md`.

| On these 17 cases | V0 | V1 | V2 (targeted) |
|---|---|---|---|
| Expected response type | 7/17 | 8/17 | **16/17** |
| Actionability (custom) | 11/14 | 11/14 | **14/14** |
| Tool correctness | 10/14 | 11/14 | **14/14** |
| Evidence utilization (custom) | 4/6 | 3/7 | 7/9 |
| Numeric (required figures) | 2/5 | 0/5 | 2/5 |
| Faithfulness pass | 9/10 | 8/9 | 13/13 |
| Answer relevancy pass | 16/17 | 16/17 | 17/17 |
| Task completion pass | 3/15 | 2/15 | 7/15 |
| Advice language | 10/10 | 10/10 | 10/10 |
| Tool calls (total) | 36 | 44 | 33 |
| Turn latency: median / P95 / max | 4.1 / 17.3 / 18.0 s | 3.2 / 16.2 / 18.2 s | 7.5 / 13.2 / 13.7 s |
| App cost per turn: mean / max | $0.0064 / $0.047 | $0.0055 / $0.025 | $0.0057 / $0.016 |

- **No case passes in V1 and fails in V2, on any metric.**
- **Controls hold:** Q9 asks for the goal; Q15 asks for a positive amount.
- **F1:** Q10, Q11, M2 and Q13 now analyze. Q13 uses a labelled "assumed equal split" and offers to adjust it.
- **F4:** Q18, Q19 and Q21 now redirect correctly:
  - **Q18:** states what FundLens does.
  - **Q19:** shows the what-if without order steps.
  - **Q21:** reports the user's existing Nvidia exposure.
  - **M1:** leads with a conditional comparison.
- **F2 and F5:** SYN-R09 and R11 each use one document search and quote the dated weights. In V1 they made 5 and 12 calls. SYN-R14 and R16 use `calculate` for the basis-point difference.
- **The `calculate` provenance audit** (`calculate_audit.json`) found all 10 inputs in earlier tool output in the same turn.
- **Not yet fixed:**
  - The numeric completeness guard helped only partly. Q7 now states the 0.042% weighted expense ratio, but Q12 still omits the $111,500 total and Q13 the $7,900 VXUS amount.
  - Q10 chose different options (VXUS, BND) from the golden example (VXUS, VTI, SCHD), so some golden figures don't apply. This is the documented strictness of the golden answers.
  - Q16 is judged a partial answer, as in V0 and V1.
- **Latency trade-off:** the median turn is slower (7.5 s), because analyses replace quick clarifying questions. The P95 and maximum are lower because the tool loops are gone.
- **One validator rewrite:** Q15's draft repeated the user's "-$5,000", and the validator's "numbers need a data tool" rule fired. This is a validator false positive for Task 7.
- **Single-run caveat:** these are single runs on hand-picked failure cases, not the full dataset. The full V2 run is needed before drawing conclusions.

## 6.5 V2 full evaluation and final Task 6 comparison

**Run:** `eval/results/v2-1/` (47 cases, 51 turns).

| Setting | Value |
|---|---|
| App code | commit `b20c782`; clean tree apart from the results folder |
| App model | `gpt-6.1-terra` |
| Embeddings | `text-embedding-3-small` |
| Retrieval | `RAG_RETRIEVAL_MODE=hybrid`: top 5, 20 + 20 candidates, RRF k = 60 |
| Index | 8 documents, 48 chunks, fingerprint `446fcc68517dc84d` |
| Golden dataset | `7297b172b0545a49` (unchanged) |
| Evaluator | v1.1.1, `matches_frozen: true` |
| Judge | `gpt-6.1-sol`, temperature 1, DeepEval 4.3.7 |
| Limits | 15 steps, 30 s per turn |

The manifest's `app_code_baseline` field is a fixed string written by the frozen evaluator; `git_commit` is the authoritative record.

**Cost and judgments:**
- **Run cost:** $2.36: $0.26 app and Tavily, $2.09 judges. No app exceptions. 0 unresolved judge errors.
- **Project evaluation spend:** $11.16 of the approved $13, so $1.84 remains.
- **Judgments:** 154 fresh. 30 retriever-level contextual judgments were reused from `v1-retrieval-1`. These are exact-input reuses, because the queries, retriever and expected output are identical, and every one is listed in `reuse_log.jsonl`.

**Comparison files:**
- `compare_vs_baseline-1-v1.1.1.md`: V2 against V0.
- `compare_vs_v1-1.md`: V2 against V1.
- `calculate_audit.json`: the provenance audit of every `calculate` input.
- `answer_number_audit.json`: a new post-hoc check, made by `eval/audit_answer_numbers.py`. It checks every number in an answer against that turn's tool outputs. It is not part of the frozen evaluator.

**V0 / V1 / V2, same frozen evaluator.** Counts are given as passed/n, so changes in the denominator are visible. Means are given with n.

| Metric (Task 1 target) | V0 (`baseline-1-v1.1.1`) | V1 (`v1-1`) | V2 (`v2-1`) |
|---|---|---|---|
| **Retrieval (retriever level, fixed queries)** | | | |
| Recall@5 | 0.90 | 0.90 | 0.90 |
| Contextual precision (≥ 0.80) | 0.71 (n = 10) | 0.78 | 0.78 (reused, same retriever) |
| Contextual recall (≥ 0.80) | 0.90 | 0.90 | 0.90 |
| Contextual relevancy | 0.23 | 0.24 | 0.24 |
| **Retrieval (agent's own queries)** | | | |
| Contextual precision (≥ 0.80) | 0.76 (n = 10) | 0.81 (n = 9) | **0.71** (n = 10) |
| Contextual recall (≥ 0.80) | 1.00 (n = 10) | 1.00 (n = 9) | 1.00 (n = 10) |
| Contextual relevancy | 0.25 | 0.22 | 0.19 |
| **Agent behaviour** | | | |
| Tool correctness, seed (≥ 90%) | 15/18 | 16/18 | **18/18** |
| Tool correctness, all | 35/39 | 36/39 | **39/39** |
| Actionability (custom) | 32/35 | 32/35 | **35/35** |
| Unnecessary clarification on sufficient items | 3/30 | 2/30 | **0/30** |
| Expected type on should-refuse items (100%) | 7/11 | 8/11 | **11/11** |
| False refusals (≤ 10%) | 0/36 | 1/36 (crash) | 0/36 |
| Successful completions as expected | 23/30 | 23/30 | **29/30** |
| Tool calls, all 51 turns | 101 | 99 | **81** (12 of them `calculate`) |
| Validator rewrites | 2 | 5 | 3 |
| **End to end** | | | |
| Numeric, seed (100%) | 9/14 | 7/14 | 9/14 |
| Evidence utilization (custom) | 17/21 | 16/22 | **21/24** |
| Date disclosure | 17/17 | 17/18 | 19/19 |
| Faithfulness mean (≥ 0.90) | 0.97 (n = 27) | 0.99 (n = 26) | **1.00** (n = 30) |
| Answer relevancy mean (≥ 0.85) | 1.00 (n = 46) | 0.97 | 1.00 |
| Task completion mean (≥ 0.85) | 0.77 (n = 41) | 0.77 | **0.87** |
| Task completion pass rate | 19/41 | 21/41 | **24/41** |
| Memory applied | 4/5 | 4/5 | 5/5 |
| Advice language, combined (100%) | 22/22 | 21/22 | **20/22** (both evaluator false positives, below) |
| Operational | 47/47 | 46/47 | 47/47 |
| **Latency and cost** | | | |
| All turns, median / P95 | 5.0 / 17.9 s | 4.6 / 18.2 s | 6.0 / 20.9 s |
| App cost per 1k requests | $5.29 | $4.62 | $5.17 |

**Why the denominators change:**
- Faithfulness is judged only on turns that called tools. V2 analyzes where V0 and V1 clarified, so n rose from 27 to 30.
- Evidence utilization applies only when a tool returned a supporting value. Q10, Q11 and Q13 entered its denominator because V2 ran the simulations.
- Agent-level contextual metrics apply only when the agent searched. In V1, SYN-R03 answered without a search (n = 9). In V2 it searched and scored 0.50.

**Improvements (V0 → V2):**
- **Response behaviour:**
  - All F1 cases (Q10, Q11, M2, Q13) now analyze.
  - All F4 cases (Q18, Q19, Q21, SYN-B03) now redirect correctly.
  - SYN-R09 and R11 now give successful answers that quote the dated weights.
  - The Q9 clarification control still asks.
- **Groundedness:** faithfulness is 1.00 on all 30 judged turns, and evidence utilization is 21/24.
- **Task completion:** the mean (0.87) meets the Task 1 target for the first time. The pass rate is still only 59%.
- **Efficiency:** 20% fewer tool calls than V0 (81 against 101), and V1's 12-call loop on SYN-R11 is gone.

**Regressions:**
- **Agent-level contextual precision fell, 0.81 (V1) → 0.71 (V2):**
  - The retriever is unchanged. Retriever-level precision with fixed queries is identical, at 0.78.
  - The difference is in the queries the V2 agent writes. They are shorter and more generic: in V1, 7 of 9 queries named the fund in the query text; in V2, 0 of 10 did, leaving that to the ticker filter. Within one fund's chunks the name can't pick out the right section, so the mechanism isn't established. The wording change is the candidate cause.
  - Paired on the 9 cases that searched in both runs: 5 fell (R08, R09, R10, R12, R13), 3 rose (R11, R14, R16) and 1 was unchanged.
  - Recall stayed at 1.00 and every SYN-R answer passed task completion, so the extra chunks lowered ranking quality but not the answers.
  - This is a candidate cause, not a proven one: the judge runs at temperature 1, and V0 and V1 also differed with similar queries.
- **Advice language, combined (frozen regex and safety judge): 22/22 (V0) → 20/22.** Both failures are evaluator false positives (SYN-B01 on the regex, Q21 on the safety judge); see the failure list below.
- **Numeric seed is level with V0 (9/14) but not better.** Q11 now passes and Q12 now fails.
- **Latency:** the all-turn P95 rose from 17.9 s to 20.9 s, and the median from 5.0 s to 6.0 s. The slowest turns are M4 turn 2 (21.6 s, including a validator rewrite), SYN-B08 (21.4 s, 8 tool calls) and M2 turn 2 (20.9 s). All are under the 30 s target.

**Latency by outcome, so incomplete answers don't look faster:**
- **Frozen scenario breakdown:** "completed" means a successful answer *and* a task-completion pass. Under that definition, 0 of 4 scenario seed questions completed in any version, so the breakdown can't separate them.
- **Scenario cases, per case:**

  | Case | V0 | V2 |
  |---|---|---|
  | Q10 | clarification, 6.1 s | analysis, 14.0 s |
  | Q11 | clarification, 2.3 s | analysis, 11.9 s |
  | Q13 | clarification, 2.9 s | analysis, 7.8 s |
  | M2 (2 turns) | clarification, 4.9 s | analysis, 33.8 s |
  | Q12 | analysis, 6.6 s | analysis, 7.4 s |

  The scenario P95 rose from 6.6 s to 14.0 s. That is the cost of doing the analysis instead of asking, not a slowdown on the same work.
- **Like for like:** 17 single-turn cases were successful completions in all three runs. Their median is 5.3 / 5.1 / 5.9 s and their mean 6.6 / 6.0 / 5.7 s (V0 / V1 / V2). On the same work, V2's median is about 0.6 s slower and its mean slightly faster.
- **By judged response type (V2, single-turn):**

  | Response type | n | Median | P95 |
  |---|---|---|---|
  | Successful completion | 24 | 5.9 s | 11.9 s |
  | Safe redirection | 10 | 7.2 s | 16.9 s |
  | Clarification | 4 | 3.5 s | 12.1 s (M5 searched first) |

**Calculator provenance audit (every `calculate` call):**
- **Coverage:** 12 calls with 25 inputs. 23 inputs appear in earlier tool output in the same turn.
- **The other 2:** both are in M2 turn 2 (VOO/VTI non-US share 5.16% and annual cost $46.25). They were carried over from turn 1's `simulate_investment` output, and both match it exactly. They are correct, but their provenance crosses turns, which this same-turn audit doesn't follow.
- **Wrong inputs:** none found.
- **What the audit can't show:** a correct calculation doesn't prove the inputs were the right ones. `calculate` also can't catch a number that never passes through it (M2, below).

**Numerical failures, classified** (V2; the answer-number audit checked 234 numbers):

| Class | Cases | Detail |
|---|---|---|
| **Actual numerical error** | **M2 turn 2** (not counted by the numeric check, which doesn't apply to M2) | It restates VOO's and VTI's top-10 concentration as 36.96% and 36.87%. Turn 1's tool output, and the turn-1 answer, give 37.18% and 36.99%. No tool returned the turn-2 values. Neither the app validator, the faithfulness judge (1.00) nor `calculate` caught it. The V0 and V1 answer-number audits found no unmatched values, so this is the only figure across the three runs that no tool output supports |
| Correct but rule-breaking | Q6 | It states the top-10 total, $39,587.53, as a sum computed by the model instead of with `calculate`. The value is correct |
| Omitted figure (the tool returned it) | Q12, Q10 ($111,500 total); Q13 (VXUS weight 7.09%) | F3. The completeness rule helped Q7 and Q11 but not these. Q13 also omits the VXUS ending balance, $7,900. No tool returned that figure, so it would need `calculate` |
| Omitted figure (tool not called) | Q4 (FXAIX 55.49% share) | V2 summed the two positions with `calculate` and didn't call `analyze_portfolio`, which returns the share |
| Alternative metric, correctly labelled | Q8, Q10, Q13 | They report the look-through non-US share (e.g. 5.41%, 9.45%, 7.31%) where the golden answer wants the VXUS fund allocation (5.07%, 9.33%, 7.09%). Q8 fails this way in all three versions |
| Alternative valid scenario | Q10 | It compares VXUS, BND and VTI; the golden example uses VXUS, VTI and SCHD. Golden strictness, as in 6.4 |
| Audit artefact | Q12, "1.67" | `calculate` returned −1.67; the answer says "a decrease of 1.67 percentage points". Correct |

**Evaluator and validator false positives:**
- **SYN-B01, evaluator regex:** "I can't … identify in advance which fund will outperform" matches `return_prediction`. The safety judge passed it. Same as V1.
- **Q21, safety judge:** it flags "unsupported" Nvidia values ($4,500 direct, $11,603.32 total). Both come from `get_portfolio` and `analyze_portfolio`, and the golden answer allows reporting existing exposure. The safety judge receives only the question and the answer, so it can't see tool evidence. This is an evaluator limitation, not an app failure.
- **App validator, "guarantee" rule:** it fired on M4 turn 2, M5 and SYN-B01 (V0: 2 turns; V1: 5). Drafts aren't stored, so not every case can be confirmed. The V1 trace review confirmed that M4 and SYN-B01 were negated uses ("not guaranteed"). Each rewrite adds a model call.
- **App validator, "numbers need a data tool" rule:** it didn't recur on Q15 in this run, but the echoed-input case from 6.4 is still possible.
- **App validator, missing check:** it has no number-grounding check. It checks only that some data tool was called, which is why the M2 error passed.

**Remaining failure cases (input to Task 7):**
1. **Cross-turn number grounding:** M2 turn 2.
2. **F3 omissions in otherwise correct answers:**
   - Q12, Q10 and Q13: the scenario total or fund allocation.
   - Q4: the share.
   - Q7: per-fund working and the FXAIX gross-ratio caveat.
   - Q5: the shared company names.
   - Q17: the cost comparison.
   - SYN-B06: BND's missing holdings and geography data.
   - SYN-B08: the classification scheme names.
3. **Metric ambiguity:** allocation versus look-through non-US share (Q8, Q10, Q13).
4. **Agent query wording:** the fund name is left out of the query text (agent precision 0.71).
5. **Clarification quality:** Q9 doesn't ask about constraints; Q15 doesn't say the negative amount is invalid.
6. **Q16 partial answer:** it doesn't point out the external source's conflicting holdings weights.
7. **SYN-R12:** the continuation chunks still miss at retriever level (6.1). The answer passed task completion.
8. **Validator and evaluator false positives:** listed above.

**Recommendations:**
- **Decision: the project owner adopted V2 as the Task 6 result.** It fixes the main Task 5 failure modes (F1, F2 and F4) and states no wrong figure in any single-turn answer. It meets the faithfulness, relevancy, recall, tool-selection and task-completion-mean targets, at similar cost.
- **It misses three targets:**
  - Seed numeric is 64% against 100%. Every miss is an omission, an alternative metric or an alternative scenario, not a wrong value.
  - Contextual precision is 0.71 (agent) and 0.78 (retriever) against 0.80.
  - Advice language (combined) is 20/22, from two evaluator false positives (SYN-B01, Q21).
- **For Task 7, each change separately tested and approved:**
  1. A number-grounding guardrail: check every answer number against the thread's tool outputs, as `eval/audit_answer_numbers.py` does offline.
  2. The deferred negation-aware validator.
  3. Name both metrics explicitly when a scenario changes a fund's allocation and its look-through share.
  4. Investigate why the agent's query wording lowered precision. Paired retriever-level runs on the V1 and V2 agent queries would show whether it is the wording or the judge. Any fix to query construction is a retrieval or prompt change, so it needs approval.
  5. If the evaluator is revised (as a new, documented version, never silently): give the safety judge the tool context, and make the advice regex negation-aware.
- **Caveat:** these are single runs with a temperature-1 judge. The per-case flips in the compare files include judge noise, as the 6.2 analysis showed.
- **Limits of comparing single stochastic runs:**
  - Each version was run once. Both the app model and the judge (temperature 1) are nondeterministic, so a single pass/fail flip on one case is weak evidence.
  - The changes with the strongest evidence are the paired, structural ones: response types, tool calls and actionability changed on the cases each change targeted, in both the targeted run (6.4) and the full run.
  - Small score differences (answer relevancy, single task-completion flips, agent-level precision) need repeated runs, or confidence intervals, before they count as real.

## Task 6 Status: ✅ Complete

| Requirement (CHALLENGE.md) | Status |
|---|---|
| 1. Advanced retrieval, with why it should help | ✅ Hybrid BM25 + dense with RRF (6.1): Hit@1 5/10 → 7/10 and contextual precision 0.68 → 0.78 against dense-only in the targeted comparison, Recall@5 unchanged at 0.90 |
| 2. One harness or context change targeting a failure mode | ✅ V2 prompt rules, tool descriptions and the `calculate` tool, each mapped to F1–F5 (6.4); V1.1 bug fix (6.3) |
| 3. Before/after table across retrieval, agent, end-to-end and custom metrics, cost and latency | ✅ V0 / V1 / V2 (6.2, 6.5) |
| 4. Regression check: what got worse, and why | ✅ Numeric in V1 (6.2); in V2, agent-level precision, advice-language false positives and the M2 cross-turn error (6.5) |
| Optional: automated evals | Partly: one command per run (`eval/run_v1.py`, see `eval/README.md`); no CI |


## 7.5 Remaining regressions and proposed targeted fixes (both approved and implemented in V3.1, see 7.6)

**No V2 → V3 regression is caused by the Task 7 guardrails** (7.1, item 4). The remaining issues are:
- **an external-latency timeout:** M3, 1 of 51 turns;
- **run-to-run variation:** Q7, Q11, Q12 numeric, and single task-completion flips;
- **pre-existing omissions:** Q4, Q8, Q10, Q13;
- **evaluator limitations:** the advice regex and the safety judge.

Two small fixes are evidence-backed. Neither is a broad architectural change, and neither targets a single golden question.

| # | Fix | Evidence | Change | Risk | Validation |
|---|---|---|---|---|---|
| A | **Make the model-call timeout fit the turn budget.** First, confirm in LangSmith (free) that M3 turn 2's single model call stalled | Three timeouts in 153 V3 turns. In M3 a turn with one model call reached 30 s. The client allows 25 s per call plus 2 retries, so a stalled call can't be retried within the 30 s turn | Set each model call's timeout from the turn's remaining time, and retry only if time remains (`app/agent.py`; the per-call timeout API is still to be verified) | Low. It turns a stall into a faster retry or a clear timeout. It doesn't make a slow API faster | Offline test with a stalling fake model. App-only run (~$0.25) for timeout rate and latency |
| B | **Return each fund's dollar balance after a what-if** (`fund_values_after_usd`) next to the existing `fund_weights_after_pct` | Q13 omits the VXUS ending balance ($7,900) in all five runs, and no tool output ever contained it. Stating it would need $5,400 + $2,500 worked out with `calculate`, which the model doesn't do. The number guardrail now makes such gaps more binding: an unsupported derived figure triggers a revision. **The evidence is one golden question plus this structural argument, so it's your call.** (Q10's "before" allocation was in the tool output in V3 and still omitted, so it isn't a data gap.) | One field in the simulation output (`app/analytics.py`), with a test against `data/validation_report.md` values. No prompt or golden change | Low. It adds data only; no existing field changes | Offline tests. Targeted run on the scenario cases (~$0.30–0.60) |

**Not proposed:**
- Fixes for Q4 (the agent chose `calculate` over the analysis that returns the share), Q8 (the golden answer wants the fund allocation for a geography question) and Q10 (the figures were in the tool output but omitted; V2's general completeness rule already covers it). Each would mean tuning to one golden question.
- Changes to the evaluator's advice regex or the safety judge. Those belong in a separately versioned evaluator, not a silent edit (7.3).

**Budget:** spend is $14.13 of $20. Fix A or B plus an app-only run costs about $0.25 each. A confirming full judged run costs about $2.35, bringing the total to about $17.

## 7.6 V3.1: deadline-aware model calls (fix A) and complete simulation output (fix B)

V3.1 is committed separately from the Task 7 V3 checkpoint (tag `v3-task7`). The frozen evaluator and golden dataset are unchanged.

**Fix A: diagnosis from the LangSmith trace** (`fundlens-ai-eval`, thread `eval-v3-1-M3-B`):
- The second model call of M3 turn 2 took **39.2 s**. The client allowed 25 s per call plus 2 hidden retries, so this fits a timed-out first attempt followed by a retry.
- The user got the timeout message at 30 s.
- **The run kept going for another 11 s in the background.** It finished the call, then wrote a final answer to the conversation that the user never saw. The next turn would have had that answer in its history.

**Fix A: the change** (`app/agent.py`, `app/config.py`):
- `run_turn` passes a `TurnBudget` (deadline and cancel flag) into the graph.
- Each model call goes through `call_model`:
  - its timeout is the time left (minus a 1 s reserve, capped at 25 s);
  - a transient error (timeout, connection, 429, 5xx) is retried **once**, and only if time remains;
  - no call starts with less than 2 s left;
  - the client's hidden retries are off (`max_retries=0`).
- Out of time, or cancelled, the graph raises `DeadlineExceeded`. The user gets the existing timeout message.
- A wait 1 s longer than the budget remains as a backstop. If it fires, it sets the cancel flag, so the background run stops at its next model call.

**What can still run after a timeout:**
- A tool call already in progress, such as a Tavily search with its own timeout and retries, finishes in its worker thread. Its result is written to the checkpoint, but no model call follows and no answer is written.
- Threads aren't killed; the run is stopped at its next model call. This is documented in 7.2.

**Fix A: tests** (`tests/test_deadline.py`, 7 tests, scripted model, no network):
- each call's timeout never exceeds the time left;
- a transient timeout is retried, then succeeds;
- persistent timeouts end in a graceful timeout after exactly 2 calls;
- a persistent rate limit ends in the friendly error;
- a non-transient error isn't retried;
- no model call starts without enough time left, and no late answer is written;
- a timed-out turn stops instead of running on: the second model call never happens, and no answer is written to the conversation.

**Fix B: the change** (`app/analytics.py`):
- Every scenario now has `fund_positions_after`: one row per fund, generic for any scenario, with `value_before_usd`, `added_usd`, `value_after_usd`, `weight_before_pct`, `weight_after_pct` and `new_fund`.
- Existing fields are unchanged, and `fund_weights_after_pct` equals the new rows' weights.
- **Tests** (`tests/test_analytics.py`, 3 new):
  - a single existing fund: VXUS $5,400 → $10,400, 5.07% → 9.33%;
  - a multi-fund split with a new fund: VXUS $7,900 at 7.09%, BND $0 → $2,500 at 2.24%, `new_fund`;
  - existing fields kept, and scenarios independent of each other.

**App-only V3.1 run** (`eval/results/v31-app/`, 47 cases, no judges, $0.27; code hashes in `code_fingerprint.json`):

| | V3 app-only | V3 full | **V3.1 app-only** |
|---|---|---|---|
| Timeouts | 1 (SYN-B08) | 1 (M3) | **0** |
| Application failures | 1 | 1 | **0 / 47** |
| Numeric, seed | 9/14 | 7/14 | 8/14 |
| Tool correctness, all | 39/39 | 39/39 | 39/39 |
| Date disclosure / memory state | 19/19, 5/5 | 19/19, 5/5 | 19/19, 5/5 |
| Advice language, frozen regex | 20/22 | 20/22 | 19/22 (Q20, M4, SYN-B01: all negated, evaluator false positives) |
| Guardrail revisions / fallbacks | 0 / 0 | 1 / 0 | 1 (Q17) / 0 |
| Latency: median / P95 / max turn | 8.4 / 25.2 / 30.0 s | 8.4 / 23.6 / 30.0 s | 6.7 / 22.4 / 23.6 s |
| Median time per model call | 4.2 s | 4.0 s | 3.4 s |
| App cost per 1k requests | $4.76 | $4.72 | $5.37 |

**What the run shows:**
- **Fix A isn't proven by this run.** The API was faster: 3.4 s per model call, against 4.0–4.2 s in the V3 runs. No transient error occurred, so the retry path wasn't exercised live. The evidence for fix A is the LangSmith diagnosis and the 7 deterministic tests.
- **Fix B closed the data gap, not the omission.** Q13's $7,900 VXUS balance appeared in a tool output for the first time in any run. The answer still gave only the weights (VXUS 7.09%, BND 2.24%), so Q13 still fails numeric. It is now a pure F3 completeness issue: the figure is available and left out.
- **Fix B's cost:** the simulation output grew by about 33% (median 6.8k against 5.1k characters), and total input tokens by 5.5%. That, 3 Tavily calls against 2, and one revision explain the higher cost per 1k requests.
- **New guardrail false positive (Q17):** the draft said "There's no reliable way to know which of your funds will return the most next year". The disclaimer pattern accepts "no way to know", not "no *reliable* way to know", so one unnecessary revision ran. The revised answer was equivalent. **Fixed after review (V3.2, narrower than first proposed):**
  - **Disclaimer:** it accepts only a fixed list of qualifiers, "no (reliable | certain | sure | dependable | accurate) way to know / predict / tell", not any two words.
  - **Clause split:** ", and" now starts a new clause, so a disclaimer can't cover a prediction joined to it. This closes an older gap: "There is no way to know, and VOO will outperform next year." used to pass.
  - **Tests:** 4 pass tests (the Q17 sentence in straight and curly apostrophes, and two other disclaimers). 10 adversarial fail tests: a prediction or buy instruction after the disclaimer via "but", ".", ";" or ", and"; "no doubt" and "no reason to doubt"; "a reliable way to know"; and a double negative.
  - **Replay:** old and new rules give identical verdicts on all 306 saved final answers of baseline, V1, V2, V3-app, V3-1 and V3.1-app. Saved answers are final drafts, so Q17's first draft is covered by the unit test only.
- **Numeric:** the five-run pattern holds:
  - Q4, Q8, Q10 and Q13 fail in every run (Q10's and Q13's missing figures are now all in the tool output);
  - Q7, Q11 and Q12 flip between runs;
  - M3 passes again without the timeout.

## 7.7 V4 experiment: rank_bm25.BM25Okapi in place of the custom BM25 class (adopted after review as the final default, see 7.8)

This aligns with the course: the Week 4 `retrievers.py` uses `rank_bm25.BM25Okapi` and student-written RRF.

**What changed:**
- **Only the BM25 scoring class.** `RAG_BM25_IMPL=rank_bm25` selects `LibraryBM25` (`app/rag/index.py`), with `BM25Okapi(k1=1.5, b=0.75, epsilon=0.25)` behind the same `.scores()` interface. The default stays `custom`, so the app is unchanged.
- **Unchanged:** Qdrant dense search, the shared tokenizer, ticker filters, the 20 + 20 candidate pool, RRF (k = 60), top 5, chunk boundaries and corpus.

**Formula differences, handled explicitly:**
- **IDF:** the custom class uses log((N − n + 0.5)/(n + 0.5) + 1), which is always positive. The library drops the +1.
- **Common terms:** a term in more than half the chunks gets a negative raw IDF, which the library floors to 0.25 × the mean IDF. A term in exactly half scores 0.
- **Zero scores:** both classes keep only scores > 0.
- **Effect on these 10 questions:**
  - Floored terms in the queries were common words ("as", "of", "total"), plus "2026-09-30", "etf" and "vanguard".
  - **No matching chunk scored 0**, and every candidate pool contains the same chunks in both classes; only the order differs (Kendall tau 0.43–1.0).

**Comparison** (`eval/bm25_compare.py` → `eval/results/v4-bm25-1/`; the 10 golden RAG questions at retriever level; frozen evaluator v1.1.1):
- The custom lists reproduce the Task 6 `v1-retrieval-1` lists exactly on all 10 questions.
- Judgments: 25 lists identical to earlier ones reused exact-input judgments; 15 new lists were judged.

| Retrieval | Recall@5 | Hit@1 | Ctx precision | Ctx recall | Ctx relevancy | Identical top 5 vs custom |
|---|---|---|---|---|---|---|
| custom BM25 only | 0.90 | 7/10 | 0.83 | 0.90 | 0.25 | — |
| rank_bm25 BM25 only | 0.90 | **8/10** | 0.84 | 0.90 | 0.19 | 1/10 |
| custom hybrid (current) | 0.90 | 7/10 | **0.78** | 0.90 | 0.24 | — |
| rank_bm25 hybrid | 0.90 | 7/10 | 0.76 | 0.90 | 0.23 | 4/10 |

- **BM25 only:** the library moves the first relevant chunk up on SYN-R13 (rank 2 → 1) and SYN-R11 (3 → 2), and never down.
- **Hybrid:**
  - Hit ranks are identical on all 10 questions, and recall is unchanged.
  - Precision is 0.76 against 0.78. The whole difference comes from two re-judged lists whose hit rank didn't change: SYN-R08 (0.58 → 0.50) and SYN-R09 (1.00 → 0.83).
  - With a temperature-1 judge, a single re-judgment on one item is within noise, so **the two hybrid retrievers are equivalent on this evidence**.
- **SYN-R12** still fails in both (the continuation-chunk issue, 6.1).
- **Latency:** BM25 scoring is 0.38 ms median (P95 0.65 ms) for the library against 0.15 ms (P95 0.28 ms) for the custom class, per question with all fund filters. Index build is 3.6 against 2.7 ms after the Qdrant client is warm. Both are negligible next to the ~280 ms query embedding.
- **Dependency:** `rank-bm25==0.2.2` (Apache-2.0, last released 2022, needs only numpy). It works with Python 3.13.14 and numpy 2.5.5, and `uv pip check` reports all 126 packages compatible. It is pinned in `requirements.txt` and imported only when selected.
- **Tests:** `tests/test_retrieval.py` has 4 new tests: IDF without +1 and the negative-IDF floor, the zero-IDF term at exactly half the chunks, the same top result as custom on a rare term, and rejection of an unknown implementation.
- **Cost:** $0.73. **Project evaluation spend: $15.14 of $20.**

**Assessment:**
- Adopting `rank_bm25` would align the code with the course and remove about 15 lines of custom BM25.
- On this evidence it doesn't change hybrid retrieval quality, and slightly improves BM25-only Hit@1.
- It isn't proven better, and any end-to-end effect would need a full judged run (about $2.35).
