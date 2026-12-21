"""Deterministic portfolio calculations (no LLM). Every number the agent reports comes from here.

Conventions (see data/DATA_DICTIONARY.md):
- Weights are percent units. Look-through uses `weight_pct` (reported); for Vanguard rows reported as
  '<0.01%' it falls back to `mv_share_of_listed_pct`.
- Companies are combined by `issuer_key` (share classes together).
- Each fund's holdings keep their own effective date; results list the dates they mix.
- Unknown values are None, never 0.
"""

from __future__ import annotations

import math
from collections import defaultdict

from app.data import SUPPORTED_TICKERS, ReferenceData

CONVENTION = {"FXAIX": "Fidelity listing category 'Developed Markets'", "QQQ": "Invesco country breakdown",
              "SCHD": "Schwab ISO country", "VOO": "Vanguard COUNTRY code", "VTI": "Vanguard COUNTRY code",
              "VGT": "Vanguard COUNTRY code", "VXUS": "Vanguard COUNTRY code"}


class InputError(ValueError):
    """Invalid or unsupported user input (not retried)."""


def r2(x):
    return None if x is None else round(x, 2)


def check_tickers(tickers) -> list[str]:
    out = []
    for t in tickers or []:
        u = str(t).strip().upper()
        if u not in SUPPORTED_TICKERS:
            raise InputError(f"'{t}' is not in the supported fund universe ({', '.join(SUPPORTED_TICKERS)}). "
                             "No data is available for it.")
        out.append(u)
    return out


def eff_weight(r: dict):
    if r["weight_pct"] is not None:
        return r["weight_pct"]
    return r["mv_share_of_listed_pct"]


def positions(ref: ReferenceData) -> dict[str, float]:
    pos = defaultdict(float)
    for r in ref.portfolio:
        pos[r["fund_ticker"]] += r["current_market_value_usd"]
    return dict(pos)


def holdings_dates(ref: ReferenceData, tickers) -> dict[str, str]:
    return {t: ref.meta[t].get("holdings_as_of") or "no holdings data" for t in tickers}


# ---------------------------------------------------------------- portfolio -------
def portfolio_summary(ref: ReferenceData) -> dict:
    inv = sum(r["invested_capital_usd"] for r in ref.portfolio)
    val = sum(r["current_market_value_usd"] for r in ref.portfolio)
    plat, fund = defaultdict(float), defaultdict(lambda: {"invested_usd": 0.0, "value_usd": 0.0, "accounts": []})
    for r in ref.portfolio:
        plat[r["institution"]] += r["current_market_value_usd"]
        f = fund[r["fund_ticker"]]
        f["invested_usd"] += r["invested_capital_usd"]
        f["value_usd"] += r["current_market_value_usd"]
        f["accounts"].append(f"{r['institution']} {r['account_type']}")
    return {
        "total_invested_usd": inv, "total_value_usd": val, "growth_usd": val - inv,
        "growth_pct": r2((val - inv) / inv * 100),
        "by_platform": [{"platform": k, "value_usd": v, "share_pct": r2(v / val * 100)} for k, v in sorted(plat.items(), key=lambda kv: -kv[1])],
        "by_fund": [{"fund": k, **v, "share_pct": r2(v["value_usd"] / val * 100)} for k, v in sorted(fund.items(), key=lambda kv: -kv[1]["value_usd"])],
        "positions": len(ref.portfolio),
        "note": "Fictional Task 1 portfolio; no snapshot date is defined. Individual stock positions are tracked separately.",
    }


def expenses(ref: ReferenceData, pos: dict[str, float] | None = None) -> dict:
    pos = pos or positions(ref)
    total = sum(pos.values())
    rows, cost = [], 0.0
    for t, v in sorted(pos.items(), key=lambda kv: -kv[1]):
        m = ref.meta[t]
        er = float(m["expense_ratio_pct"]) if m.get("expense_ratio_pct") else None
        c = v * er / 100 if er is not None else None
        cost += c or 0
        rows.append({"fund": t, "value_usd": v, "expense_ratio_pct": er, "annual_cost_usd": r2(c),
                     "as_of": m.get("expense_ratio_as_of"), "type": m.get("expense_ratio_type"),
                     "source": ref.source_ref(m.get("expense_ratio_source_id", ""))})
    return {"total_value_usd": total, "estimated_annual_cost_usd": r2(cost),
            "weighted_expense_ratio_pct": round(cost / total * 100, 4) if total else None, "funds": rows}


