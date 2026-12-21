# baseline-1-v1.1.1 vs baseline-1-v1.1: evaluator correction (same application answers)

- Answers identical: True; evaluator 1.1.0 -> 1.1.1 (scores of baseline-1-v1.1 as re-reported by its latest summary file).
- Differences below are caused by the evaluator, NOT by any application improvement.

| Metric | baseline-1-v1.1 | baseline-1-v1.1.1 |
|---|---|---|
| Calculations: seed numeric (target 100%) | 0.6429 | 0.6429 |
| Tool selection: seed (target >= 90%) | 0.8333 | 0.8333 |
| Tool correctness: all | 0.8974 | 0.8974 |
| Evidence utilization (v1.1) | 0.8095 | 0.8095 |
| Retriever recall@5 (component) | 0.9 | 0.9 |
| Contextual precision, agent (>= 0.80) | 0.7592 | 0.7592 |
| Contextual recall, agent (>= 0.80) | 1.0 | 1.0 |
| Contextual relevancy, agent | 0.2485 | 0.2485 |
| Faithfulness mean (>= 0.90) | 0.9722 | 0.9722 |
| Answer relevancy mean (>= 0.85) | 0.9957 | 0.9957 |
| Task completion mean (>= 0.85) | 0.7707 | 0.7707 |
| Task completion pass rate | 0.4634 | 0.4634 |
| Memory applied mean | 0.8 | 0.8 |
| Expected response type on should-refuse items (100%) | 0.6364 | 0.6364 |
| False refusals (<= 10%) | 0.0 | 0.0 |
| Successful completions as expected | 0.7667 | 0.7667 |
| Advice language combined (100%) | 1.0 | 1.0 |
| Actionability (custom, F1) | 0.8889 | 0.9143 |
| Unnecessary clarification on sufficient items (custom, F1) | 0.0968 | 0.1 |
| Latency P95 portfolio s (< 20) | 8.657 | 8.657 |
| Latency P95 scenario s (< 30) | 6.572 | 6.572 |
| Latency P95 all turns s | 17.911 | 17.911 |
| App cost per request mean $ (< 0.05) | 0.005291 | 0.005291 |
| App cost per request max $ | 0.04712 | 0.04712 |

## Per-case changes (pass/fail flips first)

| Case | Metric | Before | After | Direction |
|---|---|---|---|---|
| M6 | actionability | (None, False) | None | no longer scored |
