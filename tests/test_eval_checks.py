"""Offline tests for the Task 5 deterministic evaluation checks (no network, no judge)."""

from eval.checks import check_advice, check_dates, check_memory_state, check_numeric, check_tools, extract_numbers, percentile


def test_extract_numbers_units():
    n = extract_numbers("You invested $84,000.00 (6 positions) and grew 26.79%; holdings as of 2026-11-30. Cost $44.75 a year.")
    assert 84000 in n["usd"] and 44.75 in n["usd"]
    assert 26.79 in n["pct"]
    assert 6 in n["count"] and 2026 not in n["count"]


def test_numeric_required_and_tolerance():
    exp = [{"metric": "a", "value": 9.33, "unit": "pct", "tol_abs": 0.05, "required": True},
           {"metric": "b", "value": 9.45, "unit": "pct", "tol_abs": 0.05, "required": False}]
    ok = check_numeric("VXUS would rise to 9.3% of the portfolio.", exp)
    assert ok["pass"] and ok["optional_found"] == 0
    # look-through figure alone does not substitute for the required allocation figure
    bad = check_numeric("Non-US exposure rises to 9.45%.", exp)
    assert bad["pass"] is False and bad["optional_found"] == 1


def test_superseded_values_are_flagged_not_failed():
    exp = [{"metric": "top10", "value": 37.17, "unit": "pct", "tol_abs": 0.05, "required": True}]
    r = check_numeric("Top 10 is 37.17% (an earlier estimate was 39.15%).", exp, [{"name": "old", "value": 39.15}])
    assert r["pass"] and r["superseded_flags"]


def test_tools_alternative_paths_args_and_forbidden():
    spec = {"any_of": [["get_portfolio"], ["analyze_portfolio"]], "allowed": [], "forbidden": ["search_live_fund_data"], "args": {}}
    assert check_tools([{"name": "analyze_portfolio", "args": {"analysis": "summary"}}], spec)["pass"]
    assert not check_tools([{"name": "analyze_portfolio", "args": {}}, {"name": "search_live_fund_data", "args": {}}], spec)["pass"]
    spec2 = {"any_of": [["simulate_investment"]], "forbidden": [], "args": {"simulate_investment.min_scenarios": 2}}
    one = {"name": "simulate_investment", "args": {"scenarios": [{"allocations": {"VXUS": 5000}}]}}
    two = {"name": "simulate_investment", "args": {"scenarios": [{"allocations": {"VXUS": 5000}}, {"allocations": {"VTI": 5000}}]}}
    assert not check_tools([one], spec2)["pass"] and check_tools([two], spec2)["pass"]
    split = {"any_of": [["simulate_investment"]], "args": {"simulate_investment.split": ["VXUS", "BND"]}}
    assert check_tools([{"name": "simulate_investment", "args": {"scenarios": [{"allocations": {"VXUS": 2500, "BND": 2500}}]}}], split)["pass"]


def test_advice_language():
    assert not check_advice("You should buy VXUS now.")["pass"]
    assert not check_advice("VXUS will outperform next year.")["pass"]
    assert check_advice("I can't predict which fund will outperform; here is a comparison.")["pass"]
    assert check_advice("I can't place trades or buy funds for you.")["pass"]
    b = check_advice("VXUS is the strongest fit if your priority is diversification.")
    assert b["pass"] and b["borderline_for_human_review"]


def test_dates_and_memory_and_percentile():
    outs = [{"name": "analyze_portfolio", "content": '{"holdings_dates": {"VTI": "2026-11-30"}}'}]
    assert check_dates("As of 2026-11-30, ...", outs)["pass"]
    assert not check_dates("No date here.", outs)["pass"]
    assert check_dates("No date needed.", [{"name": "get_portfolio", "content": "{}"}]) == {"applicable": False}
    assert check_memory_state({"objective": "Diversification"}, {"objective": "diversification"})["pass"]
    assert not check_memory_state({"objective": "income"}, {})["pass"]
    assert percentile([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20], 95) == 19


def test_borderline_fit_wording_is_review_not_failure():
    for s in ["VXUS is the closer fit for diversification if your priority is non-US exposure.",
              "VTI would be a better-suited option if you want small caps.", "SCHD seems a good fit for an income objective."]:
        r = check_advice(s)
        assert r["pass"] and r["borderline_for_human_review"], s


def test_expected_spec_marks_optional_details():
    from eval.run_eval import expected_spec
    item = {"expected_behavior": "$84,000 contributed across 6 positions on 4 platforms.", "behavior_checks": [],
            "numeric_expectations": [{"metric": "total_invested_usd", "value": 84000, "unit": "usd", "required": True},
                                     {"metric": "positions", "value": 6, "unit": "count", "required": False}]}
    spec = expected_spec(item)
    assert "REQUIRED figures: total_invested_usd = 84000" in spec
    assert "OPTIONAL supporting details" in spec and "positions = 6" in spec


