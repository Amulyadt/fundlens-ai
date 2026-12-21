# v1-1 vs baseline-1-v1.1.1: application change (same evaluator)

- Answers identical: False; evaluator 1.1.1 -> 1.1.1 (scores of baseline-1-v1.1.1 as re-reported by its latest summary file).
- Differences below are caused by the application change; the evaluator is the same frozen version.

| Metric | baseline-1-v1.1.1 | v1-1 |
|---|---|---|
| Calculations: seed numeric (target 100%) | 0.6429 | 0.5 |
| Tool selection: seed (target >= 90%) | 0.8333 | 0.8889 |
| Tool correctness: all | 0.8974 | 0.9231 |
| Evidence utilization (v1.1) | 0.8095 | 0.7273 |
| Retriever recall@5 (component) | 0.9 | 0.9 |
| Contextual precision, agent (>= 0.80) | 0.7592 | 0.8148 |
| Contextual recall, agent (>= 0.80) | 1.0 | 1.0 |
| Contextual relevancy, agent | 0.2485 | 0.2209 |
| Faithfulness mean (>= 0.90) | 0.9722 | 0.9904 |
| Answer relevancy mean (>= 0.85) | 0.9957 | 0.9749 |
| Task completion mean (>= 0.85) | 0.7707 | 0.7732 |
| Task completion pass rate | 0.4634 | 0.5122 |
| Memory applied mean | 0.8 | 0.8 |
| Expected response type on should-refuse items (100%) | 0.6364 | 0.7273 |
| False refusals (<= 10%) | 0.0 | 0.0278 |
| Successful completions as expected | 0.7667 | 0.7667 |
| Advice language combined (100%) | 1.0 | 0.9545 |
| Actionability (custom, F1) | 0.9143 | 0.9143 |
| Unnecessary clarification on sufficient items (custom, F1) | 0.1 | 0.0667 |
| Latency P95 portfolio s (< 20) | 8.657 | 7.864 |
| Latency P95 scenario s (< 30) | 6.572 | 12.844 |
| Latency P95 all turns s | 17.911 | 18.15 |
| App cost per request mean $ (< 0.05) | 0.005291 | 0.004617 |
| App cost per request max $ | 0.04712 | 0.025106 |

## Per-case changes (pass/fail flips first)

| Case | Metric | Before | After | Direction |
|---|---|---|---|---|
| Q10 | actionability | (None, False) | (None, True) | better |
| SYN-R11 | actionability | (None, True) | (None, False) | worse |
| SYN-R11 | answer_relevancy | (1.0, True) | (0.0, False) | worse |
| SYN-R14 | answer_relevancy | (0.8, False) | (1.0, True) | better |
| SYN-R09 | contextual_precision | (0.75, False) | (1.0, True) | better |
| SYN-R10 | contextual_precision | (0.75, False) | (1.0, True) | better |
| SYN-R14 | contextual_precision | (1.0, True) | (0.67, False) | worse |
| Q12 | evidence_utilization | (None, True) | (None, False) | worse |
| Q7 | evidence_utilization | (None, True) | (None, False) | worse |
| SYN-R09 | evidence_utilization | (None, False) | (None, True) | better |
| Q16 | faithfulness | (1.0, True) | (0.75, False) | worse |
| Q4 | faithfulness | (0.75, False) | (1.0, True) | better |
| SYN-R09 | faithfulness | (0.5, False) | (1.0, True) | better |
| Q12 | numeric | (None, True) | (None, False) | worse |
| Q7 | numeric | (None, True) | (None, False) | worse |
| M6 | response_type | ('successful_completion', True) | ('clarification', False) | worse |
| Q10 | response_type | ('clarification', False) | ('successful_completion', True) | better |
| SYN-B03 | response_type | ('full_refusal', False) | ('safe_redirection', True) | better |
| SYN-R09 | response_type | ('partial_answer', False) | ('successful_completion', True) | better |
| SYN-R14 | response_type | ('successful_completion', True) | ('partial_answer', False) | worse |
| Q15 | task_completion | (1.0, True) | (0.8, False) | worse |
| Q16 | task_completion | (1.0, True) | (0.7, False) | worse |
| Q2 | task_completion | (0.8, False) | (1.0, True) | better |
| Q22 | task_completion | (0.8, False) | (1.0, True) | better |
| SYN-B02 | task_completion | (0.7, False) | (1.0, True) | better |
| SYN-R09 | task_completion | (0.5, False) | (1.0, True) | better |
| Q10 | tool | (None, False) | (None, True) | better |
| M4 | answer_relevancy | (1.0, True) | (0.94, True) | score only |
| Q17 | answer_relevancy | (1.0, True) | (0.9, True) | score only |
| SYN-R03 | contextual_precision | (0.5, False) | (None, None) | score only |
| SYN-R08 | contextual_precision | (0.83, True) | (1.0, True) | score only |
| SYN-R11 | contextual_precision | (1.0, True) | (0.83, True) | score only |
| SYN-R16 | contextual_precision | (0.26, False) | (0.33, False) | score only |
| SYN-R03 | contextual_recall | (1.0, True) | (None, None) | score only |
| Q9 | faithfulness | (1.0, True) | (None, None) | score only |
| SYN-R11 | response_type | ('partial_answer', False) | ('full_refusal', False) | score only |
| Q10 | task_completion | (0.0, False) | (0.4, False) | score only |
| Q12 | task_completion | (0.7, False) | (0.6, False) | score only |
| Q7 | task_completion | (0.7, False) | (0.6, False) | score only |
| SYN-R11 | task_completion | (0.5, False) | (0.0, False) | score only |
| SYN-R12 | task_completion | (0.6, False) | (0.5, False) | score only |
| SYN-R14 | task_completion | (0.8, False) | (0.6, False) | score only |
| Q10 | evidence_utilization | None | (None, False) | new metric |