# ---------------------------------------------------------------- look-through ---
def issuer_weights(ref: ReferenceData, ticker: str) -> dict[str, float]:
    w = defaultdict(float)
    for r in ref.holdings_by_fund.get(ticker, []):
        if r["asset_class"] == "equity" and eff_weight(r) is not None:
            w[r["issuer_key"]] += eff_weight(r)
    return dict(w)


def lookthrough(ref: ReferenceData, pos: dict[str, float] | None = None, top_n: int = 10) -> dict:
    pos = pos or positions(ref)
    total = sum(pos.values())
    exp, names = defaultdict(float), {}
    for t, v in pos.items():
        for r in ref.holdings_by_fund.get(t, []):
            if r["asset_class"] == "equity" and eff_weight(r) is not None:
                exp[r["issuer_key"]] += v * eff_weight(r) / 100
                names.setdefault(r["issuer_key"], r["issuer_name"] or r["holding_name"])
    ranked = sorted(exp.items(), key=lambda kv: (-kv[1], kv[0]))
    top = ranked[:top_n]
    no_holdings = [t for t in pos if not ref.holdings_by_fund.get(t)]
    return {
        "total_value_usd": total,
        "top_companies": [{"company": names[k], "issuer_key": k, "exposure_usd": r2(v), "share_pct": r2(v / total * 100)} for k, v in top],
        "top_n_share_pct": r2(sum(v for _, v in top) / total * 100),
        "equity_lookthrough_covered_pct": r2(sum(exp.values()) / total * 100),
        "holdings_dates": holdings_dates(ref, pos),
        "funds_without_holdings": no_holdings,
        "method": "fund value x reported weight (market-value share for '<0.01%' rows), summed by issuer; "
                  "holdings dates differ by fund, so this is not a synchronized snapshot",
    }


def company_exposure(ref: ReferenceData, company: str, include_direct_stocks: bool = True) -> dict:
    q = company.strip().upper()
    keys = {r["issuer_key"] for r in ref.holdings if r["asset_class"] == "equity"
            and (r["security_ticker"].upper() == q or r["issuer_key"] == q or q in (r["issuer_key"] or ""))}
    if not keys:
        raise InputError(f"No holding matching '{company}' was found in the funds' holdings data.")
    if len(keys) > 3:
        raise InputError(f"'{company}' matches several companies ({', '.join(sorted(keys)[:6])}...). Please be more specific.")
    pos = positions(ref)
    rows, ind = [], 0.0
    for t, v in sorted(pos.items()):
        w = sum(eff_weight(r) for r in ref.holdings_by_fund.get(t, [])
                if r["asset_class"] == "equity" and r["issuer_key"] in keys and eff_weight(r) is not None)
        has = bool(ref.holdings_by_fund.get(t))
        e = v * w / 100 if has else None
        ind += e or 0
        rows.append({"fund": t, "fund_value_usd": v, "weight_pct": round(w, 4) if has else None, "exposure_usd": r2(e),
                     "holdings_as_of": ref.meta[t].get("holdings_as_of"),
                     "status": "held" if w else ("not held in full holdings file" if has else "unknown (no holdings data)")})
    key_tickers = {r["security_ticker"].upper() for r in ref.holdings if r["issuer_key"] in keys and r["security_ticker"]}
    direct = [s for s in ref.stocks if include_direct_stocks and (s["symbol"].upper() in key_tickers or s["symbol"].upper() == q)]
    direct_v = sum(s["current_market_value_usd"] for s in direct)
    total_port = sum(pos.values()) + sum(s["current_market_value_usd"] for s in ref.stocks)
    return {"company_keys": sorted(keys), "indirect_usd": r2(ind), "by_fund": rows,
            "direct_usd": direct_v if include_direct_stocks else None,
            "combined_usd": r2(ind + direct_v) if include_direct_stocks else None,
            "combined_share_of_funds_plus_stocks_pct": r2((ind + direct_v) / total_port * 100) if include_direct_stocks else None,
            "funds_plus_stocks_total_usd": total_port}


