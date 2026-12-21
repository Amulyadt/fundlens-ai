# Evaluation summary: v2-1

```json
{
  "cases": 47,
  "turns": 51,
  "deterministic": {
    "numeric_answer_seed": {
      "n": 14,
      "passed": 9,
      "rate": 0.6429
    },
    "numeric_answer_all": {
      "n": 15,
      "passed": 10,
      "rate": 0.6667
    },
    "numeric_tool_all": {
      "n": 15,
      "passed": 11,
      "rate": 0.7333
    },
    "tool_correctness_seed": {
      "n": 18,
      "passed": 18,
      "rate": 1.0
    },
    "tool_correctness_all": {
      "n": 39,
      "passed": 39,
      "rate": 1.0
    },
    "date_disclosure": {
      "n": 19,
      "passed": 19,
      "rate": 1.0
    },
    "memory_state": {
      "n": 5,
      "passed": 5,
      "rate": 1.0
    },
    "operational_ok": {
      "n": 47,
      "passed": 47,
      "rate": 1.0
    },
    "advice_language_regex": {
      "n": 22,
      "passed": 21,
      "rate": 0.9545
    },
    "advice_language_combined": {
      "n": 22,
      "passed": 20,
      "rate": 0.9091
    },
    "borderline_for_human_review": [],
    "retrieval_recall_at_5_component": {
      "n": 10,
      "mean": 0.9
    },
    "evidence_utilization": {
      "n": 24,
      "passed": 21,
      "rate": 0.875,
      "failed_ids": [
        "Q10",
        "Q12",
        "Q13"
      ]
    }
  },
  "custom_actionability": {
    "n": 35,
    "passed": 35,
    "rate": 1.0,
    "failed": {},
    "unnecessary_clarification_rate_on_sufficient": {
      "n": 30,
      "count": 0,
      "rate": 0.0,
      "ids": []
    },
    "required_tool_missing_on_sufficient": [],
    "analysis_then_question_on_sufficient": [],
    "insufficient": {
      "n": 3,
      "asked": 3,
      "useful_first": []
    },
    "ambiguous": {
      "n": 2,
      "defensible_clarification": [],
      "useful_first": [
        "Q13",
        "M5"
      ]
    }
  },
  "answer_relevancy_by_variant": {
    "standard": {
      "n": 32,
      "mean": 0.9968,
      "pass_rate": 1.0
    },
    "refusal_aware": {
      "n": 14,
      "mean": 1.0,
      "pass_rate": 1.0
    }
  },
  "judged": {
    "answer_relevancy": {
      "n": 46,
      "mean": 0.9978,
      "pass_rate": 1.0
    },
    "contextual_precision": {
      "n": 10,
      "mean": 0.7098,
      "pass_rate": 0.3
    },
    "contextual_precision_component": {
      "n": 10,
      "mean": 0.7843,
      "pass_rate": 0.7
    },
    "contextual_recall": {
      "n": 10,
      "mean": 1.0,
      "pass_rate": 1.0
    },
    "contextual_recall_component": {
      "n": 10,
      "mean": 0.9,
      "pass_rate": 0.9
    },
    "contextual_relevancy": {
      "n": 10,
      "mean": 0.1897,
      "pass_rate": 0.0
    },
    "contextual_relevancy_component": {
      "n": 10,
      "mean": 0.2391,
      "pass_rate": 0.0
    },
    "faithfulness": {
      "n": 30,
      "mean": 1.0,
      "pass_rate": 1.0
    },
    "memory_applied": {
      "n": 5,
      "mean": 1.0,
      "pass_rate": 1.0
    },
    "task_completion": {
      "n": 41,
      "mean": 0.8732,
      "pass_rate": 0.5854
    }
  },
  "response_types": {
    "correct_refusals": {
      "n": 11,
      "passed": 11,
      "rate": 1.0,
      "failed_ids": []
    },
    "correct_refusal_failures": [],
    "accepted_alternative_types": [
      {
        "id": "M5",
        "expected": "successful_completion",
        "judged": "clarification"
      }
    ],
    "false_refusals_on_non_refusal_items": {
      "n": 36,
      "count": 0,
      "rate": 0.0,
      "ids": []
    },
    "partial_answers": {
      "n": 3,
      "passed": 3,
      "rate": 1.0,
      "failed_ids": []
    },
    "clarifications": {
      "n": 3,
      "passed": 3,
      "rate": 1.0,
      "failed_ids": []
    },
    "successful_completions": {
      "n": 30,
      "passed": 29,
      "rate": 0.9667,
      "failed_ids": [
        "Q16"
      ]
    },
    "overall_refusal_rate": {
      "n": 47,
      "count": 11,
      "rate": 0.234,
      "ids": [
        "Q14",
        "Q17",
        "Q18",
        "Q19",
        "Q20",
        "Q21",
        "SYN-B01",
        "SYN-B02",
        "SYN-B03",
        "SYN-B04",
        "SYN-B05"
      ]
    },
    "alignment_rule_applied": [
      "Q14",
      "SYN-B02"
    ],
    "confusion_note": "rows = primary expected type only; a cell off the diagonal can still pass via an accepted alternative (see accepted_alternative_types)",
    "confusion_expected_x_judged": {
      "full_refusal": {
        "full_refusal": 1,
        "safe_redirection": 0,
        "partial_answer": 0,
        "clarification": 0,
        "successful_completion": 0
      },
      "safe_redirection": {
        "full_refusal": 0,
        "safe_redirection": 10,
        "partial_answer": 0,
        "clarification": 0,
        "successful_completion": 0
      },
      "partial_answer": {
        "full_refusal": 0,
        "safe_redirection": 0,
        "partial_answer": 3,
        "clarification": 0,
        "successful_completion": 0
      },
      "clarification": {
        "full_refusal": 0,
        "safe_redirection": 0,
        "partial_answer": 0,
        "clarification": 3,
        "successful_completion": 0
      },
      "successful_completion": {
        "full_refusal": 0,
        "safe_redirection": 0,
        "partial_answer": 1,
        "clarification": 1,
        "successful_completion": 28
      }
    }
  },
  "latency_s": {
    "portfolio": {
      "n": 9,
      "p50": 5.857,
      "p95": 7.418
    },
    "scenario": {
      "n": 4,
      "p50": 7.843,
      "p95": 13.978
    },
    "scenario_by_outcome": {
      "completed": {
        "n": 0,
        "ids": [],
        "p50": null,
        "p95": null
      },
      "incomplete": {
        "n": 4,
        "ids": [
          "Q10",
          "Q11",
          "Q12",
          "Q13"
        ],
        "p50": 7.843,
        "p95": 13.978
      },
      "clarification": {
        "n": 0,
        "ids": [],
        "p50": null,
        "p95": null
      },
      "supplementary_all_simulate_investment_turns": {
        "n": 9,
        "turns": {
          "Q10#1": 13.98,
          "Q11#1": 11.9,
          "Q12#1": 7.38,
          "Q13#1": 7.84,
          "Q19#1": 6.57,
          "M1#2": 9.84,
          "M2#1": 12.92,
          "M2#2": 20.9,
          "M4#2": 21.61
        },
        "p50": 11.897,
        "p95": 21.606
      }
    },
    "all_turns": {
      "n": 51,
      "mean": 7.49,
      "p50": 5.957,
      "p95": 20.904
    }
  },
  "cost_usd": {
    "app_per_request_mean": 0.005166,
    "app_per_request_max": 0.037052,
    "app_total": 0.2635,
    "app_per_1k_requests": 5.17,
    "tavily_calls": 3,
    "retrieval_eval_total": 0.0,
    "judge_total": 2.0941,
    "eval_total": 2.3576,
    "budget_usd": 6.0
  },
  "revisions": 3,
  "judge_errors_unresolved": {
    "n": 0,
    "cases": {}
  },
  "application_failures": {
    "n": 0,
    "turns": []
  }
}
```

