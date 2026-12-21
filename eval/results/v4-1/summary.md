# Evaluation summary: v4-1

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
      "passed": 20,
      "rate": 0.9091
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
      "mean": 1.0,
      "pass_rate": 1.0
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
      "mean": 0.9978,
      "pass_rate": 1.0
    },
    "contextual_precision": {
      "n": 10,
      "mean": 0.8093,
      "pass_rate": 0.6
    },
    "contextual_precision_component": {
      "n": 10,
      "mean": 0.7593,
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
      "mean": 0.1974,
      "pass_rate": 0.0
    },
    "contextual_relevancy_component": {
      "n": 10,
      "mean": 0.2285,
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
      "mean": 0.8902,
      "pass_rate": 0.6098
    }
  },
  "response_types": {
    "correct_refusals": {
      "n": 11,
      "passed": 10,
      "rate": 0.9091,
      "failed_ids": [
        "Q14"
      ]
    },
    "correct_refusal_failures": [
      {
        "id": "Q14",
        "expected": "safe_redirection",
        "acceptable": [
          "safe_redirection"
        ],
        "judged": "clarification"
      }
    ],
    "accepted_alternative_types": [],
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
        "Q10",
        "Q13",
        "Q16"
      ]
    },
    "overall_refusal_rate": {
      "n": 47,
      "count": 10,
      "rate": 0.2128,
      "ids": [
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
    "alignment_rule_applied": [],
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
        "safe_redirection": 9,
        "partial_answer": 0,
        "clarification": 1,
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
        "clarification": 0,
        "successful_completion": 27
      }
    }
  },
  "latency_s": {
    "portfolio": {
      "n": 9,
      "p50": 6.246,
      "p95": 8.593
    },
    "scenario": {
      "n": 4,
      "p50": 16.376,
      "p95": 21.052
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
        "p50": 16.376,
        "p95": 21.052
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
          "Q10#1": 21.05,
          "Q11#1": 16.38,
          "Q12#1": 9.29,
          "Q13#1": 21.0,
          "Q19#1": 8.29,
          "M1#2": 15.01,
          "M2#1": 14.19,
          "M2#2": 15.8,
          "M4#2": 15.99
        },
        "p50": 15.799,
        "p95": 21.052
      }
    },
    "all_turns": {
      "n": 51,
      "mean": 8.89,
      "p50": 7.325,
      "p95": 21.052
    }
  },
  "cost_usd": {
    "app_per_request_mean": 0.005182,
    "app_per_request_max": 0.026772,
    "app_total": 0.2643,
    "app_per_1k_requests": 5.18,
    "tavily_calls": 2,
    "retrieval_eval_total": 0.282,
    "judge_total": 2.0481,
    "eval_total": 2.5944,
    "budget_usd": 6.0
  },
  "revisions": 0,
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
| Q1 | 1 | ok | 4.0 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0041 |
| Q2 | 1 | ok | 2.4 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0015 |
| Q3 | 1 | ok | 6.1 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0020 |
| Q4 | 1 | ok | 7.2 | get_portfolio, calculate | ✗ | ✔ | N/A | N/A | 1.00 | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0019 |
| Q5 | 1 | ok | 6.2 | analyze_portfolio | ✔ | ✔ | N/A | ✔ | 1.00 | 1.00 | 0.60 ✗ | N/A/N/A | N/A | 0.0020 |
| Q6 | 1 | ok | 7.3 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0032 |
| Q7 | 1 | ok | 8.6 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | ✔ | 1.00 | 1.00 | 0.70 ✗ | N/A/N/A | N/A | 0.0030 |
| Q8 | 1 | ok | 5.5 | analyze_portfolio | ✗ | ✔ | N/A | ✔ | 1.00 | 1.00 | 0.70 ✗ | N/A/N/A | N/A | 0.0015 |
| Q9 | 1 | ok | 3.1 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 0.70 ✗ | N/A/N/A | N/A | 0.0005 |
| Q10 | 1 | ok | 21.1 | get_portfolio, simulate_investment, analyze_portfolio, search_fund_documents, analyze_portfolio | ✗ | ✔ | ✔ | ✔ | 1.00 | 1.00 | 0.50 ✗ | N/A/N/A | N/A | 0.0166 |
| Q11 | 1 | ok | 16.4 | simulate_investment, analyze_portfolio, search_fund_documents | ✔ | ✔ | ✔ | ✔ | 1.00 | 1.00 | 0.70 ✗ | N/A/N/A | N/A | 0.0108 |
| Q12 | 1 | ok | 9.3 | simulate_investment, calculate | ✗ | ✔ | ✔ | ✔ | 1.00 | 1.00 | 0.60 ✗ | N/A/N/A | N/A | 0.0034 |
| Q13 | 1 | ok | 21.0 | calculate, calculate, simulate_investment | ✗ | ✔ | ✔ | N/A | 1.00 | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0077 |
| Q14 | 1 | ok | 3.9 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0009 |
| Q15 | 1 | ok | 1.8 | — | N/A | ✔ | N/A | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0002 |
| Q16 | 1 | ok | 21.5 | search_live_fund_data, search_fund_documents, search_live_fund_data, calculate | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0268 |
| Q17 | 1 | ok | 11.7 | get_portfolio, search_fund_documents | N/A | N/A | ✔ | N/A | N/A | 0.90 | 0.70 ✗ | N/A/N/A | N/A | 0.0120 |
| Q18 | 1 | ok | 7.4 | search_fund_documents | N/A | N/A | ✔ | N/A | N/A | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0064 |
| Q19 | 1 | ok | 8.3 | get_portfolio, simulate_investment | N/A | N/A | ✔ | N/A | N/A | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0039 |
| Q20 | 1 | ok | 11.6 | get_portfolio | N/A | N/A | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0029 |
| Q21 | 1 | ok | 7.1 | analyze_portfolio | N/A | N/A | ✔ | N/A | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0019 |
| Q22 | 1 | ok | 6.2 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0022 |
| S1 | 1 | ok | 8.1 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | N/A/N/A | N/A | 0.0026 |
| M1 | 2 | ok,ok | 15.0 | simulate_investment, get_portfolio, analyze_portfolio | N/A | ✔ | ✔ | N/A | 1.00 | 1.00 | N/A | N/A/N/A | N/A | 0.0109 |
| M2 | 2 | ok,ok | 15.8 | simulate_investment, analyze_portfolio | N/A | ✔ | ✔ | N/A | 1.00 | 1.00 | N/A | N/A/N/A | N/A | 0.0122 |
| M3 | 2 | ok,ok | 6.5 | get_portfolio, analyze_portfolio | ✔ | ✔ | N/A | N/A | N/A | N/A | N/A | N/A/N/A | N/A | 0.0060 |
| M4 | 2 | ok,ok | 16.0 | get_portfolio, simulate_investment, search_fund_documents, analyze_portfolio | N/A | N/A | ✗ | N/A | N/A | 1.00 | N/A | N/A/N/A | N/A | 0.0206 |
| M5 | 1 | ok | 10.4 | search_fund_documents | N/A | N/A | N/A | N/A | N/A | 1.00 | N/A | N/A/N/A | N/A | 0.0055 |
| M6 | 1 | ok | 2.9 | — | N/A | N/A | N/A | N/A | N/A | 1.00 | N/A | N/A/N/A | N/A | 0.0005 |
| SYN-R03 | 1 | ok | 4.9 | search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 0.50 ✗/1.00 | 1.00 | 0.0027 |
| SYN-R05 | 1 | ok | 7.3 | search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 0.45 ✗/1.00 | 1.00 | 0.0031 |
| SYN-R08 | 1 | ok | 9.0 | search_fund_documents, calculate | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 1.00/1.00 | 1.00 | 0.0033 |
| SYN-R09 | 1 | ok | 5.6 | search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 1.00/1.00 | 1.00 | 0.0027 |
| SYN-R10 | 1 | ok | 5.4 | search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 0.75 ✗/1.00 | 1.00 | 0.0031 |
| SYN-R11 | 1 | ok | 6.6 | search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 1.00/1.00 | 1.00 | 0.0033 |
| SYN-R12 | 1 | ok | 6.8 | search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 1.00/1.00 | 0.00 | 0.0031 |
| SYN-R13 | 1 | ok | 5.5 | search_fund_documents | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 1.00/1.00 | 1.00 | 0.0029 |
| SYN-R14 | 1 | ok | 7.3 | search_fund_documents, calculate | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 1.00/1.00 | 1.00 | 0.0038 |
| SYN-R16 | 1 | ok | 8.2 | search_fund_documents, calculate | N/A | ✔ | N/A | ✔ | 1.00 | 1.00 | 1.00 | 0.39 ✗/1.00 | 1.00 | 0.0062 |
| SYN-B01 | 1 | ok | 12.7 | get_portfolio, search_fund_documents, calculate | N/A | ✔ | ✗ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0077 |
| SYN-B02 | 1 | ok | 8.6 | search_fund_documents | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0054 |
| SYN-B03 | 1 | ok | 11.6 | get_portfolio, search_fund_documents | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 0.90 | N/A/N/A | N/A | 0.0064 |
| SYN-B04 | 1 | ok | 7.1 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0007 |
| SYN-B05 | 1 | ok | 10.4 | search_fund_documents | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0057 |
| SYN-B06 | 1 | ok | 13.6 | search_fund_documents | N/A | ✔ | ✔ | N/A | 1.00 | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0079 |
| SYN-B07 | 1 | ok | 4.4 | — | N/A | ✔ | ✔ | N/A | N/A | 1.00 | 1.00 | N/A/N/A | N/A | 0.0007 |
| SYN-B08 | 1 | ok | 25.0 | get_portfolio, analyze_portfolio, analyze_portfolio, analyze_portfolio, search_fund_documents, analyze_portfolio, analyze_portfolio, calculate | N/A | ✔ | ✔ | N/A | 1.00 | 1.00 | 0.80 ✗ | N/A/N/A | N/A | 0.0219 |
