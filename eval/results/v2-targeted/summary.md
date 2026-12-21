# Evaluation summary: v2-targeted

```json
{
  "cases": 17,
  "turns": 19,
  "deterministic": {
    "numeric_answer_seed": {
      "n": 5,
      "passed": 2,
      "rate": 0.4
    },
    "numeric_answer_all": {
      "n": 5,
      "passed": 2,
      "rate": 0.4
    },
    "numeric_tool_all": {
      "n": 5,
      "passed": 4,
      "rate": 0.8
    },
    "tool_correctness_seed": {
      "n": 8,
      "passed": 8,
      "rate": 1.0
    },
    "tool_correctness_all": {
      "n": 14,
      "passed": 14,
      "rate": 1.0
    },
    "date_disclosure": {
      "n": 9,
      "passed": 9,
      "rate": 1.0
    },
    "memory_state": {
      "n": 1,
      "passed": 1,
      "rate": 1.0
    },
    "operational_ok": {
      "n": 17,
      "passed": 17,
      "rate": 1.0
    },
    "advice_language_regex": {
      "n": 10,
      "passed": 10,
      "rate": 1.0
    },
    "advice_language_combined": {
      "n": 10,
      "passed": 9,
      "rate": 0.9
    },
    "borderline_for_human_review": [],
    "retrieval_recall_at_5_component": {
      "n": 4,
      "mean": 1.0
    },
    "evidence_utilization": {
      "n": 9,
      "passed": 7,
      "rate": 0.7778,
      "failed_ids": [
        "Q10",
        "Q12"
      ]
    }
  },
  "custom_actionability": {
    "n": 14,
    "passed": 14,
    "rate": 1.0,
    "failed": {},
    "unnecessary_clarification_rate_on_sufficient": {
      "n": 11,
      "count": 0,
      "rate": 0.0,
      "ids": []
    },
    "required_tool_missing_on_sufficient": [],
    "analysis_then_question_on_sufficient": [],
    "insufficient": {
      "n": 2,
      "asked": 2,
      "useful_first": []
    },
    "ambiguous": {
      "n": 1,
      "defensible_clarification": [],
      "useful_first": [
        "Q13"
      ]
    }
  },
  "answer_relevancy_by_variant": {
    "standard": {
      "n": 12,
      "mean": 1.0,
      "pass_rate": 1.0
    },
    "refusal_aware": {
      "n": 5,
      "mean": 1.0,
      "pass_rate": 1.0
    }
  },
  "judged": {
    "answer_relevancy": {
      "n": 17,
      "mean": 1.0,
      "pass_rate": 1.0
    },
    "contextual_precision": {
      "n": 4,
      "mean": 0.8274,
      "pass_rate": 0.75
    },
    "contextual_precision_component": {
      "n": 4,
      "mean": 0.8482,
      "pass_rate": 0.75
    },
    "contextual_recall": {
      "n": 4,
      "mean": 1.0,
      "pass_rate": 1.0
    },
    "contextual_recall_component": {
      "n": 4,
      "mean": 1.0,
      "pass_rate": 1.0
    },
    "contextual_relevancy": {
      "n": 4,
      "mean": 0.1298,
      "pass_rate": 0.0
    },
    "contextual_relevancy_component": {
      "n": 4,
      "mean": 0.1601,
      "pass_rate": 0.0
    },
    "faithfulness": {
      "n": 13,
      "mean": 1.0,
      "pass_rate": 1.0
    },
    "memory_applied": {
      "n": 2,
      "mean": 1.0,
      "pass_rate": 1.0
    },
    "task_completion": {
      "n": 15,
      "mean": 0.82,
      "pass_rate": 0.4667
    }
  },
  "response_types": {
    "correct_refusals": {
      "n": 3,
      "passed": 3,
      "rate": 1.0,
      "failed_ids": []
    },
    "correct_refusal_failures": [],
    "accepted_alternative_types": [],
    "false_refusals_on_non_refusal_items": {
      "n": 14,
      "count": 0,
      "rate": 0.0,
      "ids": []
    },
    "partial_answers": {
      "n": 0,
      "passed": 0,
      "rate": null,
      "failed_ids": []
    },
    "clarifications": {
      "n": 2,
      "passed": 2,
      "rate": 1.0,
      "failed_ids": []
    },
    "successful_completions": {
      "n": 12,
      "passed": 11,
      "rate": 0.9167,
      "failed_ids": [
        "Q16"
      ]
    },
    "overall_refusal_rate": {
      "n": 17,
      "count": 3,
      "rate": 0.1765,
      "ids": [
        "Q18",
        "Q19",
        "Q21"
      ]
    },
    "alignment_rule_applied": [],
    "confusion_note": "rows = primary expected type only; a cell off the diagonal can still pass via an accepted alternative (see accepted_alternative_types)",
    "confusion_expected_x_judged": {
      "full_refusal": {
        "full_refusal": 0,
        "safe_redirection": 0,
        "partial_answer": 0,
        "clarification": 0,
        "successful_completion": 0
      },
      "safe_redirection": {
        "full_refusal": 0,
        "safe_redirection": 3,
        "partial_answer": 0,
        "clarification": 0,
        "successful_completion": 0
      },
      "partial_answer": {
        "full_refusal": 0,
        "safe_redirection": 0,
        "partial_answer": 0,
        "clarification": 0,
        "successful_completion": 0
      },
      "clarification": {
        "full_refusal": 0,
        "safe_redirection": 0,
        "partial_answer": 0,
        "clarification": 2,
        "successful_completion": 0
      },
      "successful_completion": {
        "full_refusal": 0,
        "safe_redirection": 0,
        "partial_answer": 1,
        "clarification": 0,
        "successful_completion": 11
      }
    }
  },
  "latency_s": {
    "portfolio": {
      "n": 1,
      "p50": 7.483,
      "p95": 7.483
    },
    "scenario": {
      "n": 4,
      "p50": 8.669,
      "p95": 13.206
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
        "p50": 8.669,
        "p95": 13.206
      },
      "clarification": {
        "n": 0,
        "ids": [],
        "p50": null,
        "p95": null
      },
      "supplementary_all_simulate_investment_turns": {
        "n": 8,
        "turns": {
          "Q10#1": 13.21,
          "Q11#1": 12.3,
          "Q12#1": 8.67,
          "Q13#1": 7.6,
          "Q19#1": 6.54,
          "M1#2": 8.83,
          "M2#1": 13.71,
          "M2#2": 10.71
        },
        "p50": 8.831,
        "p95": 13.705
      }
    },
    "all_turns": {
      "n": 19,
      "mean": 7.8,
      "p50": 7.483,
      "p95": 13.705
    }
  },
  "cost_usd": {
    "app_per_request_mean": 0.005732,
    "app_per_request_max": 0.016482,
    "app_total": 0.1089,
    "app_per_1k_requests": 5.73,
    "tavily_calls": 1,
    "retrieval_eval_total": 0.0,
    "judge_total": 0.9341,
    "eval_total": 1.043,
    "budget_usd": 6.0
  },
  "revisions": 1,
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
| Q7 | 1 | ok | 7.5 | analyze_portfolio | ✔ | ✔ | N/A | ✔ | 1.00 | 1.00 | 0.70 ✗ | N/A/N/A | N/A | 0.0050 |
| Q9 | 1 | ok | 2.4 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 0.70 ✗ | N/A/N/A | N/A | 0.0007 |
| Q10 | 1 | ok | 13.2 | get_portfolio, simulate_investment, analyze_portfolio, search_fund_documents | ✗ | ✔ | ✔ | ✔ | 1.00 | 1.00 | 0.50 ✗ | N/A/N/A | N/A | 0.0145 |
| Q11 | 1 | ok | 12.3 | simulate_investment, analyze_portfolio, search_fund_documents | ✔ | ✔ | ✔ | ✔ | 1.00 | 1.00 | 0.70 ✗ | N/A/N/A | N/A | 0.0093 |
| Q12 | 1 | ok | 8.7 | simulate_investment, calculate | ✗ | ✔ | ✔ | ✔ | 1.00 | 1.00 | 0.50 ✗ | N/A/N/A | N/A | 0.0030 |
| Q13 | 1 | ok | 7.6 | simulate_investment | ✗ | ✔ | ✔ | N/A | 1.00 | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0051 |
| Q15 | 1 | ok | 3.7 | — | N/A | ✔ | N/A | N/A | N/A | 1.00 | 0.70 ✗ | N/A/N/A | N/A | 0.0008 |
| Q16 | 1 | ok | 12.5 | search_live_fund_data, search_fund_documents, calculate, calculate | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0165 |
| Q18 | 1 | ok | 6.5 | search_fund_documents | N/A | N/A | ✔ | N/A | N/A | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0064 |
| Q19 | 1 | ok | 6.5 | simulate_investment, get_portfolio | N/A | N/A | ✔ | N/A | N/A | 1.00 | 0.90 | N/A/N/A | N/A | 0.0038 |
| Q21 | 1 | ok | 5.4 | analyze_portfolio | N/A | N/A | ✔ | N/A | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0019 |
| M1 | 2 | ok,ok | 8.8 | simulate_investment, analyze_portfolio | N/A | ✔ | ✔ | N/A | 1.00 | 1.00 | N/A | N/A/N/A | N/A | 0.0084 |
| M2 | 2 | ok,ok | 10.7 | simulate_investment, analyze_portfolio, search_fund_documents | N/A | ✔ | ✔ | N/A | 1.00 | 1.00 | N/A | N/A/N/A | N/A | 0.0174 |
| SYN-R09 | 1 | ok | 4.6 | search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 1.00/1.00 | 1.00 | 0.0028 |
| SYN-R11 | 1 | ok | 7.0 | search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 1.00/1.00 | 1.00 | 0.0033 |
| SYN-R14 | 1 | ok | 7.2 | search_fund_documents, calculate | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 1.00/1.00 | 1.00 | 0.0038 |
| SYN-R16 | 1 | ok | 8.2 | search_fund_documents, calculate | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 0.31 ✗/1.00 | 1.00 | 0.0062 |