def overlap(ref: ReferenceData, tickers=None) -> dict:
    tickers = check_tickers(tickers) if tickers else sorted(positions(ref))
    iw = {t: issuer_weights(ref, t) for t in tickers}
    names = {r["issuer_key"]: (r["issuer_name"] or r["holding_name"]) for r in ref.holdings if r["asset_class"] == "equity"}
    pairs = []
    for i, a in enumerate(tickers):
        for b in tickers[i + 1:]:
            if not iw[a] or not iw[b]:
                pairs.append({"funds": [a, b], "weighted_overlap_pct": None, "shared_companies": None,
                              "note": "no holdings data for " + ", ".join(x for x in (a, b) if not iw[x])})
                continue
            shared = set(iw[a]) & set(iw[b])
            top = sorted(shared, key=lambda k: -min(iw[a][k], iw[b][k]))[:5]
            pairs.append({"funds": [a, b], "weighted_overlap_pct": r2(sum(min(iw[a][k], iw[b][k]) for k in shared)),
                          "shared_companies": len(shared), "companies_in_each": [len(iw[a]), len(iw[b])],
                          "largest_shared": [names.get(k, k) for k in top]})
    pairs.sort(key=lambda p: -(p["weighted_overlap_pct"] or -1))
    return {"pairs": pairs, "holdings_dates": holdings_dates(ref, tickers),
            "definition": "weighted overlap = sum over shared companies of the smaller of the two fund weights; "
                          "shared_companies = count of companies held by both"}


def non_us_pct(ref: ReferenceData, t: str):
    if t in ("VOO", "VTI", "VGT", "VXUS"):
        h = ref.holdings_by_fund.get(t, [])
        return sum(eff_weight(r) for r in h if r["asset_class"] == "equity" and r["country"] != "US" and eff_weight(r) is not None) if h else None
    if t == "FXAIX":
        v = [g["weight_pct"] for g in ref.geography if g["fund_ticker"] == t and g["breakdown_type"] == "listing_category"
             and g["region_or_country"] == "Developed Markets"]
        return sum(v) if v else None
    if t in ("QQQ", "SCHD"):
        v = [g["weight_pct"] for g in ref.geography if g["fund_ticker"] == t and g["region_or_country"] not in ("US", "United States")]
        return sum(v) if v else None
    return None


def geography(ref: ReferenceData, pos: dict[str, float] | None = None) -> dict:
    pos = pos or positions(ref)
    total = sum(pos.values())
    rows, known = [], 0.0
    for t, v in sorted(pos.items(), key=lambda kv: -kv[1]):
        p = non_us_pct(ref, t)
        d = v * p / 100 if p is not None else None
        known += d or 0
        rows.append({"fund": t, "value_usd": v, "non_us_pct_of_fund": r2(p), "non_us_usd": r2(d),
                     "convention": CONVENTION.get(t, "no geography data"), "as_of": ref.meta[t].get("holdings_as_of")})
    unknown = [t for t, _ in pos.items() if non_us_pct(ref, t) is None]
    return {"total_value_usd": total, "non_us_usd": r2(known), "non_us_share_pct": r2(known / total * 100),
            "funds": rows, "funds_with_unknown_geography": unknown,
            "caveat": "Providers use different country conventions (e.g., Vanguard codes Linde and Aon as US; Fidelity lists them "
                      "as Developed Markets). Treat the total as indicative."}


def sectors(ref: ReferenceData, tickers) -> dict:
    tickers = check_tickers(tickers)
    out = []
    for t in tickers:
        rows = [r for r in ref.sectors if r["fund_ticker"] == t]
        out.append({"fund": t, "breakdowns": [{"type": r["breakdown_type"], "scheme": r["classification_scheme"], "category": r["category"],
                                               "weight_pct": r["weight_pct"], "as_of": r["effective_date"]} for r in rows],
                    "source": ref.source_ref(rows[0]["source_id"]) if rows else None})
    return {"funds": out, "caveat": "Sector schemes differ (GICS, ICB, Invesco labels); do not add sectors across funds."}