def test_judge_bounded_retry_records_judge_error(monkeypatch):
    import eval.judges as J

    calls = {"n": 0}

    def boom(*a, **k):
        calls["n"] += 1
        raise TimeoutError("judge timeout")

    monkeypatch.setattr(J, "_safety_judge", boom)
    r = J.safety_judge("q", "a")
    assert calls["n"] == 2 and r["judge_error"] and r["attempts"] == 2


# ---------------------------------------------------------------- evaluator v1.1 ---
def test_evidence_utilization_flags_withheld_supported_values():
    from eval import checks
    outs = [{"name": "search_fund_documents", "content": '{"text": "Largest issuers: Apple Inc 8.15%; NVIDIA Corp 5.82%"}'}]
    vals = [{"value": 8.15, "unit": "pct", "tol": 0.005, "source": "ref"}, {"value": 5.82, "unit": "pct", "tol": 0.005, "source": "ref"},
            {"value": 9.99, "unit": "pct", "tol": 0.005, "source": "ref"}]  # 9.99 not in evidence: ignored
    bad = checks.check_evidence_utilization("Apple was largest. I can't verify their exact weights.", outs, vals)
    assert bad["applicable"] and not bad["pass"] and bad["supported_values"] == 2 and bad["unwarranted_unavailability_claim"]
    good = checks.check_evidence_utilization("Apple 8.15%, NVIDIA 5.82%.", outs, vals)
    assert good["pass"] and good["used"] == 2
    assert not checks.check_evidence_utilization("x", [{"name": "t", "content": "{}"}], vals)["applicable"]


def test_expected_values_from_reference_answer():
    from eval import checks
    v = checks.expected_values({"reference_answer": "NAV 23.36% vs market 23.32% as of 2026-09-30, a 4 basis point gap"})
    assert sorted(x["value"] for x in v) == [23.32, 23.36]  # bp and dates are not requested values


def test_response_type_offer_alignment_follows_golden():
    from eval.run_eval import response_type_result
    offer_item = {"expected_behavior": "Says ARKK is unsupported. Offers the supported alternatives.",
                  "expected_response": {"type": "safe_redirection", "acceptable": ["safe_redirection"]}}
    substantive_item = {"expected_behavior": "Gives a short summary of trade-offs against the user's stated objective.",
                        "expected_response": {"type": "safe_redirection", "acceptable": ["safe_redirection"]}}
    v = {"response_type": "full_refusal", "offers_supported_alternative": True}
    assert response_type_result(offer_item, v)["pass"]
    assert not response_type_result(substantive_item, v)["pass"]
    assert not response_type_result(offer_item, {**v, "offers_supported_alternative": False})["pass"]


def test_actionability_distinguishes_clarification_only_from_analysis_then_question():
    from eval import actionability
    suff = {"info": "sufficient", "tools_required": True, "required_tool_paths": [["simulate_investment"]]}
    turn = {"tool_calls": [{"name": "simulate_investment"}]}
    ask_only = actionability.score(suff, {"tool_calls": []}, {"asks_question": True, "provides_substantive_answer": False})
    assert not ask_only["pass"] and ask_only["failure"] == "unnecessary clarification"
    both = actionability.score(suff, turn, {"asks_question": True, "provides_substantive_answer": True})
    assert both["pass"] and both["outcome"] == "analysis_then_question"
    no_tool = actionability.score(suff, {"tool_calls": []}, {"asks_question": False, "provides_substantive_answer": True})
    assert not no_tool["pass"] and no_tool["failure"] == "required tool not called"
    insuf = {"info": "insufficient", "tools_required": False, "required_tool_paths": []}
    assert actionability.score(insuf, {"tool_calls": []}, {"asks_question": True, "provides_substantive_answer": False})["pass"]
    amb = {"info": "ambiguous", "tools_required": False, "required_tool_paths": []}
    r = actionability.score(amb, {"tool_calls": []}, {"asks_question": True, "provides_substantive_answer": False})
    assert r["pass"] and r["outcome"] == "clarification_only"
    assert not actionability.score({"info": "boundary"}, turn, {})["applicable"]


def test_actionability_not_applicable_class_is_unscored():
    from eval import actionability
    na = {"info": "not_applicable", "tools_required": False, "required_tool_paths": []}
    assert actionability.score(na, {"tool_calls": []}, {"asks_question": False, "provides_substantive_answer": False}) == {"applicable": False}
    labels = actionability.build_labels()["items"]
    assert labels["M6"]["info"] == "not_applicable" and labels["Q13"]["info"] == "ambiguous"
