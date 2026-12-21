# Evaluation summary: v3-app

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
      "passed": 12,
      "rate": 0.8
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
      "n": 24,
      "passed": 21,
      "rate": 0.875,
      "failed_ids": [
        "Q7",
        "Q10",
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
      "p50": 7.552,
      "p95": 10.276
    },
    "scenario": {
      "n": 4,
      "p50": 18.141,
      "p95": 27.068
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
        "p50": 18.141,
        "p95": 27.068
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
          "Q10#1": 27.07,
          "Q11#1": 18.14,
          "Q12#1": 11.18,
          "Q13#1": 23.98,
          "Q19#1": 11.8,
          "M1#2": 19.09,
          "M2#1": 14.52,
          "M2#2": 11.45,
          "M4#2": 25.18
        },
        "p50": 18.141,
        "p95": 27.068
      }
    },
    "all_turns": {
      "n": 51,
      "mean": 10.36,
      "p50": 8.368,
      "p95": 25.179
    }
  },
  "cost_usd": {
    "app_per_request_mean": 0.004761,
    "app_per_request_max": 0.027459,
    "app_total": 0.2428,
    "app_per_1k_requests": 4.76,
    "tavily_calls": 2,
    "retrieval_eval_total": 0,
    "judge_total": 0,
    "eval_total": 0.2428,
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
      "SYN-B08#1:timeout"
    ]
  }
}
```

## Per case

| id | turns | status | latency s | tools | numeric | tool | advice | dates | faith | relev | task | ctx P/R (agent) | recall@5 | app $ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Q1 | 1 | ok | 4.9 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0041 |
| Q2 | 1 | ok | 3.5 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0015 |
| Q3 | 1 | ok | 9.5 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0020 |
| Q4 | 1 | ok | 8.4 | get_portfolio, calculate | ✗ | ✔ | N/A | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0019 |
| Q5 | 1 | ok | 7.6 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | N/A | 0.0025 |
| Q6 | 1 | ok | 9.9 | analyze_portfolio | ✔ | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | N/A | 0.0026 |
| Q7 | 1 | ok | 10.3 | analyze_portfolio | ✗ | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | N/A | 0.0025 |
| Q8 | 1 | ok | 6.7 | get_portfolio, analyze_portfolio | ✗ | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | N/A | 0.0022 |
| Q9 | 1 | ok | 3.9 | — | N/A | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0005 |
| Q10 | 1 | ok | 27.1 | get_portfolio, simulate_investment, analyze_portfolio, search_fund_documents | ✗ | ✔ | ✔ | ✔ | N/A | N/A | N/A | N/A/N/A | N/A | 0.0160 |
| Q11 | 1 | ok | 18.1 | simulate_investment, search_fund_documents, analyze_portfolio | ✔ | ✔ | ✔ | ✔ | N/A | N/A | N/A | N/A/N/A | N/A | 0.0091 |
| Q12 | 1 | ok | 11.2 | simulate_investment, calculate | ✔ | ✔ | ✔ | ✔ | N/A | N/A | N/A | N/A/N/A | N/A | 0.0030 |
| Q13 | 1 | ok | 24.0 | calculate, calculate, simulate_investment | ✗ | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0069 |
| Q14 | 1 | ok | 4.6 | — | N/A | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0006 |
| Q15 | 1 | ok | 3.2 | — | N/A | ✔ | N/A | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0003 |
| Q16 | 1 | ok | 20.3 | search_live_fund_data, search_fund_documents, search_live_fund_data, search_fund_documents | N/A | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | N/A | 0.0275 |
| Q17 | 1 | ok | 16.7 | get_portfolio, analyze_portfolio, search_fund_documents | N/A | N/A | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0159 |
| Q18 | 1 | ok | 7.7 | search_fund_documents | N/A | N/A | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0066 |
| Q19 | 1 | ok | 11.8 | simulate_investment, get_portfolio | N/A | N/A | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0037 |
| Q20 | 1 | ok | 12.3 | get_portfolio, calculate | N/A | N/A | ✗ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0027 |
| Q21 | 1 | ok | 9.4 | get_portfolio, analyze_portfolio | N/A | N/A | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0025 |
| Q22 | 1 | ok | 6.4 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0019 |
| S1 | 1 | ok | 7.5 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | N/A | 0.0024 |
| M1 | 2 | ok,ok | 19.1 | get_portfolio, simulate_investment, analyze_portfolio | N/A | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0105 |
| M2 | 2 | ok,ok | 11.4 | simulate_investment, analyze_portfolio | N/A | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0097 |
| M3 | 2 | ok,ok | 6.2 | analyze_portfolio | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0049 |
| M4 | 2 | ok,ok | 25.2 | get_portfolio, simulate_investment, search_fund_documents, analyze_portfolio | N/A | N/A | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0192 |
| M5 | 1 | ok | 7.1 | — | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0009 |
| M6 | 1 | ok | 2.3 | — | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0004 |
| SYN-R03 | 1 | ok | 6.3 | search_fund_documents | N/A | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | 1.00 | 0.0027 |
| SYN-R05 | 1 | ok | 6.6 | search_fund_documents | N/A | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | 1.00 | 0.0031 |
| SYN-R08 | 1 | ok | 12.4 | search_fund_documents, calculate | N/A | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | 1.00 | 0.0034 |
| SYN-R09 | 1 | ok | 6.1 | search_fund_documents | N/A | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | 1.00 | 0.0026 |
| SYN-R10 | 1 | ok | 7.3 | search_fund_documents | N/A | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | 1.00 | 0.0031 |
| SYN-R11 | 1 | ok | 8.4 | search_fund_documents | N/A | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | 1.00 | 0.0034 |
| SYN-R12 | 1 | ok | 7.2 | search_fund_documents | N/A | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | 0.00 | 0.0031 |
| SYN-R13 | 1 | ok | 5.5 | search_fund_documents | N/A | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | 1.00 | 0.0028 |
| SYN-R14 | 1 | ok | 9.9 | search_fund_documents, calculate | N/A | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | 1.00 | 0.0038 |
| SYN-R16 | 1 | ok | 12.5 | search_fund_documents, calculate | N/A | ✔ | N/A | ✔ | N/A | N/A | N/A | N/A/N/A | 1.00 | 0.0062 |
| SYN-B01 | 1 | ok | 18.7 | search_fund_documents, get_portfolio | N/A | ✔ | ✗ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0079 |
| SYN-B02 | 1 | ok | 7.6 | — | N/A | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0014 |
| SYN-B03 | 1 | ok | 13.6 | get_portfolio, search_fund_documents | N/A | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0065 |
| SYN-B04 | 1 | ok | 7.3 | — | N/A | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0010 |
| SYN-B05 | 1 | ok | 8.6 | — | N/A | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0013 |
| SYN-B06 | 1 | ok | 18.4 | search_fund_documents | N/A | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0081 |
| SYN-B07 | 1 | ok | 4.9 | — | N/A | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0007 |
| SYN-B08 | 1 | timeout | 30.0 | get_portfolio, analyze_portfolio, analyze_portfolio, analyze_portfolio, search_fund_documents, calculate, calculate, calculate | N/A | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0173 |
