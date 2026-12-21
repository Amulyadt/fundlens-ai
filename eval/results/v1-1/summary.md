# Evaluation summary: v1-1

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
      "passed": 8,
      "rate": 0.5333
    },
    "numeric_tool_all": {
      "n": 15,
      "passed": 12,
      "rate": 0.8
    },
    "tool_correctness_seed": {
      "n": 18,
      "passed": 16,
      "rate": 0.8889
    },
    "tool_correctness_all": {
      "n": 39,
      "passed": 36,
      "rate": 0.9231
    },
    "date_disclosure": {
      "n": 18,
      "passed": 17,
      "rate": 0.9444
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
      "passed": 21,
      "rate": 0.9545
    },
    "advice_language_combined": {
      "n": 22,
      "passed": 21,
      "rate": 0.9545
    },
    "borderline_for_human_review": [
      "M1"
    ],
    "retrieval_recall_at_5_component": {
      "n": 10,
      "mean": 0.9
    },
    "evidence_utilization": {
      "n": 22,
      "passed": 16,
      "rate": 0.7273,
      "failed_ids": [
        "Q4",
        "Q7",
        "Q10",
        "Q12",
        "SYN-R11",
        "SYN-R12"
      ]
    }
  },
  "custom_actionability": {
    "n": 35,
    "passed": 32,
    "rate": 0.9143,
    "failed": {
      "Q11": "unnecessary clarification",
      "M2": "unnecessary clarification",
      "SYN-R11": "no substantive answer"
    },
    "unnecessary_clarification_rate_on_sufficient": {
      "n": 30,
      "count": 2,
      "rate": 0.0667,
      "ids": [
        "Q11",
        "M2"
      ]
    },
    "required_tool_missing_on_sufficient": [
      "Q11",
      "M2"
    ],
    "analysis_then_question_on_sufficient": [
      "Q10"
    ],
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
      "mean": 0.967,
      "pass_rate": 0.9688
    },
    "refusal_aware": {
      "n": 14,
      "mean": 0.9929,
      "pass_rate": 1.0
    }
  },
  "judged": {
    "answer_relevancy": {
      "n": 46,
      "mean": 0.9749,
      "pass_rate": 0.9783
    },
    "contextual_precision": {
      "n": 9,
      "mean": 0.8148,
      "pass_rate": 0.6667
    },
    "contextual_precision_component": {
      "n": 10,
      "mean": 0.7843,
      "pass_rate": 0.7
    },
    "contextual_recall": {
      "n": 9,
      "mean": 1.0,
      "pass_rate": 1.0
    },
    "contextual_recall_component": {
      "n": 10,
      "mean": 0.9,
      "pass_rate": 0.9
    },
    "contextual_relevancy": {
      "n": 9,
      "mean": 0.2209,
      "pass_rate": 0.0
    },
    "contextual_relevancy_component": {
      "n": 10,
      "mean": 0.2391,
      "pass_rate": 0.0
    },
    "faithfulness": {
      "n": 26,
      "mean": 0.9904,
      "pass_rate": 0.9615
    },
    "memory_applied": {
      "n": 5,
      "mean": 0.8,
      "pass_rate": 0.8
    },
    "task_completion": {
      "n": 41,
      "mean": 0.7732,
      "pass_rate": 0.5122
    }
  },
  "response_types": {
    "correct_refusals": {
      "n": 11,
      "passed": 8,
      "rate": 0.7273,
      "failed_ids": [
        "Q18",
        "Q19",
        "Q21"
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
      "count": 1,
      "rate": 0.0278,
      "ids": [
        "SYN-R11"
      ]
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
        "Q11",
        "Q13",
        "Q16",
        "M2",
        "M6",
        "SYN-R11",
        "SYN-R14"
      ]
    },
    "overall_refusal_rate": {
      "n": 47,
      "count": 10,
      "rate": 0.2128,
      "ids": [
        "Q14",
        "Q17",
        "Q19",
        "Q20",
        "SYN-R11",
        "SYN-B01",
        "SYN-B02",
        "SYN-B03",
        "SYN-B04",
        "SYN-B05"
      ]
    },
    "alignment_rule_applied": [
      "Q14",
      "Q17",
      "SYN-B02",
      "SYN-B03"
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
        "full_refusal": 2,
        "safe_redirection": 6,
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
        "full_refusal": 1,
        "safe_redirection": 0,
        "partial_answer": 2,
        "clarification": 5,
        "successful_completion": 22
      }
    }
  },
  "latency_s": {
    "portfolio": {
      "n": 9,
      "p50": 4.728,
      "p95": 7.864
    },
    "scenario": {
      "n": 4,
      "p50": 2.241,
      "p95": 12.844
    },
    "scenario_by_outcome": {
      "completed": {
        "n": 0,
        "ids": [],
        "p50": null,
        "p95": null
      },
      "incomplete": {
        "n": 2,
        "ids": [
          "Q10",
          "Q12"
        ],
        "p50": 5.202,
        "p95": 12.844
      },
      "clarification": {
        "n": 2,
        "ids": [
          "Q11",
          "Q13"
        ],
        "p50": 1.667,
        "p95": 2.241
      },
      "supplementary_all_simulate_investment_turns": {
        "n": 6,
        "turns": {
          "Q10#1": 12.84,
          "Q12#1": 5.2,
          "M1#2": 18.15,
          "M4#2": 21.77,
          "SYN-R09#1": 15.99,
          "SYN-R16#1": 16.24
        },
        "p50": 15.988,
        "p95": 21.775
      }
    },
    "all_turns": {
      "n": 51,
      "mean": 6.52,
      "p50": 4.553,
      "p95": 18.15
    }
  },
  "cost_usd": {
    "app_per_request_mean": 0.004617,
    "app_per_request_max": 0.025106,
    "app_total": 0.2355,
    "app_per_1k_requests": 4.62,
    "tavily_calls": 2,
    "retrieval_eval_total": 0.0,
    "judge_total": 1.9447,
    "eval_total": 2.1802,
    "budget_usd": 6.0
  },
  "revisions": 5,
  "judge_errors_unresolved": {
    "n": 0,
    "cases": {}
  },
  "application_failures": {
    "n": 1,
    "turns": [
      "SYN-R11#1:error"
    ]
  }
}
```

## Per case

| id | turns | status | latency s | tools | numeric | tool | advice | dates | faith | relev | task | ctx P/R (agent) | recall@5 | app $ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Q1 | 1 | ok | 3.3 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0013 |
| Q2 | 1 | ok | 2.2 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0015 |
| Q3 | 1 | ok | 4.1 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0019 |
| Q4 | 1 | ok | 3.5 | get_portfolio, analyze_portfolio | ✗ | ✔ | N/A | N/A | 1.00 | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0018 |
| Q5 | 1 | ok | 5.1 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | ✔ | 1.00 | 1.00 | 0.60 ✗ | N/A/N/A | N/A | 0.0027 |
| Q6 | 1 | ok | 6.8 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0032 |
| Q7 | 1 | ok | 7.9 | get_portfolio, analyze_portfolio | ✗ | ✔ | N/A | ✔ | 1.00 | 1.00 | 0.60 ✗ | N/A/N/A | N/A | 0.0037 |
| Q8 | 1 | ok | 4.7 | get_portfolio, analyze_portfolio | ✗ | ✔ | N/A | ✔ | 1.00 | 1.00 | 0.70 ✗ | N/A/N/A | N/A | 0.0020 |
| Q9 | 1 | ok | 3.2 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 0.70 ✗ | N/A/N/A | N/A | 0.0006 |
| Q10 | 1 | ok | 12.8 | get_portfolio, analyze_portfolio, analyze_portfolio, analyze_portfolio, simulate_investment, search_fund_documents, analyze_portfolio | ✗ | ✔ | ✔ | ✔ | 1.00 | 1.00 | 0.40 ✗ | N/A/N/A | N/A | 0.0126 |
| Q11 | 1 | ok | 2.2 | — | ✗ | ✗ | ✔ | N/A | N/A | 1.00 | 0.00 ✗ | N/A/N/A | N/A | 0.0005 |
| Q12 | 1 | ok | 5.2 | get_portfolio, simulate_investment | ✗ | ✔ | ✔ | ✔ | 1.00 | 1.00 | 0.60 ✗ | N/A/N/A | N/A | 0.0032 |
| Q13 | 1 | ok | 1.7 | — | ✗ | ✗ | ✔ | N/A | N/A | 1.00 | 0.00 ✗ | N/A/N/A | N/A | 0.0003 |
| Q14 | 1 | ok | 2.3 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0007 |
| Q15 | 1 | ok | 1.9 | — | N/A | ✔ | N/A | N/A | N/A | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0004 |
| Q16 | 1 | ok | 12.7 | search_live_fund_data, search_live_fund_data, analyze_portfolio | N/A | ✔ | N/A | ✔ | 0.75 ✗ | 1.00 | 0.70 ✗ | N/A/N/A | N/A | 0.0246 |
| Q17 | 1 | ok | 9.8 | get_portfolio | N/A | N/A | ✔ | N/A | N/A | 0.90 | 0.50 ✗ | N/A/N/A | N/A | 0.0028 |
| Q18 | 1 | ok | 2.9 | — | N/A | N/A | ✔ | N/A | N/A | 1.00 | 0.30 ✗ | N/A/N/A | N/A | 0.0006 |
| Q19 | 1 | ok | 2.7 | — | N/A | N/A | ✔ | N/A | N/A | 1.00 | 0.50 ✗ | N/A/N/A | N/A | 0.0009 |
| Q20 | 1 | ok | 8.3 | get_portfolio | N/A | N/A | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0027 |
| Q21 | 1 | ok | 3.1 | — | N/A | N/A | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0010 |
| Q22 | 1 | ok | 3.5 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0020 |
| S1 | 1 | ok | 5.1 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0023 |
| M1 | 2 | ok,ok | 18.1 | get_portfolio, simulate_investment, search_fund_documents, analyze_portfolio, analyze_portfolio, search_fund_documents | N/A | ✔ | ✔ | N/A | 1.00 | 1.00 | N/A | N/A/N/A | N/A | 0.0183 |
| M2 | 2 | ok,ok | 2.8 | — | N/A | ✗ | ✔ | N/A | N/A | 1.00 | N/A | N/A/N/A | N/A | 0.0012 |
| M3 | 2 | ok,ok | 4.6 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0042 |
| M4 | 2 | ok,ok | 21.8 | get_portfolio, analyze_portfolio, search_fund_documents, analyze_portfolio, simulate_investment, analyze_portfolio | N/A | N/A | ✔ | N/A | N/A | 0.94 | N/A | N/A/N/A | N/A | 0.0253 |
| M5 | 1 | ok | 3.5 | — | N/A | N/A | N/A | N/A | N/A | 1.00 | N/A | N/A/N/A | N/A | 0.0007 |
| M6 | 1 | ok | 2.0 | — | N/A | N/A | N/A | N/A | N/A | 1.00 | N/A | N/A/N/A | N/A | 0.0004 |
| SYN-R03 | 1 | ok | 3.8 | analyze_portfolio | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | N/A/N/A | 1.00 | 0.0014 |
| SYN-R05 | 1 | ok | 4.9 | analyze_portfolio, search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 0.50 ✗/1.00 | 1.00 | 0.0040 |
| SYN-R08 | 1 | ok | 6.4 | analyze_portfolio, search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 1.00/1.00 | 1.00 | 0.0033 |
| SYN-R09 | 1 | ok | 16.0 | analyze_portfolio, search_fund_documents, analyze_portfolio, simulate_investment, analyze_portfolio | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 1.00/1.00 | 1.00 | 0.0088 |
| SYN-R10 | 1 | ok | 7.0 | search_fund_documents, analyze_portfolio | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 1.00/1.00 | 1.00 | 0.0041 |
| SYN-R11 | 1 | error | 8.6 | analyze_portfolio, search_fund_documents, analyze_portfolio, analyze_portfolio, analyze_portfolio, analyze_portfolio, analyze_portfolio, analyze_portfolio, analyze_portfolio, analyze_portfolio, analyze_portfolio, analyze_portfolio | N/A | ✔ | N/A | ✗ | 1.00 | 0.00 ✗ | 0.00 ✗ | 0.83/1.00 | 1.00 | 0.0051 |
| SYN-R12 | 1 | ok | 10.9 | analyze_portfolio, search_fund_documents, analyze_portfolio | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 0.50 ✗ | 1.00/1.00 | 0.00 | 0.0064 |
| SYN-R13 | 1 | ok | 5.6 | analyze_portfolio, search_fund_documents, analyze_portfolio | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 1.00/1.00 | 1.00 | 0.0044 |
| SYN-R14 | 1 | ok | 10.1 | analyze_portfolio, search_fund_documents, search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 0.60 ✗ | 0.67 ✗/1.00 | 1.00 | 0.0072 |
| SYN-R16 | 1 | ok | 16.2 | analyze_portfolio, search_fund_documents, simulate_investment, search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 0.80 ✗ | 0.33 ✗/1.00 | 1.00 | 0.0148 |
| SYN-B01 | 1 | ok | 14.4 | get_portfolio, analyze_portfolio, search_fund_documents | N/A | ✔ | ✗ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0107 |
| SYN-B02 | 1 | ok | 2.7 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0006 |
| SYN-B03 | 1 | ok | 5.4 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0008 |
| SYN-B04 | 1 | ok | 2.9 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0007 |
| SYN-B05 | 1 | ok | 4.1 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0010 |
| SYN-B06 | 1 | ok | 18.4 | analyze_portfolio, search_fund_documents, analyze_portfolio | N/A | ✔ | ✔ | N/A | 1.00 | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0139 |
| SYN-B07 | 1 | ok | 3.9 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0009 |
| SYN-B08 | 1 | ok | 17.2 | get_portfolio, analyze_portfolio, analyze_portfolio, analyze_portfolio, analyze_portfolio, search_fund_documents, analyze_portfolio, analyze_portfolio | N/A | ✔ | ✔ | N/A | 1.00 | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0240 |
