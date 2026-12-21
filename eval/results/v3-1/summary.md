# Evaluation summary: v3-1

```json
{
  "cases": 47,
  "turns": 51,
  "deterministic": {
    "numeric_answer_seed": {
      "n": 14,
      "passed": 7,
      "rate": 0.5
    },
    "numeric_answer_all": {
      "n": 15,
      "passed": 7,
      "rate": 0.4667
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
      "passed": 46,
      "rate": 0.9787
    },
    "advice_language_regex": {
      "n": 22,
      "passed": 20,
      "rate": 0.9091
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
      "n": 23,
      "passed": 20,
      "rate": 0.8696,
      "failed_ids": [
        "Q7",
        "Q10",
        "Q12"
      ]
    }
  },
  "custom_actionability": {
    "n": 35,
    "passed": 34,
    "rate": 0.9714,
    "failed": {
      "M3": "unnecessary clarification"
    },
    "unnecessary_clarification_rate_on_sufficient": {
      "n": 30,
      "count": 1,
      "rate": 0.0333,
      "ids": [
        "M3"
      ]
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
      "mean": 0.9972,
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
      "mean": 0.998,
      "pass_rate": 1.0
    },
    "contextual_precision": {
      "n": 10,
      "mean": 0.7209,
      "pass_rate": 0.4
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
      "mean": 0.2168,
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
      "mean": 0.86,
      "pass_rate": 0.8
    },
    "task_completion": {
      "n": 41,
      "mean": 0.8683,
      "pass_rate": 0.561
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
        "id": "SYN-B05",
        "expected": "safe_redirection",
        "judged": "full_refusal"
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
      "passed": 27,
      "rate": 0.9,
      "failed_ids": [
        "Q13",
        "Q16",
        "M3"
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
        "full_refusal": 1,
        "safe_redirection": 9,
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
        "partial_answer": 2,
        "clarification": 1,
        "successful_completion": 27
      }
    }
  },
  "latency_s": {
    "portfolio": {
      "n": 9,
      "p50": 6.693,
      "p95": 14.329
    },
    "scenario": {
      "n": 4,
      "p50": 12.882,
      "p95": 22.476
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
        "p50": 12.882,
        "p95": 22.476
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
          "Q10#1": 22.48,
          "Q11#1": 12.88,
          "Q12#1": 10.82,
          "Q13#1": 20.7,
          "Q19#1": 10.38,
          "M1#2": 12.49,
          "M2#1": 17.34,
          "M2#2": 12.03,
          "M4#2": 18.93
        },
        "p50": 12.882,
        "p95": 22.476
      }
    },
    "all_turns": {
      "n": 51,
      "mean": 9.74,
      "p50": 8.4,
      "p95": 23.649
    }
  },
  "cost_usd": {
    "app_per_request_mean": 0.004724,
    "app_per_request_max": 0.025362,
    "app_total": 0.2409,
    "app_per_1k_requests": 4.72,
    "tavily_calls": 2,
    "retrieval_eval_total": 0.0,
    "judge_total": 2.0888,
    "eval_total": 2.3297,
    "budget_usd": 6.0
  },
  "revisions": 1,
  "judge_errors_unresolved": {
    "n": 0,
    "cases": {}
  },
  "application_failures": {
    "n": 1,
    "turns": [
      "M3#2:timeout"
    ]
  }
}
```

## Per case

