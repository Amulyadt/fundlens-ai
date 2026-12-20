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