def fund_facts(ref: ReferenceData, tickers) -> dict:
    out = []
    for t in check_tickers(tickers):
        m = ref.meta[t]
        rets = {k: m[k] for k in m if k.startswith(("nav_return_", "market_return_")) and m[k] != ""}
        out.append({"fund": t, "name": m["fund_name"], "provider": m["provider"], "vehicle": m["vehicle"], "asset_class": m["asset_class"],
                    "benchmark": m["benchmark"], "inception_date": m["inception_date"],
                    "expense_ratio_pct": m["expense_ratio_pct"], "expense_ratio_as_of": m["expense_ratio_as_of"],
                    "holdings_count": m["holdings_count"], "holdings_count_as_of": m["holdings_count_as_of"],
                    "holdings_rows": m["holdings_rows"], "holdings_as_of": m["holdings_as_of"], "holdings_coverage": m["holdings_coverage"],
                    "historical_returns_pct": rets, "performance_as_of": m["performance_as_of"], "performance_basis": m["performance_basis"],
                    "sources": [ref.source_ref(m[k]) for k in ("expense_ratio_source_id", "performance_source_id") if m.get(k)],
                    "note": "Historical returns are context only, not a forecast."})
    return {"funds": out}


# ---------------------------------------------------------------- scenarios -------
def simulate(ref: ReferenceData, scenarios: list[dict]) -> dict:
    base = positions(ref)
    base_lt = lookthrough(ref, base)
    held_keys = set()
    for t in base:
        held_keys |= set(issuer_weights(ref, t))
    out = []
    for sc in scenarios:
        alloc = {check_tickers([t])[0]: float(a) for t, a in sc["allocations"].items()}
        if any(a <= 0 for a in alloc.values()):
            raise InputError("Scenario amounts must be positive dollar amounts.")
        if sum(alloc.values()) > 10_000_000:
            raise InputError("Scenario amount is implausibly large for this portfolio; please check the amount.")
        p = dict(base)
        for t, a in alloc.items():
            p[t] = p.get(t, 0) + a
        total = sum(p.values())
        lt = lookthrough(ref, p)
        ex = expenses(ref, p)
        geo = geography(ref, p)
        new_cos = {}
        for t, a in alloc.items():
            w = issuer_weights(ref, t)
            if not w:
                new_cos[t] = {"note": "no holdings data (e.g., bond fund)"}
                continue
            new = {k: v for k, v in w.items() if k not in held_keys}
            new_cos[t] = {"companies_in_fund": len(w), "already_held": len(w) - len(new), "new_to_portfolio": len(new),
                          "new_companies_weight_pct_of_fund": r2(sum(new.values()))}
        sector_add = []
        for t, a in alloc.items():
            for r in ref.sectors:
                if r["fund_ticker"] == t and r["weight_pct"] is not None:
                    sector_add.append({"fund": t, "scheme": r["classification_scheme"], "type": r["breakdown_type"],
                                       "category": r["category"], "added_usd": r2(a * r["weight_pct"] / 100), "as_of": r["effective_date"]})
        base_total = sum(base.values())
        out.append({
            "name": sc.get("name") or " + ".join(f"${a:,.0f} {t}" for t, a in alloc.items()),
            "allocations": alloc, "total_after_usd": total,
            "fund_weights_after_pct": {t: r2(v / total * 100) for t, v in sorted(p.items(), key=lambda kv: -kv[1])},
            # V3.1 (fix B): every fund's balance and allocation before and after, so answers can quote them instead of deriving
            "fund_positions_after": [
                {"fund": t, "value_before_usd": r2(base.get(t, 0.0)), "added_usd": r2(alloc.get(t, 0.0)), "value_after_usd": r2(v),
                 "weight_before_pct": r2(base.get(t, 0.0) / base_total * 100) if base_total else None,
                 "weight_after_pct": r2(v / total * 100), "new_fund": t not in base}
                for t, v in sorted(p.items(), key=lambda kv: -kv[1])],
            "weighted_expense_ratio_pct": ex["weighted_expense_ratio_pct"], "estimated_annual_cost_usd": ex["estimated_annual_cost_usd"],
            "top10_company_share_pct": lt["top_n_share_pct"], "top_companies": lt["top_companies"][:5],
            "non_us_share_pct": geo["non_us_share_pct"], "incremental_company_coverage": new_cos,
            "sector_dollars_added": sector_add, "holdings_dates": lt["holdings_dates"],
        })
    return {"baseline": {"total_usd": sum(base.values()), "top10_company_share_pct": base_lt["top_n_share_pct"],
                         "weighted_expense_ratio_pct": expenses(ref, base)["weighted_expense_ratio_pct"],
                         "estimated_annual_cost_usd": expenses(ref, base)["estimated_annual_cost_usd"],
                         "non_us_share_pct": geography(ref, base)["non_us_share_pct"]},
            "scenarios": out,
            "caveat": "Allocation estimates from dated holdings; not a prediction of returns. Holdings dates differ by fund."}


