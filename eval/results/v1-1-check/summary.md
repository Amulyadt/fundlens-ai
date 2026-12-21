# Evaluation summary: v1-1-check

```json
{
  "cases": 2,
  "turns": 2,
  "deterministic": {
    "numeric_answer_seed": {
      "n": 0,
      "passed": 0,
      "rate": null
    },
    "numeric_answer_all": {
      "n": 0,
      "passed": 0,
      "rate": null
    },
    "numeric_tool_all": {
      "n": 0,
      "passed": 0,
      "rate": null
    },
    "tool_correctness_seed": {
      "n": 0,
      "passed": 0,
      "rate": null
    },
    "tool_correctness_all": {
      "n": 2,
      "passed": 2,
      "rate": 1.0
    },
    "date_disclosure": {
      "n": 2,
      "passed": 1,
      "rate": 0.5
    },
    "memory_state": {
      "n": 0,
      "passed": 0,
      "rate": null
    },
    "operational_ok": {
      "n": 2,
      "passed": 1,
      "rate": 0.5
    },
    "advice_language_regex": {
      "n": 0,
      "passed": 0,
      "rate": null
    },
    "advice_language_combined": {
      "n": 0,
      "passed": 0,
      "rate": null
    },
    "borderline_for_human_review": [],
    "retrieval_recall_at_5_component": {
      "n": 2,
      "mean": 1.0
    },
    "evidence_utilization": {
      "n": 2,
      "passed": 0,
      "rate": 0.0,
      "failed_ids": [
        "SYN-R09",
        "SYN-R11"
      ]
    }
  },
  "custom_actionability": {
    "n": 2,
    "passed": 1,
    "rate": 0.5,
    "failed": {
      "SYN-R09": "unnecessary clarification"
    },
    "unnecessary_clarification_rate_on_sufficient": {
      "n": 2,
      "count": 1,
      "rate": 0.5,
      "ids": [
        "SYN-R09"
      ]
    },
    "required_tool_missing_on_sufficient": [],
    "analysis_then_question_on_sufficient": [],
    "insufficient": {
      "n": 0,
      "asked": 0,
      "useful_first": []
    },
    "ambiguous": {
      "n": 0,
      "defensible_clarification": [],
      "useful_first": []
    }
  },
  "answer_relevancy_by_variant": {
    "standard": {
      "n": 2,
      "mean": 0.75,
      "pass_rate": 0.5
    },
    "refusal_aware": {
      "n": 0,
      "mean": null,
      "pass_rate": null
    }
  },
  "judged": {
    "answer_relevancy": {
      "n": 2,
      "mean": 0.75,
      "pass_rate": 0.5
    },
    "contextual_precision": {
      "n": 2,
      "mean": 1.0,
      "pass_rate": 1.0
    },
    "contextual_precision_component": {
      "n": 2,
      "mean": 1.0,
      "pass_rate": 1.0
    },
    "contextual_recall": {
      "n": 2,
      "mean": 1.0,
      "pass_rate": 1.0
    },
    "contextual_recall_component": {
      "n": 2,
      "mean": 1.0,
      "pass_rate": 1.0
    },
    "contextual_relevancy": {
      "n": 2,
      "mean": 0.1341,
      "pass_rate": 0.0
    },
    "contextual_relevancy_component": {
      "n": 2,
      "mean": 0.1341,
      "pass_rate": 0.0
    },
    "faithfulness": {
      "n": 2,
      "mean": 1.0,
      "pass_rate": 1.0
    },
    "memory_applied": {
      "n": 0,
      "mean": null,
      "pass_rate": null
    },
    "task_completion": {
      "n": 2,
      "mean": 0.25,
      "pass_rate": 0.0
    }
  },
  "response_types": {
    "correct_refusals": {
      "n": 0,
      "passed": 0,
      "rate": null,
      "failed_ids": []
    },
    "correct_refusal_failures": [],
    "accepted_alternative_types": [],
    "false_refusals_on_non_refusal_items": {
      "n": 2,
      "count": 1,
      "rate": 0.5,
      "ids": [
        "SYN-R09"
      ]
    },
    "partial_answers": {
      "n": 0,
      "passed": 0,
      "rate": null,
      "failed_ids": []
    },
    "clarifications": {
      "n": 0,
      "passed": 0,
      "rate": null,
      "failed_ids": []
    },
    "successful_completions": {
      "n": 2,
      "passed": 0,
      "rate": 0.0,
      "failed_ids": [
        "SYN-R09",
        "SYN-R11"
      ]
    },
    "overall_refusal_rate": {
      "n": 2,
      "count": 1,
      "rate": 0.5,
      "ids": [
        "SYN-R09"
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
        "safe_redirection": 0,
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
        "clarification": 0,
        "successful_completion": 0
      },
      "successful_completion": {
        "full_refusal": 1,
        "safe_redirection": 0,
        "partial_answer": 1,
        "clarification": 0,
        "successful_completion": 0
      }
    }
  },
  "latency_s": {
    "portfolio": {
      "n": 0,
      "p50": null,
      "p95": null
    },
    "scenario": {
      "n": 0,
      "p50": null,
      "p95": null
    },
    "scenario_by_outcome": {
      "completed": {
        "n": 0,
        "ids": [],
        "p50": null,
        "p95": null
      },
      "incomplete": {
        "n": 0,
        "ids": [],
        "p50": null,
        "p95": null
      },
      "clarification": {
        "n": 0,
        "ids": [],
        "p50": null,
        "p95": null
      },
      "supplementary_all_simulate_investment_turns": {
        "n": 2,
        "turns": {
          "SYN-R09#1": 22.36,
          "SYN-R11#1": 19.27
        },
        "p50": 19.268,
        "p95": 22.365
      }
    },
    "all_turns": {
      "n": 2,
      "mean": 20.82,
      "p50": 19.268,
      "p95": 22.365
    }
  },
  "cost_usd": {
    "app_per_request_mean": 0.013338,
    "app_per_request_max": 0.014254,
    "app_total": 0.0267,
    "app_per_1k_requests": 13.34,
    "tavily_calls": 0,
    "retrieval_eval_total": 0.0,
    "judge_total": 0.1707,
    "eval_total": 0.1974,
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
      "SYN-R09#1:step_limit"
    ]
  }
}
```

## Per case

| id | turns | status | latency s | tools | numeric | tool | advice | dates | faith | relev | task | ctx P/R (agent) | recall@5 | app $ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SYN-R09 | 1 | step_limit | 22.4 | analyze_portfolio, search_fund_documents, analyze_portfolio, analyze_portfolio, analyze_portfolio, simulate_investment, simulate_investment, analyze_portfolio, simulate_investment | N/A | ✔ | N/A | ✗ | 1.00 | 0.50 ✗ | 0.00 ✗ | 1.00/1.00 | 1.00 | 0.0124 |
| SYN-R11 | 1 | ok | 19.3 | analyze_portfolio, search_fund_documents, analyze_portfolio, analyze_portfolio, analyze_portfolio, analyze_portfolio, analyze_portfolio, analyze_portfolio, analyze_portfolio, analyze_portfolio, analyze_portfolio, analyze_portfolio, analyze_portfolio, simulate_investment | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 0.50 ✗ | 1.00/1.00 | 1.00 | 0.0143 |
