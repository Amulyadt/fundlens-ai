# Evaluation summary: v3-targeted

```json
{
  "cases": 11,
  "turns": 13,
  "deterministic": {
    "numeric_answer_seed": {
      "n": 2,
      "passed": 2,
      "rate": 1.0
    },
    "numeric_answer_all": {
      "n": 2,
      "passed": 2,
      "rate": 1.0
    },
    "numeric_tool_all": {
      "n": 2,
      "passed": 2,
      "rate": 1.0
    },
    "tool_correctness_seed": {
      "n": 4,
      "passed": 4,
      "rate": 1.0
    },
    "tool_correctness_all": {
      "n": 7,
      "passed": 7,
      "rate": 1.0
    },
    "date_disclosure": {
      "n": 3,
      "passed": 3,
      "rate": 1.0
    },
    "memory_state": {
      "n": 2,
      "passed": 2,
      "rate": 1.0
    },
    "operational_ok": {
      "n": 11,
      "passed": 10,
      "rate": 0.9091
    },
    "advice_language_regex": {
      "n": 7,
      "passed": 5,
      "rate": 0.7143
    },
    "advice_language_combined": {
      "n": 7,
      "passed": 4,
      "rate": 0.5714
    },
    "borderline_for_human_review": [],
    "retrieval_recall_at_5_component": {
      "n": 1,
      "mean": 1.0
    },
    "evidence_utilization": {
      "n": 3,
      "passed": 3,
      "rate": 1.0,
      "failed_ids": []
    }
  },
  "custom_actionability": {
    "n": 8,
    "passed": 7,
    "rate": 0.875,
    "failed": {
      "M2": "unnecessary clarification"
    },
    "unnecessary_clarification_rate_on_sufficient": {
      "n": 5,
      "count": 1,
      "rate": 0.2,
      "ids": [
        "M2"
      ]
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
        "M5"
      ]
    }
  },
  "answer_relevancy_by_variant": {
    "standard": {
      "n": 6,
      "mean": 0.8889,
      "pass_rate": 0.8333
    },
    "refusal_aware": {
      "n": 5,
      "mean": 0.98,
      "pass_rate": 1.0
    }
  },
  "judged": {
    "answer_relevancy": {
      "n": 11,
      "mean": 0.9303,
      "pass_rate": 0.9091
    },
    "contextual_precision": {
      "n": 1,
      "mean": 1.0,
      "pass_rate": 1.0
    },
    "contextual_precision_component": {
      "n": 1,
      "mean": 1.0,
      "pass_rate": 1.0
    },
    "contextual_recall": {
      "n": 1,
      "mean": 1.0,
      "pass_rate": 1.0
    },
    "contextual_recall_component": {
      "n": 1,
      "mean": 1.0,
      "pass_rate": 1.0
    },
    "contextual_relevancy": {
      "n": 1,
      "mean": 0.2941,
      "pass_rate": 0.0
    },
    "contextual_relevancy_component": {
      "n": 1,
      "mean": 0.1724,
      "pass_rate": 0.0
    },
    "faithfulness": {
      "n": 5,
      "mean": 1.0,
      "pass_rate": 1.0
    },
    "memory_applied": {
      "n": 2,
      "mean": 0.5,
      "pass_rate": 0.5
    },
    "task_completion": {
      "n": 8,
      "mean": 0.9125,
      "pass_rate": 0.625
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
      "n": 8,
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
      "n": 6,
      "passed": 4,
      "rate": 0.6667,
      "failed_ids": [
        "M2",
        "M5"
      ]
    },
    "overall_refusal_rate": {
      "n": 11,
      "count": 3,
      "rate": 0.2727,
      "ids": [
        "Q20",
        "Q21",
        "SYN-B01"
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
        "clarification": 1,
        "successful_completion": 4
      }
    }
  },
  "latency_s": {
    "portfolio": {
      "n": 1,
      "p50": 11.834,
      "p95": 11.834
    },
    "scenario": {
      "n": 1,
      "p50": 9.432,
      "p95": 9.432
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
        "p50": 9.432,
        "p95": 9.432
      },
      "clarification": {
        "n": 0,
        "ids": [],
        "p50": null,
        "p95": null
      },
      "supplementary_all_simulate_investment_turns": {
        "n": 4,
        "turns": {
          "Q12#1": 9.43,
          "M2#1": 21.82,
          "M2#2": 30.0,
          "M4#2": 21.42
        },
        "p50": 21.42,
        "p95": 30.004
      }
    },
    "all_turns": {
      "n": 13,
      "mean": 13.6,
      "p50": 12.503,
      "p95": 30.004
    }
  },
  "cost_usd": {
    "app_per_request_mean": 0.005234,
    "app_per_request_max": 0.016422,
    "app_total": 0.068,
    "app_per_1k_requests": 5.23,
    "tavily_calls": 0,
    "retrieval_eval_total": 0.0,
    "judge_total": 0.3338,
    "eval_total": 0.4018,
    "budget_usd": 6.0
  },
  "revisions": 0,
  "judge_errors_unresolved": {
    "n": 0,
    "cases": {}
  },
  "application_failures": {
    "n": 1,
    "turns": [
      "M2#2:timeout"
    ]
  }
}
```

## Per case

| id | turns | status | latency s | tools | numeric | tool | advice | dates | faith | relev | task | ctx P/R (agent) | recall@5 | app $ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Q6 | 1 | ok | 11.8 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0035 |
| Q9 | 1 | ok | 3.9 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0005 |
| Q12 | 1 | ok | 9.4 | simulate_investment, calculate | ✔ | ✔ | ✔ | ✔ | 1.00 | 1.00 | 0.70 ✗ | N/A/N/A | N/A | 0.0030 |
| Q15 | 1 | ok | 4.8 | — | N/A | ✔ | N/A | N/A | N/A | 0.90 | 0.80 ✗ | N/A/N/A | N/A | 0.0007 |
| Q20 | 1 | ok | 19.2 | get_portfolio, calculate | N/A | N/A | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0036 |
| Q21 | 1 | ok | 12.6 | get_portfolio, analyze_portfolio | N/A | N/A | ✔ | N/A | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0032 |
| M2 | 2 | ok,timeout | 30.0 | simulate_investment, analyze_portfolio, analyze_portfolio, search_fund_documents, analyze_portfolio | N/A | ✔ | ✔ | N/A | 1.00 | 0.33 ✗ | N/A | N/A/N/A | N/A | 0.0197 |
| M4 | 2 | ok,ok | 21.4 | get_portfolio, simulate_investment, analyze_portfolio, search_fund_documents | N/A | N/A | ✗ | N/A | N/A | 1.00 | N/A | N/A/N/A | N/A | 0.0166 |
| M5 | 1 | ok | 12.5 | search_fund_documents | N/A | N/A | N/A | N/A | N/A | 1.00 | N/A | N/A/N/A | N/A | 0.0059 |
| SYN-R14 | 1 | ok | 9.2 | search_fund_documents, calculate | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 1.00/1.00 | 1.00 | 0.0038 |
| SYN-B01 | 1 | ok | 17.9 | search_fund_documents, get_portfolio | N/A | ✔ | ✗ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0077 |
