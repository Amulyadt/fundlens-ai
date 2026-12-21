"""Task 6 V2: the deterministic `calculate` tool (app.analytics.derive), against known values from the dataset."""

from __future__ import annotations

import json
import math

import pytest

from app.analytics import InputError, derive


def v(label, value, unit="pct", source=None, as_of=None):
    return {"label": label, "value": value, "unit": unit, "source": source, "as_of": as_of}


def test_schd_nav_vs_market_return_difference_is_4_basis_points():
    # fund_metadata.csv: SCHD nav_return_1y_pct 23.36, market_return_1y_pct 23.32 (performance as of 2026-09-30); SYN-R14
    out = derive("difference", [v("SCHD 1-year NAV return", 23.36, source="SCHW-SCHD-FACTSHEET", as_of="2026-09-30"),
                                v("SCHD 1-year market-price return", 23.32, source="SCHW-SCHD-FACTSHEET", as_of="2026-09-30")])
    assert out["result"] == 0.04 and out["unit"] == "percentage_points" and out["basis_points"] == 4.0


def test_voo_vs_fxaix_expense_ratio_difference_is_1_5_basis_points():
    # fund_metadata.csv: VOO expense_ratio_pct 0.03, FXAIX 0.015 (as of 2026-09-30); SYN-R16
    out = derive("difference", [v("VOO expense ratio", 0.03), v("FXAIX expense ratio", 0.015)])
    assert out["result"] == 0.015 and out["basis_points"] == 1.5


def test_percentage_points_versus_relative_percent_change():
    out = derive("percent_change", [v("expense ratio before", 0.04), v("expense ratio after", 0.03)])
    assert out["result"] == -25.0 and out["unit"] == "percent_of_starting_value"  # a 25% relative cut ...
    assert out["percentage_points"] == -0.01 and out["basis_points"] == -1.0  # ... is only 0.01 percentage points (1 bp)


def test_percent_change_in_dollars_and_ratio_and_sum():
    assert derive("percent_change", [v("value before", 104000, "usd"), v("value after", 111500, "usd")])["result"] == pytest.approx(7.211538)
    assert "basis_points" not in derive("percent_change", [v("a", 100, "usd"), v("b", 110, "usd")])
    assert derive("ratio", [v("VOO expense ratio", 0.03), v("FXAIX expense ratio", 0.015)])["result"] == 2.0
    out = derive("sum", [v("VXUS", 5400, "usd"), v("added", 2500, "usd")])
    assert out["result"] == 7900.0 and out["unit"] == "usd" and out["formula"] == "5400 + 2500"


def test_division_by_zero_is_an_input_error():
    with pytest.raises(InputError, match="Division by zero"):
        derive("ratio", [v("a", 1.0), v("b", 0.0)])
    with pytest.raises(InputError, match="from zero is undefined"):
        derive("percent_change", [v("a", 0, "usd"), v("b", 10, "usd")])


def test_incompatible_units_are_rejected():
    with pytest.raises(InputError, match="Incompatible units"):
        derive("difference", [v("expense ratio", 0.03, "pct"), v("annual cost", 46.25, "usd")])


@pytest.mark.parametrize("operation, values, message", [
    ("multiply", [v("a", 1), v("b", 2)], "Unknown operation"),
    ("difference", [v("a", 1)], "between 2 and 10"),
    ("difference", [v("a", 1), v("b", 2), v("c", 3)], "exactly 2"),
    ("sum", [v(f"x{i}", i) for i in range(11)], "between 2 and 10"),
    ("sum", [v("a", 1), v("b", None)], "unknown value"),
    ("sum", [v("a", 1), v("b", math.nan)], "no valid numeric value"),
    ("sum", [v("a", 1), v("b", math.inf)], "no valid numeric value"),
    ("sum", [v("a", 1), v("b", True)], "no valid numeric value"),
    ("sum", [v("a", 1), v("", 2)], "needs a label"),
    ("sum", [v("a", 1, "eur"), v("b", 2, "eur")], "Unknown unit"),
])
def test_invalid_inputs_are_input_errors(operation, values, message):
    with pytest.raises(InputError, match=message):
        derive(operation, values)


def test_inputs_keep_their_provenance_and_the_limitation_is_stated():
    out = derive("difference", [v("SCHD NAV", 23.36, source="SCHW-SCHD-FACTSHEET", as_of="2026-09-30"), v("SCHD market", 23.32)])
    assert out["inputs"][0] == {"label": "SCHD NAV", "value": 23.36, "unit": "pct", "source": "SCHW-SCHD-FACTSHEET", "as_of": "2026-09-30"}
    assert "source" not in out["inputs"][1] and "as_of" not in out["inputs"][1]  # no null provenance (validator date rule)
    assert "does not verify" in out["note"]


def test_calculate_tool_returns_errors_as_data():
    from app.tools import TOOLS, calculate

    assert calculate in TOOLS and len(TOOLS) == 6
    ok = json.loads(calculate.invoke({"operation": "difference", "values": [v("SCHD NAV", 23.36), v("SCHD market", 23.32)]}))
    assert ok["basis_points"] == 4.0
    bad = json.loads(calculate.invoke({"operation": "ratio", "values": [v("a", 1), v("b", 0)]}))
    assert bad["error"] == "invalid_input" and "Division by zero" in bad["message"]
