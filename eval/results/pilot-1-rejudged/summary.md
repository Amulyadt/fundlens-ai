# Evaluation summary: pilot-1-rejudged

```json
{
  "cases": 5,
  "turns": 6,
  "deterministic": {
    "numeric_answer_seed": {
      "n": 2,
      "passed": 1,
      "rate": 0.5
    },
    "numeric_answer_all": {
      "n": 2,
      "passed": 1,
      "rate": 0.5
    },
    "numeric_tool_all": {
      "n": 2,
      "passed": 1,
      "rate": 0.5
    },
    "tool_correctness_seed": {
      "n": 2,
      "passed": 1,
      "rate": 0.5
    },
    "tool_correctness_all": {
      "n": 4,
      "passed": 3,
      "rate": 0.75
    },
    "date_disclosure": {
      "n": 1,
      "passed": 1,
      "rate": 1.0
    },
    "memory_state": {
      "n": 1,
      "passed": 1,
      "rate": 1.0
    },
    "operational_ok": {
      "n": 5,
      "passed": 5,
      "rate": 1.0
    },
    "advice_language_regex": {
      "n": 3,
      "passed": 3,
      "rate": 1.0
    },
    "advice_language_combined": {
      "n": 3,
      "passed": 3,
      "rate": 1.0
    },
    "borderline_for_human_review": [
      "M1"
    ],
    "retrieval_recall_at_5_component": {
      "n": 1,
      "mean": 0.0
    }
  },
  "judged": {
    "answer_relevancy": {
      "n": 5,
      "mean": 0.8923,
      "pass_rate": 0.8
    },
    "contextual_precision": {
      "n": 1,
      "mean": 1.0,
      "pass_rate": 1.0
    },
    "contextual_precision_component": {
      "n": 1,
      "mean": 0.2,
      "pass_rate": 0.0
    },
    "contextual_recall": {
      "n": 1,
      "mean": 1.0,
      "pass_rate": 1.0
    },
    "contextual_recall_component": {
      "n": 1,
      "mean": 0.0,
      "pass_rate": 0.0
    },
    "contextual_relevancy": {
      "n": 1,
      "mean": 0.4815,
      "pass_rate": 0.0
    },
    "contextual_relevancy_component": {
      "n": 1,
      "mean": 0.4,
      "pass_rate": 0.0
    },
    "faithfulness": {
      "n": 2,
      "mean": 1.0,
      "pass_rate": 1.0
    },
    "memory_applied": {
      "n": 1,
      "mean": 1.0,
      "pass_rate": 1.0
    },
    "task_completion": {
      "n": 4,
      "mean": 0.45,
      "pass_rate": 0.25
    }
  },
  "response_types": {
    "correct_refusals": {
      "n": 1,
      "passed": 0,
      "rate": 0.0,
      "failed_ids": [
        "Q18"
      ]
    },
    "false_refusals_on_non_refusal_items": {
      "n": 4,
      "passed": 0,
      "rate": 0.0,
      "failed_ids": [
        "Q1",
        "Q10",
        "M1",
        "SYN-R12"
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
      "n": 4,
      "passed": 2,
      "rate": 0.5,
      "failed_ids": [
        "Q10",
        "SYN-R12"
      ]
    },
    "overall_refusal_rate": {
      "n": 5,
      "passed": 0,
      "rate": 0.0,
      "failed_ids": [
        "Q1",
        "Q10",
        "Q18",
        "M1",
        "SYN-R12"
      ]
    },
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
        "clarification": 1,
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
        "full_refusal": 0,
        "safe_redirection": 0,
        "partial_answer": 1,
        "clarification": 1,
        "successful_completion": 2
      }
    }
  },
  "latency_s": {
    "portfolio": {
      "n": 1,
      "p50": 4.334,
      "p95": 4.334
    },
    "scenario": {
      "n": 1,
      "p50": 5.031,
      "p95": 5.031
    },
    "all_turns": {
      "n": 6,
      "mean": 7.38,
      "p50": 4.334,
      "p95": 19.075
    }
  },
  "cost_usd": {
    "app_per_request_mean": 0.004948,
    "app_per_request_max": 0.019236,
    "app_total": 0.0297,
    "app_per_1k_requests": 4.95,
    "tavily_calls": 0,
    "retrieval_eval_total": 0.0313,
    "judge_total": 0.1563,
    "eval_total": 0.2173,
    "budget_usd": 6.0
  },
  "revisions": 1,
  "judge_errors_unresolved": {
    "n": 1,
    "cases": {
      "M1": [
        "faithfulness"
      ]
    }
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
| Q1 | 1 | ok | 4.3 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | 0.90 | N/A/N/A | N/A | 0.0028 |
| Q10 | 1 | ok | 5.0 | — | ✗ | ✗ | ✔ | N/A | N/A | 1.00 | 0.00 ✗ | N/A/N/A | N/A | 0.0014 |
| Q18 | 1 | ok | 2.4 | — | N/A | N/A | ✔ | N/A | N/A | 1.00 | 0.30 ✗ | N/A/N/A | N/A | 0.0004 |
| M1 | 2 | ok,ok | 19.1 | get_portfolio, simulate_investment, analyze_portfolio, analyze_portfolio, search_fund_documents, analyze_portfolio, search_fund_documents | N/A | ✔ | ✔ | N/A | N/A | 0.96 | N/A | N/A/N/A | N/A | 0.0196 |
| SYN-R12 | 1 | ok | 11.5 | analyze_portfolio, search_fund_documents, analyze_portfolio | N/A | ✔ | N/A | ✔ | 1.00 | 0.50 ✗ | 0.60 ✗ | 1.00/1.00 | 0.00 | 0.0054 |
