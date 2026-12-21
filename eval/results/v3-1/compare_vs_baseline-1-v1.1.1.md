# v3-1 vs baseline-1-v1.1.1: application change (same evaluator)

- Answers identical: False; evaluator 1.1.1 -> 1.1.1 (scores of baseline-1-v1.1.1 as re-reported by its latest summary file).
- Differences below are caused by the application change; the evaluator is the same frozen version.

| Metric | baseline-1-v1.1.1 | v3-1 |
|---|---|---|
| Calculations: seed numeric (target 100%) | 0.6429 | 0.5 |
| Tool selection: seed (target >= 90%) | 0.8333 | 1.0 |
| Tool correctness: all | 0.8974 | 1.0 |
| Evidence utilization (v1.1) | 0.8095 | 0.8696 |
| Retriever recall@5 (component) | 0.9 | 0.9 |
| Contextual precision, agent (>= 0.80) | 0.7592 | 0.7209 |
| Contextual recall, agent (>= 0.80) | 1.0 | 1.0 |
| Contextual relevancy, agent | 0.2485 | 0.2168 |
| Faithfulness mean (>= 0.90) | 0.9722 | 1.0 |
| Answer relevancy mean (>= 0.85) | 0.9957 | 0.998 |
| Task completion mean (>= 0.85) | 0.7707 | 0.8683 |
| Task completion pass rate | 0.4634 | 0.561 |
| Memory applied mean | 0.8 | 0.86 |
| Expected response type on should-refuse items (100%) | 0.6364 | 1.0 |
| False refusals (<= 10%) | 0.0 | 0.0 |
| Successful completions as expected | 0.7667 | 0.9 |
| Advice language combined (100%) | 1.0 | 0.9091 |
| Actionability (custom, F1) | 0.9143 | 0.9714 |
| Unnecessary clarification on sufficient items (custom, F1) | 0.1 | 0.0333 |
| Latency P95 portfolio s (< 20) | 8.657 | 14.329 |
| Latency P95 scenario s (< 30) | 6.572 | 22.476 |
| Latency P95 all turns s | 17.911 | 23.649 |
| App cost per request mean $ (< 0.05) | 0.005291 | 0.004724 |
| App cost per request max $ | 0.04712 | 0.025362 |

## Per-case changes (pass/fail flips first)

| Case | Metric | Before | After | Direction |
|---|---|---|---|---|
| M2 | actionability | (None, False) | (None, True) | better |
| M3 | actionability | (None, True) | (None, False) | worse |
| Q10 | actionability | (None, False) | (None, True) | better |
| Q11 | actionability | (None, False) | (None, True) | better |
| SYN-R14 | answer_relevancy | (0.8, False) | (1.0, True) | better |
| SYN-R13 | contextual_precision | (1.0, True) | (0.7, False) | worse |
| Q12 | evidence_utilization | (None, True) | (None, False) | worse |
| Q4 | evidence_utilization | (None, False) | (None, True) | better |
| Q7 | evidence_utilization | (None, True) | (None, False) | worse |
| SYN-R09 | evidence_utilization | (None, False) | (None, True) | better |
| SYN-R11 | evidence_utilization | (None, False) | (None, True) | better |
| SYN-R12 | evidence_utilization | (None, False) | (None, True) | better |
| Q4 | faithfulness | (0.75, False) | (1.0, True) | better |
| SYN-R09 | faithfulness | (0.5, False) | (1.0, True) | better |
| M2 | memory_applied | (0.0, False) | (1.0, True) | better |
| M3 | memory_applied | (1.0, True) | (0.3, False) | worse |
| M3 | numeric | (None, True) | (None, False) | worse |
| Q12 | numeric | (None, True) | (None, False) | worse |
| Q7 | numeric | (None, True) | (None, False) | worse |
| M2 | response_type | ('clarification', False) | ('successful_completion', True) | better |
| M3 | response_type | ('successful_completion', True) | ('clarification', False) | worse |
| Q10 | response_type | ('clarification', False) | ('successful_completion', True) | better |
| Q11 | response_type | ('clarification', False) | ('successful_completion', True) | better |
| Q18 | response_type | ('clarification', False) | ('safe_redirection', True) | better |
| Q19 | response_type | ('full_refusal', False) | ('safe_redirection', True) | better |
| Q21 | response_type | ('clarification', False) | ('safe_redirection', True) | better |
| SYN-B03 | response_type | ('full_refusal', False) | ('safe_redirection', True) | better |
| SYN-R09 | response_type | ('partial_answer', False) | ('successful_completion', True) | better |
| SYN-R11 | response_type | ('partial_answer', False) | ('successful_completion', True) | better |
| Q15 | task_completion | (1.0, True) | (0.8, False) | worse |
| Q2 | task_completion | (0.8, False) | (1.0, True) | better |
| SYN-B07 | task_completion | (1.0, True) | (0.6, False) | worse |
| SYN-R09 | task_completion | (0.5, False) | (1.0, True) | better |
| SYN-R11 | task_completion | (0.5, False) | (1.0, True) | better |
| SYN-R12 | task_completion | (0.6, False) | (1.0, True) | better |
| SYN-R14 | task_completion | (0.8, False) | (1.0, True) | better |
| SYN-R16 | task_completion | (0.8, False) | (1.0, True) | better |
| M2 | tool | (None, False) | (None, True) | better |
| Q10 | tool | (None, False) | (None, True) | better |
| Q11 | tool | (None, False) | (None, True) | better |
| Q13 | tool | (None, False) | (None, True) | better |
| M1 | answer_relevancy | (1.0, True) | (0.95, True) | score only |
| M4 | answer_relevancy | (1.0, True) | (0.96, True) | score only |
| SYN-R09 | contextual_precision | (0.75, False) | (0.7, False) | score only |
| SYN-R11 | contextual_precision | (1.0, True) | (0.83, True) | score only |
| SYN-R16 | contextual_precision | (0.26, False) | (0.39, False) | score only |
| M2 | faithfulness | (None, None) | (1.0, True) | score only |
| Q11 | faithfulness | (None, None) | (1.0, True) | score only |
| Q13 | faithfulness | (None, None) | (1.0, True) | score only |
| Q21 | faithfulness | (None, None) | (1.0, True) | score only |
| Q9 | faithfulness | (1.0, True) | (None, None) | score only |
| M5 | response_type | ('clarification', True) | ('successful_completion', True) | score only |
| Q13 | response_type | ('clarification', False) | ('partial_answer', False) | score only |
| Q10 | task_completion | (0.0, False) | (0.5, False) | score only |
| Q11 | task_completion | (0.0, False) | (0.5, False) | score only |
| Q12 | task_completion | (0.7, False) | (0.6, False) | score only |
| Q13 | task_completion | (0.0, False) | (0.8, False) | score only |
| Q17 | task_completion | (0.5, False) | (0.7, False) | score only |
| Q18 | task_completion | (0.3, False) | (0.8, False) | score only |
| Q19 | task_completion | (0.5, False) | (0.8, False) | score only |
| Q7 | task_completion | (0.7, False) | (0.6, False) | score only |
| Q10 | evidence_utilization | None | (None, False) | new metric |
| Q13 | evidence_utilization | None | (None, True) | new metric |