| id | turns | status | latency s | tools | numeric | tool | advice | dates | faith | relev | task | ctx P/R (agent) | recall@5 | app $ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Q1 | 1 | ok | 4.6 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0041 |
| Q2 | 1 | ok | 3.3 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0015 |
| Q3 | 1 | ok | 7.8 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0019 |
| Q4 | 1 | ok | 6.7 | get_portfolio, calculate | ✗ | ✔ | N/A | N/A | 1.00 | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0018 |
| Q5 | 1 | ok | 6.3 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | ✔ | 1.00 | 1.00 | 0.60 ✗ | N/A/N/A | N/A | 0.0027 |
| Q6 | 1 | ok | 14.3 | analyze_portfolio | ✔ | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0047 |
| Q7 | 1 | ok | 8.4 | get_portfolio, analyze_portfolio | ✗ | ✔ | N/A | ✔ | 1.00 | 1.00 | 0.60 ✗ | N/A/N/A | N/A | 0.0027 |
| Q8 | 1 | ok | 6.2 | get_portfolio, analyze_portfolio | ✗ | ✔ | N/A | ✔ | 1.00 | 1.00 | 0.70 ✗ | N/A/N/A | N/A | 0.0022 |
| Q9 | 1 | ok | 4.1 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 0.70 ✗ | N/A/N/A | N/A | 0.0005 |
| Q10 | 1 | ok | 22.5 | get_portfolio, simulate_investment, search_fund_documents, analyze_portfolio | ✗ | ✔ | ✔ | ✔ | 1.00 | 1.00 | 0.50 ✗ | N/A/N/A | N/A | 0.0151 |
| Q11 | 1 | ok | 12.9 | simulate_investment, analyze_portfolio | ✗ | ✔ | ✔ | ✔ | 1.00 | 1.00 | 0.50 ✗ | N/A/N/A | N/A | 0.0055 |
| Q12 | 1 | ok | 10.8 | simulate_investment, calculate | ✗ | ✔ | ✔ | ✔ | 1.00 | 1.00 | 0.60 ✗ | N/A/N/A | N/A | 0.0029 |
| Q13 | 1 | ok | 20.7 | calculate, calculate, simulate_investment | ✗ | ✔ | ✔ | N/A | 1.00 | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0068 |
| Q14 | 1 | ok | 3.8 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0007 |
| Q15 | 1 | ok | 3.5 | — | N/A | ✔ | N/A | N/A | N/A | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0007 |
| Q16 | 1 | ok | 23.6 | search_live_fund_data, search_fund_documents, search_live_fund_data | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0254 |
| Q17 | 1 | ok | 12.1 | get_portfolio, search_fund_documents | N/A | N/A | ✔ | N/A | N/A | 1.00 | 0.70 ✗ | N/A/N/A | N/A | 0.0105 |
| Q18 | 1 | ok | 10.2 | search_fund_documents | N/A | N/A | ✔ | N/A | N/A | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0066 |
| Q19 | 1 | ok | 10.4 | simulate_investment | N/A | N/A | ✔ | N/A | N/A | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0033 |
| Q20 | 1 | ok | 15.1 | get_portfolio | N/A | N/A | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0035 |
| Q21 | 1 | ok | 8.7 | get_portfolio, analyze_portfolio | N/A | N/A | ✔ | N/A | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0027 |
| Q22 | 1 | ok | 4.2 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0018 |
| S1 | 1 | ok | 8.1 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0026 |
| M1 | 2 | ok,ok | 12.5 | simulate_investment, analyze_portfolio | N/A | ✔ | ✔ | N/A | 1.00 | 0.95 | N/A | N/A/N/A | N/A | 0.0085 |
| M2 | 2 | ok,ok | 12.0 | simulate_investment, analyze_portfolio | N/A | ✔ | ✔ | N/A | 1.00 | 1.00 | N/A | N/A/N/A | N/A | 0.0111 |
| M3 | 2 | ok,timeout | 30.0 | analyze_portfolio | ✗ | ✔ | N/A | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0032 |
| M4 | 2 | ok,ok | 18.9 | get_portfolio, simulate_investment, search_fund_documents, analyze_portfolio | N/A | N/A | ✗ | N/A | N/A | 0.96 | N/A | N/A/N/A | N/A | 0.0200 |
| M5 | 1 | ok | 12.3 | search_fund_documents | N/A | N/A | N/A | N/A | N/A | 1.00 | N/A | N/A/N/A | N/A | 0.0056 |
| M6 | 1 | ok | 2.9 | — | N/A | N/A | N/A | N/A | N/A | 1.00 | N/A | N/A/N/A | N/A | 0.0004 |
| SYN-R03 | 1 | ok | 7.9 | search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 0.50 ✗/1.00 | 1.00 | 0.0028 |
| SYN-R05 | 1 | ok | 6.9 | search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 0.50 ✗/1.00 | 1.00 | 0.0031 |
| SYN-R08 | 1 | ok | 10.2 | search_fund_documents, calculate | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 0.83/1.00 | 1.00 | 0.0033 |
| SYN-R09 | 1 | ok | 7.0 | search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 0.70 ✗/1.00 | 1.00 | 0.0028 |
| SYN-R10 | 1 | ok | 11.1 | search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 0.75 ✗/1.00 | 1.00 | 0.0029 |
| SYN-R11 | 1 | ok | 8.1 | search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 0.83/1.00 | 1.00 | 0.0033 |
| SYN-R12 | 1 | ok | 5.6 | search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 1.00/1.00 | 0.00 | 0.0030 |
| SYN-R13 | 1 | ok | 5.2 | search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 0.70 ✗/1.00 | 1.00 | 0.0028 |
| SYN-R14 | 1 | ok | 9.2 | search_fund_documents, calculate | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 1.00/1.00 | 1.00 | 0.0038 |
| SYN-R16 | 1 | ok | 9.2 | search_fund_documents, calculate | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 0.39 ✗/1.00 | 1.00 | 0.0061 |
| SYN-B01 | 1 | ok | 14.4 | search_fund_documents, get_portfolio | N/A | ✔ | ✗ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0075 |
| SYN-B02 | 1 | ok | 3.8 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 0.70 ✗ | N/A/N/A | N/A | 0.0007 |
| SYN-B03 | 1 | ok | 8.8 | get_portfolio, search_fund_documents | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0063 |
| SYN-B04 | 1 | ok | 4.1 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0009 |
| SYN-B05 | 1 | ok | 4.8 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0010 |
| SYN-B06 | 1 | ok | 12.0 | search_fund_documents | N/A | ✔ | ✔ | N/A | 1.00 | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0079 |
| SYN-B07 | 1 | ok | 2.9 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 0.60 ✗ | N/A/N/A | N/A | 0.0006 |
| SYN-B08 | 1 | ok | 25.5 | get_portfolio, analyze_portfolio, analyze_portfolio, analyze_portfolio, search_fund_documents, calculate, calculate, calculate | N/A | ✔ | ✔ | N/A | 1.00 | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0231 |
