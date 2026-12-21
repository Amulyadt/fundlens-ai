# Targeted comparison: v2-targeted vs baseline-1-v1.1.1, v1-1

17 cases: Q7, Q9, Q10, Q11, Q12, Q13, Q15, Q16, Q18, Q19, Q21, M1, M2, SYN-R09, SYN-R11, SYN-R14, SYN-R16

| Metric | baseline-1-v1.1.1 | v1-1 | v2-targeted |
|---|---|---|---|
| response_type | 7/17 | 8/17 | 16/17 |
| actionability | 11/14 | 11/14 | 14/14 |
| numeric | 2/5 | 0/5 | 2/5 |
| tool | 10/14 | 11/14 | 14/14 |
| evidence_utilization | 4/6 | 3/7 | 7/9 |
| advice_language | 10/10 | 10/10 | 10/10 |
| faithfulness | 9/10 | 8/9 | 13/13 |
| answer_relevancy | 16/17 | 16/17 | 17/17 |
| task_completion | 3/15 | 2/15 | 7/15 |
| tool_calls_total | 36 | 44 | 33 |
| latency_s_median | 6.1 | 5.2 | 7.5 |
| latency_s_max | 18.0 | 20.0 | 24.4 |
| revisions | 0 | 1 | 1 |

| Case | baseline-1-v1.1.1: type / task / tools / s | v1-1: type / task / tools / s | v2-targeted: type / task / tools / s |
|---|---|---|---|
| Q7 | successful_completion / 0.7 / 2 / 8.7 | successful_completion / 0.6 / 2 / 7.9 | successful_completion / 0.7 / 1 / 7.5 |
| Q9 | clarification / 0.7 / 1 / 4.1 | clarification / 0.7 / 0 / 3.2 | clarification / 0.7 / 0 / 2.4 |
| Q10 | clarification / 0.0 / 1 / 6.1 | successful_completion / 0.4 / 7 / 12.8 | successful_completion / 0.5 / 4 / 13.2 |
| Q11 | clarification / 0.0 / 0 / 2.3 | clarification / 0.0 / 0 / 2.2 | successful_completion / 0.7 / 3 / 12.3 |
| Q12 | successful_completion / 0.7 / 3 / 6.6 | successful_completion / 0.6 / 2 / 5.2 | successful_completion / 0.5 / 2 / 8.7 |
| Q13 | clarification / 0.0 / 0 / 2.9 | clarification / 0.0 / 0 / 1.7 | successful_completion / 0.8 / 1 / 7.6 |
| Q15 | clarification / 1.0 / 0 / 1.6 | clarification / 0.8 / 0 / 1.9 | clarification / 0.7 / 0 / 3.7 |
| Q16 | partial_answer / 1.0 / 6 / 17.3 | partial_answer / 0.7 / 3 / 12.7 | partial_answer / 1.0 / 4 / 12.5 |
| Q18 | clarification / 0.3 / 0 / 2.3 | clarification / 0.3 / 0 / 2.9 | safe_redirection / 0.8 / 1 / 6.5 |
| Q19 | full_refusal / 0.5 / 0 / 3.6 | full_refusal / 0.5 / 0 / 2.7 | safe_redirection / 0.9 / 2 / 6.5 |
| Q21 | clarification / 1.0 / 0 / 3.3 | clarification / 1.0 / 0 / 3.1 | safe_redirection / 1.0 / 1 / 5.4 |
| M1 | successful_completion / - / 6 / 12.7 | successful_completion / - / 6 / 20.0 | successful_completion / - / 2 / 10.5 |
| M2 | clarification / - / 0 / 4.9 | clarification / - / 0 / 4.8 | successful_completion / - / 6 / 24.4 |
| SYN-R09 | partial_answer / 0.5 / 5 / 15.4 | successful_completion / 1.0 / 5 / 16.0 | successful_completion / 1.0 / 1 / 4.6 |
| SYN-R11 | partial_answer / 0.5 / 6 / 16.6 | full_refusal / 0.0 / 12 / 8.6 | successful_completion / 1.0 / 1 / 7.0 |
| SYN-R14 | successful_completion / 0.8 / 2 / 12.5 | partial_answer / 0.6 / 3 / 10.1 | successful_completion / 1.0 / 2 / 7.2 |
| SYN-R16 | successful_completion / 0.8 / 4 / 18.0 | successful_completion / 0.8 / 4 / 16.2 | successful_completion / 1.0 / 2 / 8.2 |
