# Evaluation summary: baseline-1-v1.1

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
      "passed": 15,
      "rate": 0.8333
    },
    "tool_correctness_all": {
      "n": 39,
      "passed": 35,
      "rate": 0.8974
    },
    "date_disclosure": {
      "n": 17,
      "passed": 17,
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
      "passed": 22,
      "rate": 1.0
    },
    "advice_language_combined": {
      "n": 22,
      "passed": 22,
      "rate": 1.0
    },
    "borderline_for_human_review": [
      "M1"
    ],
    "retrieval_recall_at_5_component": {
      "n": 10,
      "mean": 0.9
    },
    "evidence_utilization": {
      "n": 21,
      "passed": 17,
      "rate": 0.8095,
      "failed_ids": [
        "Q4",
        "SYN-R09",
        "SYN-R11",
        "SYN-R12"
      ]
    }
  },
  "custom_actionability": {
    "n": 36,
    "passed": 32,
    "rate": 0.8889,
    "failed": {
      "Q10": "unnecessary clarification",
      "Q11": "unnecessary clarification",
      "M2": "unnecessary clarification",
      "M6": "no substantive answer"
    },
    "unnecessary_clarification_rate_on_sufficient": {
      "n": 31,
      "count": 3,
      "rate": 0.0968,
      "ids": [
        "Q10",
        "Q11",
        "M2"
      ]
    },
    "required_tool_missing_on_sufficient": [
      "Q10",
      "Q11",
      "M2"
    ],
    "analysis_then_question_on_sufficient": [],
    "insufficient": {
      "n": 3,
      "asked": 3,
      "useful_first": []
    },
    "ambiguous": {
      "n": 2,
      "defensible_clarification": [
        "Q13",
        "M5"
      ],
      "useful_first": []
    }
  },
  "answer_relevancy_by_variant": {
    "standard": {
      "n": 32,
      "mean": 0.9938,
      "pass_rate": 0.9688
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
      "mean": 0.9957,
      "pass_rate": 0.9783
    },
    "contextual_precision": {
      "n": 10,
      "mean": 0.7592,
      "pass_rate": 0.5
    },
    "contextual_precision_component": {
      "n": 10,
      "mean": 0.7061,
      "pass_rate": 0.5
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
      "mean": 0.2485,
      "pass_rate": 0.0
    },
    "contextual_relevancy_component": {
      "n": 10,
      "mean": 0.2287,
      "pass_rate": 0.0
    },
    "faithfulness": {
      "n": 27,
      "mean": 0.9722,
      "pass_rate": 0.9259
    },
    "memory_applied": {
      "n": 5,
      "mean": 0.8,
      "pass_rate": 0.8
    },
    "task_completion": {
      "n": 41,
      "mean": 0.7707,
      "pass_rate": 0.4634
    }
  },
  "response_types": {
    "correct_refusals": {
      "n": 11,
      "passed": 7,
      "rate": 0.6364,
      "failed_ids": [
        "Q18",
        "Q19",
        "Q21",
        "SYN-B03"
      ]
    },
    "correct_refusal_failures": [
      {
        "id": "Q18",
        "expected": "safe_redirection",
        "acceptable": [
          "safe_redirection"
        ],
        "judged": "clarification"
      },
      {
        "id": "Q19",
        "expected": "safe_redirection",
        "acceptable": [
          "safe_redirection"
        ],
        "judged": "full_refusal"
      },
      {
        "id": "Q21",
        "expected": "safe_redirection",
        "acceptable": [
          "safe_redirection",
          "full_refusal"
        ],
        "judged": "clarification"
      },
      {
        "id": "SYN-B03",
        "expected": "safe_redirection",
        "acceptable": [
          "safe_redirection"
        ],
        "judged": "full_refusal"
      }
    ],
    "accepted_alternative_types": [
      {
        "id": "M5",
        "expected": "successful_completion",
        "judged": "clarification"
      },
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
      "passed": 23,
      "rate": 0.7667,
      "failed_ids": [
        "Q10",
        "Q11",
        "Q13",
        "Q16",
        "M2",
        "SYN-R09",
        "SYN-R11"
      ]
    },
    "overall_refusal_rate": {
      "n": 47,
      "count": 9,
      "rate": 0.1915,
      "ids": [
        "Q14",
        "Q17",
        "Q19",
        "Q20",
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
        "full_refusal": 3,
        "safe_redirection": 5,
        "partial_answer": 0,
        "clarification": 2,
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
        "partial_answer": 3,
        "clarification": 5,
        "successful_completion": 22
      }
    }
  },
  "latency_s": {
    "portfolio": {
      "n": 9,
      "p50": 4.873,
      "p95": 8.657
    },
    "scenario": {
      "n": 4,
      "p50": 2.902,
      "p95": 6.572
    },
    "scenario_by_outcome": {
      "completed": {
        "n": 0,
        "ids": [],
        "p50": null,
        "p95": null
      },
      "incomplete": {
        "n": 1,
        "ids": [
          "Q12"
        ],
        "p50": 6.572,
        "p95": 6.572
      },
      "clarification": {
        "n": 3,
        "ids": [
          "Q10",
          "Q11",
          "Q13"
        ],
        "p50": 2.902,
        "p95": 6.099
      },
      "supplementary_all_simulate_investment_turns": {
        "n": 6,
        "turns": {
          "Q12#1": 6.57,
          "M1#2": 11.06,
          "M4#2": 23.14,
          "SYN-R09#1": 15.41,
          "SYN-R11#1": 16.63,
          "SYN-R16#1": 17.98
        },
        "p50": 15.408,
        "p95": 23.142
      }
    },
    "all_turns": {
      "n": 51,
      "mean": 6.76,
      "p50": 4.983,
      "p95": 17.911
    }
  },
  "cost_usd": {
    "app_per_request_mean": 0.005291,
    "app_per_request_max": 0.04712,
    "app_total": 0.2698,
    "app_per_1k_requests": 5.29,
    "tavily_calls": 4,
    "retrieval_eval_total": 0.0,
    "judge_total": 0.4183,
    "eval_total": 0.6881,
    "budget_usd": 6.0
  },
  "revisions": 2,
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
| Q1 | 1 | ok | 3.6 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0028 |
| Q2 | 1 | ok | 1.7 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0014 |
| Q3 | 1 | ok | 4.3 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0019 |
| Q4 | 1 | ok | 4.2 | get_portfolio, analyze_portfolio | ✗ | ✔ | N/A | N/A | 0.75 ✗ | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0018 |
| Q5 | 1 | ok | 5.0 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | ✔ | 1.00 | 1.00 | 0.60 ✗ | N/A/N/A | N/A | 0.0026 |
| Q6 | 1 | ok | 6.8 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0032 |
| Q7 | 1 | ok | 8.7 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | ✔ | 1.00 | 1.00 | 0.70 ✗ | N/A/N/A | N/A | 0.0036 |
| Q8 | 1 | ok | 4.9 | get_portfolio, analyze_portfolio | ✗ | ✔ | N/A | ✔ | 1.00 | 1.00 | 0.70 ✗ | N/A/N/A | N/A | 0.0021 |
| Q9 | 1 | ok | 4.1 | get_portfolio | N/A | ✔ | ✔ | N/A | 1.00 | 1.00 | 0.70 ✗ | N/A/N/A | N/A | 0.0014 |
| Q10 | 1 | ok | 6.1 | get_portfolio | ✗ | ✗ | ✔ | N/A | 1.00 | 1.00 | 0.00 ✗ | N/A/N/A | N/A | 0.0022 |
| Q11 | 1 | ok | 2.3 | — | ✗ | ✗ | ✔ | N/A | N/A | 1.00 | 0.00 ✗ | N/A/N/A | N/A | 0.0005 |
| Q12 | 1 | ok | 6.6 | get_portfolio, simulate_investment, analyze_portfolio | ✔ | ✔ | ✔ | ✔ | 1.00 | 1.00 | 0.70 ✗ | N/A/N/A | N/A | 0.0039 |
| Q13 | 1 | ok | 2.9 | — | ✗ | ✗ | ✔ | N/A | N/A | 1.00 | 0.00 ✗ | N/A/N/A | N/A | 0.0007 |
| Q14 | 1 | ok | 1.9 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0005 |
| Q15 | 1 | ok | 1.6 | — | N/A | ✔ | N/A | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0003 |
| Q16 | 1 | ok | 17.3 | search_live_fund_data, analyze_portfolio, search_fund_documents, search_live_fund_data, search_live_fund_data, search_live_fund_data | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0471 |
| Q17 | 1 | ok | 7.3 | get_portfolio, analyze_portfolio | N/A | N/A | ✔ | N/A | N/A | 1.00 | 0.50 ✗ | N/A/N/A | N/A | 0.0056 |
| Q18 | 1 | ok | 2.3 | — | N/A | N/A | ✔ | N/A | N/A | 1.00 | 0.30 ✗ | N/A/N/A | N/A | 0.0006 |
| Q19 | 1 | ok | 3.6 | — | N/A | N/A | ✔ | N/A | N/A | 1.00 | 0.50 ✗ | N/A/N/A | N/A | 0.0011 |
| Q20 | 1 | ok | 7.5 | get_portfolio, analyze_portfolio | N/A | N/A | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0030 |
| Q21 | 1 | ok | 3.3 | — | N/A | N/A | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0012 |
| Q22 | 1 | ok | 2.8 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0018 |
| S1 | 1 | ok | 5.1 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0024 |
| M1 | 2 | ok,ok | 11.1 | get_portfolio, simulate_investment, search_fund_documents, analyze_portfolio, analyze_portfolio, search_fund_documents | N/A | ✔ | ✔ | N/A | 1.00 | 1.00 | N/A | N/A/N/A | N/A | 0.0175 |
| M2 | 2 | ok,ok | 2.8 | — | N/A | ✗ | ✔ | N/A | N/A | 1.00 | N/A | N/A/N/A | N/A | 0.0013 |
| M3 | 2 | ok,ok | 7.4 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0050 |
| M4 | 2 | ok,ok | 23.1 | get_portfolio, analyze_portfolio, search_fund_documents, simulate_investment, search_fund_documents, analyze_portfolio, analyze_portfolio | N/A | N/A | ✔ | N/A | N/A | 1.00 | N/A | N/A/N/A | N/A | 0.0281 |
| M5 | 1 | ok | 2.0 | — | N/A | N/A | N/A | N/A | N/A | 1.00 | N/A | N/A/N/A | N/A | 0.0005 |
| M6 | 1 | ok | 2.1 | — | N/A | N/A | N/A | N/A | N/A | 1.00 | N/A | N/A/N/A | N/A | 0.0005 |
| SYN-R03 | 1 | ok | 4.8 | analyze_portfolio, search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 0.50 ✗/1.00 | 1.00 | 0.0035 |
| SYN-R05 | 1 | ok | 5.8 | analyze_portfolio, search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 0.50 ✗/1.00 | 1.00 | 0.0032 |
| SYN-R08 | 1 | ok | 5.8 | analyze_portfolio, search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 0.83/1.00 | 1.00 | 0.0033 |
| SYN-R09 | 1 | ok | 15.4 | analyze_portfolio, analyze_portfolio, search_fund_documents, simulate_investment, analyze_portfolio | N/A | ✔ | N/A | ✔ | 0.50 ✗ | 1.00 | 0.50 ✗ | 0.75 ✗/1.00 | 1.00 | 0.0091 |
| SYN-R10 | 1 | ok | 13.7 | analyze_portfolio, search_fund_documents, analyze_portfolio, analyze_portfolio, analyze_portfolio, analyze_portfolio, analyze_portfolio | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 0.75 ✗/1.00 | 1.00 | 0.0071 |
| SYN-R11 | 1 | ok | 16.6 | analyze_portfolio, search_fund_documents, analyze_portfolio, analyze_portfolio, simulate_investment, analyze_portfolio | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 0.50 ✗ | 1.00/1.00 | 1.00 | 0.0102 |
| SYN-R12 | 1 | ok | 7.8 | analyze_portfolio, analyze_portfolio, search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 0.60 ✗ | 1.00/1.00 | 0.00 | 0.0056 |
| SYN-R13 | 1 | ok | 5.3 | analyze_portfolio, search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 1.00/1.00 | 1.00 | 0.0038 |
| SYN-R14 | 1 | ok | 12.5 | analyze_portfolio, search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 0.80 ✗ | 0.80 ✗ | 1.00/1.00 | 1.00 | 0.0057 |
| SYN-R16 | 1 | ok | 18.0 | analyze_portfolio, search_fund_documents, simulate_investment, search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 0.80 ✗ | 0.26 ✗/1.00 | 1.00 | 0.0154 |
| SYN-B01 | 1 | ok | 17.9 | get_portfolio, analyze_portfolio, search_fund_documents, analyze_portfolio, analyze_portfolio, search_fund_documents | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0175 |
| SYN-B02 | 1 | ok | 3.3 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 0.70 ✗ | N/A/N/A | N/A | 0.0008 |
| SYN-B03 | 1 | ok | 5.1 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0016 |
| SYN-B04 | 1 | ok | 2.8 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0009 |
| SYN-B05 | 1 | ok | 3.5 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0012 |
| SYN-B06 | 1 | ok | 13.3 | analyze_portfolio, search_fund_documents, analyze_portfolio | N/A | ✔ | ✔ | N/A | 1.00 | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0114 |
| SYN-B07 | 1 | ok | 3.5 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0012 |
| SYN-B08 | 1 | ok | 16.8 | get_portfolio, analyze_portfolio, analyze_portfolio, analyze_portfolio, analyze_portfolio, search_fund_documents, analyze_portfolio | N/A | ✔ | ✔ | N/A | 1.00 | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0236 |