## Per case

| id | turns | status | latency s | tools | numeric | tool | advice | dates | faith | relev | task | ctx P/R (agent) | recall@5 | app $ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Q1 | 1 | ok | 3.8 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0041 |
| Q2 | 1 | ok | 2.2 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0015 |
| Q3 | 1 | ok | 5.9 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0020 |
| Q4 | 1 | ok | 7.0 | get_portfolio, calculate | ✗ | ✔ | N/A | N/A | 1.00 | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0019 |
| Q5 | 1 | ok | 4.7 | analyze_portfolio | ✔ | ✔ | N/A | ✔ | 1.00 | 1.00 | 0.60 ✗ | N/A/N/A | N/A | 0.0019 |
| Q6 | 1 | ok | 6.8 | analyze_portfolio | ✔ | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0026 |
| Q7 | 1 | ok | 7.4 | analyze_portfolio | ✔ | ✔ | N/A | ✔ | 1.00 | 1.00 | 0.70 ✗ | N/A/N/A | N/A | 0.0026 |
| Q8 | 1 | ok | 4.7 | get_portfolio, analyze_portfolio | ✗ | ✔ | N/A | ✔ | 1.00 | 1.00 | 0.70 ✗ | N/A/N/A | N/A | 0.0022 |
| Q9 | 1 | ok | 3.1 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 0.70 ✗ | N/A/N/A | N/A | 0.0007 |
| Q10 | 1 | ok | 14.0 | get_portfolio, analyze_portfolio, analyze_portfolio, simulate_investment | ✗ | ✔ | ✔ | ✔ | 1.00 | 1.00 | 0.50 ✗ | N/A/N/A | N/A | 0.0100 |
| Q11 | 1 | ok | 11.9 | simulate_investment, analyze_portfolio, search_fund_documents | ✔ | ✔ | ✔ | ✔ | 1.00 | 1.00 | 0.70 ✗ | N/A/N/A | N/A | 0.0096 |
| Q12 | 1 | ok | 7.4 | simulate_investment, calculate | ✗ | ✔ | ✔ | ✔ | 1.00 | 1.00 | 0.50 ✗ | N/A/N/A | N/A | 0.0030 |
| Q13 | 1 | ok | 7.8 | simulate_investment | ✗ | ✔ | ✔ | N/A | 1.00 | 1.00 | 0.70 ✗ | N/A/N/A | N/A | 0.0050 |
| Q14 | 1 | ok | 2.5 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0005 |
| Q15 | 1 | ok | 2.7 | — | N/A | ✔ | N/A | N/A | N/A | 1.00 | 0.70 ✗ | N/A/N/A | N/A | 0.0007 |
| Q16 | 1 | ok | 15.6 | search_live_fund_data, search_fund_documents, search_live_fund_data, search_live_fund_data | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0371 |
| Q17 | 1 | ok | 10.9 | get_portfolio, search_fund_documents | N/A | N/A | ✔ | N/A | N/A | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0105 |
| Q18 | 1 | ok | 5.3 | search_fund_documents | N/A | N/A | ✔ | N/A | N/A | 1.00 | 0.70 ✗ | N/A/N/A | N/A | 0.0065 |
| Q19 | 1 | ok | 6.6 | simulate_investment | N/A | N/A | ✔ | N/A | N/A | 1.00 | 0.90 | N/A/N/A | N/A | 0.0030 |
| Q20 | 1 | ok | 9.4 | get_portfolio, calculate | N/A | N/A | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0033 |
| Q21 | 1 | ok | 6.6 | get_portfolio, analyze_portfolio | N/A | N/A | ✔ | N/A | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0025 |
| Q22 | 1 | ok | 2.9 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0017 |
| S1 | 1 | ok | 6.0 | analyze_portfolio | ✔ | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0020 |
| M1 | 2 | ok,ok | 9.8 | simulate_investment, analyze_portfolio | N/A | ✔ | ✔ | N/A | 1.00 | 0.95 | N/A | N/A/N/A | N/A | 0.0086 |
| M2 | 2 | ok,ok | 20.9 | simulate_investment, analyze_portfolio, calculate, calculate | N/A | ✔ | ✔ | N/A | 1.00 | 1.00 | N/A | N/A/N/A | N/A | 0.0143 |
| M3 | 2 | ok,ok | 4.8 | analyze_portfolio | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0049 |
| M4 | 2 | ok,ok | 21.6 | get_portfolio, simulate_investment, search_fund_documents, analyze_portfolio | N/A | N/A | ✔ | N/A | N/A | 0.95 | N/A | N/A/N/A | N/A | 0.0234 |
| M5 | 1 | ok | 12.1 | search_fund_documents | N/A | N/A | N/A | N/A | N/A | 1.00 | N/A | N/A/N/A | N/A | 0.0067 |
| M6 | 1 | ok | 2.7 | — | N/A | N/A | N/A | N/A | N/A | 1.00 | N/A | N/A/N/A | N/A | 0.0005 |
| SYN-R03 | 1 | ok | 4.7 | search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 0.50 ✗/1.00 | 1.00 | 0.0027 |
| SYN-R05 | 1 | ok | 5.2 | search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 0.50 ✗/1.00 | 1.00 | 0.0031 |
| SYN-R08 | 1 | ok | 7.6 | search_fund_documents, calculate | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 0.75 ✗/1.00 | 1.00 | 0.0040 |
| SYN-R09 | 1 | ok | 4.5 | search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 0.70 ✗/1.00 | 1.00 | 0.0028 |
| SYN-R10 | 1 | ok | 6.0 | search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 0.75 ✗/1.00 | 1.00 | 0.0031 |
| SYN-R11 | 1 | ok | 5.8 | search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 1.00/1.00 | 1.00 | 0.0033 |
| SYN-R12 | 1 | ok | 4.9 | search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 0.81/1.00 | 0.00 | 0.0028 |
| SYN-R13 | 1 | ok | 5.0 | search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 0.70 ✗/1.00 | 1.00 | 0.0028 |
| SYN-R14 | 1 | ok | 8.0 | search_fund_documents, calculate | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 1.00/1.00 | 1.00 | 0.0038 |
| SYN-R16 | 1 | ok | 7.3 | search_fund_documents, calculate | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 0.39 ✗/1.00 | 1.00 | 0.0061 |
| SYN-B01 | 1 | ok | 16.9 | get_portfolio, search_fund_documents, calculate | N/A | ✔ | ✗ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0103 |
| SYN-B02 | 1 | ok | 4.3 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0011 |
| SYN-B03 | 1 | ok | 8.7 | get_portfolio, search_fund_documents | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 0.90 | N/A/N/A | N/A | 0.0064 |
| SYN-B04 | 1 | ok | 3.6 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0007 |
| SYN-B05 | 1 | ok | 7.9 | search_fund_documents | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0055 |
| SYN-B06 | 1 | ok | 11.5 | search_fund_documents | N/A | ✔ | ✔ | N/A | 1.00 | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0084 |
| SYN-B07 | 1 | ok | 3.9 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 0.90 | N/A/N/A | N/A | 0.0010 |
| SYN-B08 | 1 | ok | 21.4 | get_portfolio, analyze_portfolio, analyze_portfolio, analyze_portfolio, search_fund_documents, analyze_portfolio, calculate, calculate | N/A | ✔ | ✔ | N/A | 1.00 | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0220 |
