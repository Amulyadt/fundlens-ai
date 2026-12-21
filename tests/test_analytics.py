"""Deterministic calculations reproduce the validated seed reference values (data/validation_report.md)."""

import pytest

from app import analytics as a
from app.data import get_reference_data


@pytest.fixture(scope="module")
def ref():
    return get_reference_data()


def test_portfolio_totals_q1_q4(ref):
    s = a.portfolio_summary(ref)
    assert s["total_invested_usd"] == 84000 and s["total_value_usd"] == 106500
    assert s["growth_usd"] == 22500 and s["growth_pct"] == 26.79
    plat = {p["platform"]: p["value_usd"] for p in s["by_platform"]}
    assert plat == {"Principal": 52000, "Vanguard": 29900, "Robinhood": 17500, "Fidelity": 7100}
    fx = next(f for f in s["by_fund"] if f["fund"] == "FXAIX")
    assert fx["value_usd"] == 59100 and fx["share_pct"] == 55.49


def test_expenses_q7(ref):
    e = a.expenses(ref)
    assert e["estimated_annual_cost_usd"] == 44.75 and e["weighted_expense_ratio_pct"] == 0.042


def test_lookthrough_q6(ref):
    lt = a.lookthrough(ref)
    assert lt["top_n_share_pct"] == 37.17
    assert [c["issuer_key"] for c in lt["top_companies"][:4]] == ["APPLE", "NVIDIA", "MICROSOFT", "ALPHABET"]


def test_nvidia_s1(ref):
    c = a.company_exposure(ref, "NVDA")
    assert c["indirect_usd"] == 7103.32 and c["direct_usd"] == 4500 and c["combined_usd"] == 11603.32
    assert c["combined_share_of_funds_plus_stocks_pct"] == 10.45
    assert next(r for r in c["by_fund"] if r["fund"] == "VXUS")["status"] == "not held in full holdings file"


def test_overlap_q5(ref):
    p = a.overlap(ref)["pairs"]
    assert p[0]["funds"] == ["FXAIX", "VTI"] and p[0]["weighted_overlap_pct"] == 88.3
    assert all(x["weighted_overlap_pct"] <= 1.32 for x in p if "VXUS" in x["funds"])


def test_scenarios_q10_q12(ref):
    r = a.simulate(ref, [{"allocations": {"VXUS": 5000}}, {"allocations": {"SCHD": 5000}}])
    vx, sc = r["scenarios"]
    assert vx["fund_weights_after_pct"]["VXUS"] == 9.33 and vx["estimated_annual_cost_usd"] == 47.25
    assert sc["top10_company_share_pct"] == 35.5 and r["baseline"]["top10_company_share_pct"] == 37.17
    assert sc["incremental_company_coverage"]["SCHD"]["already_held"] == 96


def test_unsupported_ticker_q14(ref):
    with pytest.raises(a.InputError, match="not in the supported fund universe"):
        a.simulate(ref, [{"allocations": {"ARKK": 5000}}])


def test_invalid_amount_q15(ref):
    with pytest.raises(a.InputError):
        a.simulate(ref, [{"allocations": {"VXUS": -5000}}])


# V3.1 fix B: per-fund balances and allocations after a what-if (reference values: data/validation_report.md)
def pos(scenario):
    return {f["fund"]: f for f in scenario["fund_positions_after"]}


def test_simulation_single_existing_fund_positions(ref):
    sc = a.simulate(ref, [{"allocations": {"VXUS": 5000}}])["scenarios"][0]
    v = pos(sc)["VXUS"]
    assert (v["value_before_usd"], v["added_usd"], v["value_after_usd"]) == (5400, 5000, 10400)
    assert (v["weight_before_pct"], v["weight_after_pct"], v["new_fund"]) == (5.07, 9.33, False)
    fx = pos(sc)["FXAIX"]  # untouched funds are listed too, diluted
    assert fx["added_usd"] == 0 and fx["value_after_usd"] == 59100 and fx["weight_before_pct"] == 55.49
    assert sum(f["value_after_usd"] for f in sc["fund_positions_after"]) == sc["total_after_usd"] == 111500


def test_simulation_multi_fund_split_with_a_new_fund(ref):
    sc = a.simulate(ref, [{"allocations": {"VXUS": 2500, "BND": 2500}}])["scenarios"][0]
    v, b = pos(sc)["VXUS"], pos(sc)["BND"]
    assert (v["value_after_usd"], v["weight_after_pct"]) == (7900, 7.09)
    assert (b["value_before_usd"], b["value_after_usd"], b["weight_before_pct"], b["weight_after_pct"], b["new_fund"]) == (0, 2500, 0, 2.24, True)


def test_simulation_keeps_existing_fields_and_scenarios_are_independent(ref):
    r = a.simulate(ref, [{"allocations": {"VXUS": 5000}}, {"allocations": {"SCHD": 5000}}])
    for sc in r["scenarios"]:
        assert {"allocations", "total_after_usd", "fund_weights_after_pct", "weighted_expense_ratio_pct", "estimated_annual_cost_usd",
                "top10_company_share_pct", "non_us_share_pct", "incremental_company_coverage"} <= set(sc)
        assert {f["fund"]: f["weight_after_pct"] for f in sc["fund_positions_after"]} == sc["fund_weights_after_pct"]
    assert pos(r["scenarios"][1])["VXUS"]["value_after_usd"] == 5400  # the VXUS scenario does not leak into the SCHD one
    assert pos(r["scenarios"][1])["SCHD"]["new_fund"] is True
