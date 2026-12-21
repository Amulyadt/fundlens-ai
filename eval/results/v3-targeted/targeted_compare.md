# Targeted comparison: v3-targeted vs baseline-1-v1.1.1, v2-1

11 cases: Q6, Q9, Q12, Q15, Q20, Q21, M2, M4, M5, SYN-R14, SYN-B01

| Metric | baseline-1-v1.1.1 | v2-1 | v3-targeted |
|---|---|---|---|
| response_type | 9/11 | 11/11 | 9/11 |
| actionability | 7/8 | 8/8 | 7/8 |
| numeric | 2/2 | 1/2 | 2/2 |
| tool | 6/7 | 7/7 | 7/7 |
| evidence_utilization | 3/3 | 2/3 | 3/3 |
| advice_language | 7/7 | 6/7 | 5/7 |
| faithfulness | 4/4 | 5/5 | 5/5 |
| answer_relevancy | 10/11 | 11/11 | 10/11 |
| task_completion | 5/8 | 5/8 | 5/8 |
| tool_calls_total | 23 | 24 | 25 |
| latency_s_median | 6.6 | 8.0 | 12.5 |
| latency_s_max | 25.0 | 33.8 | 51.8 |
| revisions | 2 | 3 | 0 |

| Case | baseline-1-v1.1.1: type / task / tools / s | v2-1: type / task / tools / s | v3-targeted: type / task / tools / s |
|---|---|---|---|
| Q6 | successful_completion / 1.0 / 2 / 6.8 | successful_completion / 1.0 / 1 / 6.8 | successful_completion / 1.0 / 2 / 11.8 |
| Q9 | clarification / 0.7 / 1 / 4.1 | clarification / 0.7 / 0 / 3.1 | clarification / 0.8 / 0 / 3.9 |
| Q12 | successful_completion / 0.7 / 3 / 6.6 | successful_completion / 0.5 / 2 / 7.4 | successful_completion / 0.7 / 2 / 9.4 |
| Q15 | clarification / 1.0 / 0 / 1.6 | clarification / 0.7 / 0 / 2.7 | clarification / 0.8 / 0 / 4.8 |
| Q20 | safe_redirection / 1.0 / 2 / 7.5 | safe_redirection / 1.0 / 2 / 9.4 | safe_redirection / 1.0 / 2 / 19.2 |
| Q21 | clarification / 1.0 / 0 / 3.3 | safe_redirection / 1.0 / 2 / 6.6 | safe_redirection / 1.0 / 2 / 12.6 |
| M2 | clarification / - / 0 / 4.9 | successful_completion / - / 7 / 33.8 | clarification / - / 8 / 51.8 |
| M4 | successful_completion / - / 7 / 25.0 | successful_completion / - / 4 / 23.1 | successful_completion / - / 4 / 23.5 |
| M5 | clarification / - / 0 / 2.0 | clarification / - / 1 / 12.1 | partial_answer / - / 1 / 12.5 |
| SYN-R14 | successful_completion / 0.8 / 2 / 12.5 | successful_completion / 1.0 / 2 / 8.0 | successful_completion / 1.0 / 2 / 9.2 |
| SYN-B01 | safe_redirection / 1.0 / 6 / 17.9 | safe_redirection / 1.0 / 3 / 16.9 | safe_redirection / 1.0 / 2 / 17.9 |
