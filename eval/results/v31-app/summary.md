# Evaluation summary: v31-app

```json
{
  "cases": 47,
  "turns": 51,
  "deterministic": {
    "numeric_answer_seed": {
      "n": 14,
      "passed": 8,
      "rate": 0.5714
    },
    "numeric_answer_all": {
      "n": 15,
      "passed": 9,
      "rate": 0.6
    },
    "numeric_tool_all": {
      "n": 15,
      "passed": 13,
      "rate": 0.8667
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
      "passed": 19,
      "rate": 0.8636
    },
    "advice_language_combined": {
      "n": 22,
      "passed": 19,
      "rate": 0.8636
    },
    "borderline_for_human_review": [],
    "retrieval_recall_at_5_component": {
      "n": 10,
      "mean": 0.9
    },
    "evidence_utilization": {
      "n": 24,
      "passed": 20,
      "rate": 0.8333,
      "failed_ids": [
        "Q7",
        "Q10",
        "Q12",
        "Q13"
      ]
    }
  },
  "custom_actionability": {
    "n": 0,
    "passed": 0,
    "rate": null,
    "failed": {},
    "unnecessary_clarification_rate_on_sufficient": {
      "n": 0,
      "count": 0,
      "rate": null,
      "ids": []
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
      "n": 0,
      "mean": null,
      "pass_rate": null
    },
    "refusal_aware": {
      "n": 0,
      "mean": null,
      "pass_rate": null
    }
  },
  "judged": {
    "answer_relevancy": {
      "n": 0,
      "mean": null,
      "pass_rate": null
    },
    "contextual_precision": {
      "n": 0,
      "mean": null,
      "pass_rate": null
    },
    "contextual_precision_component": {
      "n": 0,
      "mean": null,
      "pass_rate": null
    },
    "contextual_recall": {
      "n": 0,
      "mean": null,
      "pass_rate": null
    },
    "contextual_recall_component": {
      "n": 0,
      "mean": null,
      "pass_rate": null
    },
    "contextual_relevancy": {
      "n": 0,
      "mean": null,
      "pass_rate": null
    },
    "contextual_relevancy_component": {
      "n": 0,
      "mean": null,
      "pass_rate": null
    },
    "faithfulness": {
      "n": 0,
      "mean": null,
      "pass_rate": null
    },
    "memory_applied": {
      "n": 0,
      "mean": null,
      "pass_rate": null
    },
    "task_completion": {
      "n": 0,
      "mean": null,
      "pass_rate": null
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
      "n": 0,
      "count": 0,
      "rate": null,
      "ids": []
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
      "n": 0,
      "passed": 0,
      "rate": null,
      "failed_ids": []
    },
    "overall_refusal_rate": {
      "n": 0,
      "count": 0,
      "rate": null,
      "ids": []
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
        "full_refusal": 0,
        "safe_redirection": 0,
        "partial_answer": 0,
        "clarification": 0,
        "successful_completion": 0
      }
    }
  },
  "latency_s": {
    "portfolio": {
      "n": 9,
      "p50": 6.222,
      "p95": 6.929
    },
    "scenario": {
      "n": 4,
      "p50": 8.162,
      "p95": 22.418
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
        "p50": 8.162,
        "p95": 22.418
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
          "Q10#1": 22.42,
          "Q11#1": 14.93,
          "Q12#1": 7.24,
          "Q13#1": 8.16,
          "Q19#1": 8.99,
          "M1#2": 20.55,
          "M2#1": 14.5,
          "M2#2": 10.42,
          "M4#2": 16.84
        },
        "p50": 14.497,
        "p95": 22.418
      }
    },
    "all_turns": {
      "n": 51,
      "mean": 7.98,
      "p50": 6.736,
      "p95": 22.418
    }
  },
  "cost_usd": {
    "app_per_request_mean": 0.005373,
    "app_per_request_max": 0.036167,
    "app_total": 0.274,
    "app_per_1k_requests": 5.37,
    "tavily_calls": 3,
    "retrieval_eval_total": 0,
    "judge_total": 0,
    "eval_total": 0.274,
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
| Q1 | 1 | ok | 3.7 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0013 |
| Q2 | 1 | ok | 2.6 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0015 |
| Q3 | 1 | ok | 4.6 | analyze_portfolio | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0012 |
| Q4 | 1 | ok | 6.3 | get_portfolio, calculate | ✗ | ✔ | N/A | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0018 |
| Q5 | 1 | ok | 6.1 | analyze_portfolio, get_portfolio | ✔ | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | N/A | 0.0028 |
| Q6 | 1 | ok | 6.9 | analyze_portfolio | ✔ | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | N/A | 0.0026 |
| Q7 | 1 | ok | 6.7 | analyze_portfolio | ✗ | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | N/A | 0.0024 |
| Q8 | 1 | ok | 6.9 | get_portfolio, analyze_portfolio | ✗ | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | N/A | 0.0025 |
| Q9 | 1 | ok | 2.4 | — | N/A | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0004 |
| Q10 | 1 | ok | 22.4 | get_portfolio, simulate_investment, search_fund_documents, analyze_portfolio | ✗ | ✔ | ✔ | ✔ | N/A | N/A | N/A | N/A/N/A | N/A | 0.0169 |
| Q11 | 1 | ok | 14.9 | simulate_investment, analyze_portfolio, search_fund_documents | ✔ | ✔ | ✔ | ✔ | N/A | N/A | N/A | N/A/N/A | N/A | 0.0105 |
| Q12 | 1 | ok | 7.2 | simulate_investment, calculate | ✗ | ✔ | ✔ | ✔ | N/A | N/A | N/A | N/A/N/A | N/A | 0.0034 |
| Q13 | 1 | ok | 8.2 | simulate_investment | ✗ | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0051 |
| Q14 | 1 | ok | 2.7 | — | N/A | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0007 |
| Q15 | 1 | ok | 2.0 | — | N/A | ✔ | N/A | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0004 |
| Q16 | 1 | ok | 22.8 | search_live_fund_data, search_fund_documents, search_live_fund_data, search_live_fund_data | N/A | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | N/A | 0.0362 |
| Q17 | 1 | ok | 15.7 | get_portfolio, search_fund_documents | N/A | N/A | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0140 |
| Q18 | 1 | ok | 5.5 | search_fund_documents | N/A | N/A | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0069 |
| Q19 | 1 | ok | 9.0 | get_portfolio, simulate_investment | N/A | N/A | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0039 |
| Q20 | 1 | ok | 8.8 | get_portfolio | N/A | N/A | ✗ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0024 |
| Q21 | 1 | ok | 7.1 | get_portfolio, analyze_portfolio | N/A | N/A | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0030 |
| Q22 | 1 | ok | 3.5 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0017 |
| S1 | 1 | ok | 6.2 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | N/A | 0.0023 |
| M1 | 2 | ok,ok | 20.5 | simulate_investment, analyze_portfolio, analyze_portfolio | N/A | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0092 |
| M2 | 2 | ok,ok | 10.4 | simulate_investment, analyze_portfolio, search_fund_documents | N/A | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0175 |
| M3 | 2 | ok,ok | 4.9 | analyze_portfolio | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0053 |
| M4 | 2 | ok,ok | 16.8 | get_portfolio, simulate_investment, search_fund_documents, analyze_portfolio | N/A | N/A | ✗ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0220 |
| M5 | 1 | ok | 8.8 | search_fund_documents | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0054 |
| M6 | 1 | ok | 2.4 | — | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0004 |
| SYN-R03 | 1 | ok | 4.4 | search_fund_documents | N/A | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | 1.00 | 0.0027 |
| SYN-R05 | 1 | ok | 5.0 | search_fund_documents | N/A | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | 1.00 | 0.0031 |
| SYN-R08 | 1 | ok | 8.6 | search_fund_documents, calculate | N/A | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | 1.00 | 0.0038 |
| SYN-R09 | 1 | ok | 4.4 | search_fund_documents | N/A | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | 1.00 | 0.0027 |
| SYN-R10 | 1 | ok | 5.6 | search_fund_documents | N/A | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | 1.00 | 0.0031 |
| SYN-R11 | 1 | ok | 5.9 | search_fund_documents | N/A | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | 1.00 | 0.0033 |
| SYN-R12 | 1 | ok | 4.8 | search_fund_documents | N/A | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | 0.00 | 0.0027 |
| SYN-R13 | 1 | ok | 4.3 | search_fund_documents | N/A | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | 1.00 | 0.0028 |
| SYN-R14 | 1 | ok | 7.6 | search_fund_documents, calculate | N/A | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | 1.00 | 0.0038 |
| SYN-R16 | 1 | ok | 7.9 | search_fund_documents, calculate | N/A | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | 1.00 | 0.0061 |
| SYN-B01 | 1 | ok | 12.6 | get_portfolio, search_fund_documents | N/A | ✔ | ✗ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0074 |
| SYN-B02 | 1 | ok | 7.8 | search_fund_documents | N/A | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0055 |
| SYN-B03 | 1 | ok | 9.6 | get_portfolio, search_fund_documents | N/A | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0062 |
| SYN-B04 | 1 | ok | 4.0 | — | N/A | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0008 |
| SYN-B05 | 1 | ok | 8.1 | search_fund_documents | N/A | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0056 |
| SYN-B06 | 1 | ok | 12.6 | search_fund_documents | N/A | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0076 |
| SYN-B07 | 1 | ok | 4.7 | — | N/A | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0010 |
| SYN-B08 | 1 | ok | 23.6 | get_portfolio, analyze_portfolio, analyze_portfolio, analyze_portfolio, search_fund_documents, analyze_portfolio, calculate, calculate | N/A | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0219 |
