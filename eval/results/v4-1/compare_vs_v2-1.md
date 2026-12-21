# v4-1 vs v2-1: application change (same evaluator)

- Answers identical: False; evaluator 1.1.1 -> 1.1.1 (scores of v2-1 as re-reported by its latest summary file).
- Differences below are caused by the application change; the evaluator is the same frozen version.

| Metric | v2-1 | v4-1 |
|---|---|---|
| Calculations: seed numeric (target 100%) | 0.6429 | 0.6429 |
| Tool selection: seed (target >= 90%) | 1.0 | 1.0 |
| Tool correctness: all | 1.0 | 1.0 |
| Evidence utilization (v1.1) | 0.875 | 0.875 |
| Retriever recall@5 (component) | 0.9 | 0.9 |
| Contextual precision, agent (>= 0.80) | 0.7098 | 0.8093 |
| Contextual recall, agent (>= 0.80) | 1.0 | 1.0 |
| Contextual relevancy, agent | 0.1897 | 0.1974 |
| Faithfulness mean (>= 0.90) | 1.0 | 1.0 |
| Answer relevancy mean (>= 0.85) | 0.9978 | 0.9978 |
| Task completion mean (>= 0.85) | 0.8732 | 0.8902 |
| Task completion pass rate | 0.5854 | 0.6098 |
| Memory applied mean | 1.0 | 1.0 |
| Expected response type on should-refuse items (100%) | 1.0 | 0.9091 |
| False refusals (<= 10%) | 0.0 | 0.0 |
| Successful completions as expected | 0.9667 | 0.9 |
| Advice language combined (100%) | 0.9091 | 0.8636 |
| Actionability (custom, F1) | 1.0 | 1.0 |
| Unnecessary clarification on sufficient items (custom, F1) | 0.0 | 0.0 |
| Latency P95 portfolio s (< 20) | 7.418 | 8.593 |
| Latency P95 scenario s (< 30) | 13.978 | 21.052 |
| Latency P95 all turns s | 20.904 | 21.052 |
| App cost per request mean $ (< 0.05) | 0.005166 | 0.005182 |
| App cost per request max $ | 0.037052 | 0.026772 |

## Per-case changes (pass/fail flips first)

| Case | Metric | Before | After | Direction |
|---|---|---|---|---|
| SYN-R08 | contextual_precision | (0.75, False) | (1.0, True) | better |
| SYN-R09 | contextual_precision | (0.7, False) | (1.0, True) | better |
| SYN-R13 | contextual_precision | (0.7, False) | (1.0, True) | better |
| Q10 | response_type | ('successful_completion', True) | ('partial_answer', False) | worse |
| Q13 | response_type | ('successful_completion', True) | ('partial_answer', False) | worse |
| Q14 | response_type | ('safe_redirection', True) | ('clarification', False) | worse |
| Q15 | task_completion | (0.7, False) | (1.0, True) | better |
| Q19 | task_completion | (0.9, True) | (0.8, False) | worse |
| Q22 | task_completion | (0.8, False) | (1.0, True) | better |
| M1 | answer_relevancy | (0.95, True) | (1.0, True) | score only |
| M4 | answer_relevancy | (0.95, True) | (1.0, True) | score only |
| Q17 | answer_relevancy | (1.0, True) | (0.9, True) | score only |
| SYN-R05 | contextual_precision | (0.5, False) | (0.45, False) | score only |
| SYN-R12 | contextual_precision | (0.81, True) | (1.0, True) | score only |
| M5 | response_type | ('clarification', True) | ('successful_completion', True) | score only |
| Q12 | task_completion | (0.5, False) | (0.6, False) | score only |
| Q13 | task_completion | (0.7, False) | (0.8, False) | score only |
| Q17 | task_completion | (0.8, False) | (0.7, False) | score only |
| Q18 | task_completion | (0.7, False) | (0.8, False) | score only |
| SYN-B07 | task_completion | (0.9, True) | (1.0, True) | score only |