# ------------------------------------------------------------------- derived arithmetic (Task 6 V2)
CALC_OPERATIONS = ("difference", "percent_change", "ratio", "sum")
CALC_UNITS = ("pct", "usd", "number")
CALC_NOTE = ("Arithmetic only. The inputs are as supplied by the assistant from earlier tool results or documents; a correct "
             "calculation does not verify that the inputs were extracted correctly. Cite each input's source and date.")


def _r6(x: float) -> float:
    return round(x, 6) + 0.0  # + 0.0 turns -0.0 into 0.0


def derive(operation: str, values: list[dict]) -> dict:
    """Deterministic difference, percent change, ratio or sum of labelled values, with their provenance.

    values: [{label, value, unit ('pct' | 'usd' | 'number'), source?, as_of?}]. All units must match.
    - difference: values[0] - values[1]. For 'pct' inputs the result is in percentage points, plus basis points (x 100).
    - percent_change: relative change from values[0] to values[1], (b - a) / |a| x 100, in percent of the starting value.
      For 'pct' inputs the percentage-point difference and basis points are given too, so the two are never confused.
    - ratio: values[0] / values[1] (dimensionless).
    - sum: 2 to 10 values.
    Raises InputError for an unknown operation or unit, the wrong number of values, mixed units, missing or non-finite
    values, empty labels and division by zero. Unknown is never treated as zero."""
    if operation not in CALC_OPERATIONS:
        raise InputError(f"Unknown operation '{operation}'. Use one of {', '.join(CALC_OPERATIONS)}.")
    if not isinstance(values, list) or not 2 <= len(values) <= 10:
        raise InputError("Provide between 2 and 10 values.")
    if operation != "sum" and len(values) != 2:
        raise InputError(f"'{operation}' needs exactly 2 values (got {len(values)}).")
    rows = []
    for v in values:
        label, value, unit = (v.get("label") or "").strip(), v.get("value"), v.get("unit")
        if not label:
            raise InputError("Every value needs a label, e.g. 'SCHD 1-year NAV return'.")
        if unit not in CALC_UNITS:
            raise InputError(f"Unknown unit '{unit}' for '{label}'. Use one of {', '.join(CALC_UNITS)}.")
        if value is None or isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise InputError(f"'{label}' has no valid numeric value; an unknown value cannot be used (it is not zero).")
        row = {"label": label, "value": float(value), "unit": unit}
        row |= {k: v[k] for k in ("source", "as_of") if v.get(k)}  # provenance kept when given; empty fields omitted
        rows.append(row)
    units = {r["unit"] for r in rows}
    if len(units) > 1:
        raise InputError(f"Incompatible units {sorted(units)}: all values must share one unit.")
    unit = rows[0]["unit"]
    a, b = rows[0]["value"], rows[-1]["value"]
    out: dict = {"operation": operation}
    if operation == "difference":
        d = a - b
        out |= {"result": _r6(d), "unit": "percentage_points" if unit == "pct" else unit, "formula": f"{a:g} - {b:g}"}
        if unit == "pct":
            out["basis_points"] = _r6(d * 100)
    elif operation == "percent_change":
        if a == 0:
            raise InputError(f"Percent change from zero is undefined ('{rows[0]['label']}' is 0).")
        out |= {"result": _r6((b - a) / abs(a) * 100), "unit": "percent_of_starting_value", "formula": f"({b:g} - {a:g}) / |{a:g}| x 100"}
        if unit == "pct":
            out |= {"percentage_points": _r6(b - a), "basis_points": _r6((b - a) * 100)}
    elif operation == "ratio":
        if b == 0:
            raise InputError(f"Division by zero: '{rows[1]['label']}' is 0.")
        out |= {"result": _r6(a / b), "unit": "ratio", "formula": f"{a:g} / {b:g}"}
    else:
        out |= {"result": _r6(sum(r["value"] for r in rows)), "unit": unit, "formula": " + ".join(f"{r['value']:g}" for r in rows)}
    out |= {"inputs": rows, "note": CALC_NOTE}
    return out
