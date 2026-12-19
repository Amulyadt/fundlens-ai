"""Validate the FundLens AI reference data and check seed-question readiness.

Usage: python scripts/validate_data.py      (standard library only; Python 3.6+)
Writes data/validation_report.md and exits non-zero if any hard check fails.
"""

import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
TICKERS = ["FXAIX", "VOO", "VTI", "QQQ", "VXUS", "VGT", "SCHD", "BND"]

# Task 1 fictional portfolio (README section 1.4), used as the reference for check 1.
TASK1_PORTFOLIO = [
    ("Principal", "401(k)", "FXAIX", 40000, 52000),
    ("Vanguard", "Roth IRA", "VTI", 20000, 24500),
    ("Vanguard", "Roth IRA", "VXUS", 5000, 5400),
    ("Fidelity", "HSA", "FXAIX", 6000, 7100),
    ("Robinhood", "Brokerage", "QQQ", 8000, 11200),
    ("Robinhood", "Brokerage", "VGT", 5000, 6300),
]

results = []  # (status, check, detail)


def check(ok, name, detail="", soft=False):
    results.append(("PASS" if ok else ("WARN" if soft else "FAIL"), name, detail))
    return ok


def read(name):
    with open(DATA / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def num(v):
    return None if v in ("", None) else float(v)


if not (DATA / "fund_holdings.csv").exists():
    sys.exit("data/fund_holdings.csv not found. Restore it from Git or rebuild it (python scripts/reference_data.py build); "
             "data/sample/ has a synthetic schema sample.")
portfolio = read("portfolio.csv")
# Identifier checks use the local full file (with CUSIP/ISIN/SEDOL/FIGI) when it exists; the committed
# distributable file has no licensed identifiers.
FULL = DATA / "local/fund_holdings_full.csv"
ident = read("local/fund_holdings_full.csv") if FULL.exists() else None
meta = {r["fund_ticker"]: r for r in read("fund_metadata.csv")}
holdings = read("fund_holdings.csv")
sectors = read("fund_sectors.csv")
geography = read("fund_geography.csv")
sources = {r["source_id"]: r for r in read("sources.csv")}
manifest = read("documents/manifest.csv")

# 1. Portfolio matches Task 1 -------------------------------------------------
got = [(r["institution"], r["account_type"], r["fund_ticker"], num(r["invested_capital_usd"]),
        num(r["current_market_value_usd"])) for r in portfolio]
check(sorted(got) == sorted((a, b, c, float(d), float(e)) for a, b, c, d, e in TASK1_PORTFOLIO),
      "1. Portfolio rows match Task 1", f"{len(got)} positions")
inv = sum(r[3] for r in got)
val = sum(r[4] for r in got)
check(inv == 84000 and val == 106500, "1. Portfolio totals match Task 1", f"invested ${inv:,.0f}; value ${val:,.0f}")
check(all(r["currency"] == "USD" for r in portfolio), "1. Portfolio currency is USD")
check(all(r["account_id"].startswith("FICT-") for r in portfolio), "1. Account IDs are fictional placeholders")
check(all(r["snapshot_date"] == "" for r in portfolio), "1. Snapshot date left null (not defined in Task 1)",
      "Task 1 gives no snapshot date; not invented", soft=True)

# 2. Tickers ---------------------------------------------------------------------
check(sorted(meta) == sorted(TICKERS), "2. All eight MVP tickers in fund_metadata.csv", ", ".join(TICKERS))
check({r["fund_ticker"] for r in portfolio} <= set(TICKERS), "2. Portfolio tickers are in the supported universe")
for t in TICKERS:
    has = any(r["fund_ticker"] == t for r in holdings) or any(r["fund_ticker"] == t for r in sectors)
    check(has, f"2. {t} has holdings or breakdown rows", "" if has else "no rows")

# 2b. NAV vs market price returns kept separate ------------------------------------
for t, m in meta.items():
    nav, mkt = m.get("nav_return_1y_pct", ""), m.get("market_return_1y_pct", "")
    if "mutual fund" in m["vehicle"]:
        check(nav != "" and mkt == "", f"2b. {t} (mutual fund) has NAV returns and no market price returns", f"1y NAV {nav}%")
    elif nav or mkt:
        check(nav != "" and mkt != "", f"2b. {t} has separate NAV and market price returns", f"1y NAV {nav}% / market {mkt}%")
    else:
        check(False, f"2b. {t} performance available", "no performance in collected sources", soft=True)

# 3. Percentage units ------------------------------------------------------------
pct_vals = [num(r["weight_pct"]) for r in holdings + sectors + geography if r["weight_pct"] != ""]
check(all(-100 <= v <= 100 for v in pct_vals), "3. All weight_pct values within [-100, 100]", f"{len(pct_vals)} values")
ers = {t: num(m["expense_ratio_pct"]) for t, m in meta.items() if m["expense_ratio_pct"]}
check(all(0 < v < 2 for v in ers.values()), "3. Expense ratios in percent units (0 < x < 2)",
      "; ".join(f"{t} {v}%" for t, v in ers.items()))
for t, m in meta.items():
    if m.get("prospectus_total_expense_pct"):
        check(num(m["prospectus_total_expense_pct"]) == num(m["expense_ratio_pct"]),
              f"3. {t} fact-sheet expense ratio equals summary-prospectus fee table",
              f"{m['expense_ratio_pct']}% vs {m['prospectus_total_expense_pct']}% (prospectus {m['prospectus_date']})")

# 4. Holdings coverage recorded -------------------------------------------------
for t in TICKERS:
    check(meta[t]["holdings_coverage"] in ("full", "top_10_only", "none"), f"4. {t} holdings coverage recorded",
          f"{meta[t]['holdings_coverage']} ({meta[t]['holdings_level'] or 'n/a'} level)")
check(all(r["coverage"] for r in holdings + geography), "4. Every holdings/geography row carries a coverage label")

# 5. Allocation totals -----------------------------------------------------------
groups = defaultdict(list)
for r in sectors:
    groups[(r["fund_ticker"], r["breakdown_type"], "sectors")].append(num(r["weight_pct"]))
for r in geography:
    if r["breakdown_type"] not in ("international_subset", "listing_category"):
        groups[(r["fund_ticker"], r["breakdown_type"], "geography/" + r["coverage"])].append(num(r["weight_pct"]))
for (t, btype, kind), vals in sorted(groups.items()):
    s = sum(vals)
    decimals = max(len(str(v).split(".")[1]) if "." in str(v) else 0 for v in vals)
    tol = 0.05 * len(vals) if decimals <= 1 else (0.005 * len(vals) if decimals == 2 else 0.01)
    if "top_10" in kind:
        check(s <= 100 + tol, f"5. {t} {btype} (top 10 only) sums to <= 100", f"sum {s:.2f}% (partial; remainder unknown)")
    else:
        check(abs(s - 100) <= max(tol, 0.01), f"5. {t} {btype} sums to 100 within rounding", f"sum {s:.4f}% (tolerance ±{max(tol, 0.01):.2f})")
lc = [num(r["weight_pct"]) for r in geography if r["breakdown_type"] == "listing_category"]
if lc:
    cash = sum(num(r["weight_pct"]) for r in holdings if r["fund_ticker"] == "FXAIX" and r["provider_category"] == "Cash and Other Securities")
    check(abs(sum(lc) + cash - 100) <= 0.05, "5. FXAIX listing categories + cash/other sum to 100 within rounding",
          f"equity categories {sum(lc):.3f}% + cash and other {cash:.3f}% = {sum(lc) + cash:.3f}%")


def eff_weight(r):
    """Reported weight; for rows reported '<0.01%', the market-value share of listed positions (approximation)."""
    if r["weight_pct"] != "":
        return num(r["weight_pct"])
    if r["mv_share_of_listed_pct"] != "":
        return num(r["mv_share_of_listed_pct"])
    return None


for t in TICKERS:
    rows = [r for r in holdings if r["fund_ticker"] == t]
    if meta[t]["holdings_coverage"] != "full":
        rep = num(meta[t]["top10_weight_pct"]) if meta[t]["top10_weight_pct"] else None
        if rows:
            s = sum(num(r["weight_pct"]) for r in rows)
            check(rep is not None and abs(s - rep) <= 0.05 * len(rows), f"5. {t} top-10 weights reconcile with reported top-10 total",
                  f"sum {s:.2f}% vs reported {rep}%")
        continue
    reported = [num(r["weight_pct"]) for r in rows if r["weight_pct"] != ""]
    nulls = [r for r in rows if r["weight_pct"] == "" and r["weight_reported"].startswith("<")]
    if not nulls:
        check(abs(sum(reported) - 100) <= 0.05, f"5. {t} full holdings weights sum to 100%",
              f"sum {sum(reported):.4f}% across {len(reported)} rows (tolerance ±0.05)")
    else:
        mvs = [num(r["mv_share_of_listed_pct"]) for r in rows if r["mv_share_of_listed_pct"] != ""]
        check(sum(reported) <= 100.05 and abs(sum(mvs) - 100) <= 0.001,
              f"5. {t} full holdings: reported weights <= 100% and market-value shares sum to 100%",
              f"reported {sum(reported):.2f}% over {len(reported)} rows + {len(nulls)} rows reported '<0.01%' (null); "
              f"MV share {sum(mvs):.4f}% over {len(mvs)} rows; effective weights total {sum(eff_weight(r) or 0 for r in rows):.2f}%")
    # weight derived from market value vs reported (Vanguard: denominator = listed positions, not net assets)
    big = [r for r in rows if r["mv_share_of_listed_pct"] != "" and r["weight_pct"] != "" and num(r["weight_pct"]) >= 1]
    if big:
        rel = max(abs(num(r["mv_share_of_listed_pct"]) - num(r["weight_pct"])) / num(r["weight_pct"]) for r in big)
        check(rel <= 0.02, f"5. {t} market-value shares agree with reported weights (rows >= 1%)",
              f"max relative difference {rel * 100:.2f}% over {len(big)} rows (MV share uses listed positions as denominator)")
    # FXAIX: weight vs market value / implied net assets
    if t == "FXAIX":
        tot = sum(num(r["market_value_usd"]) for r in rows)
        rel = max(abs(num(r["market_value_usd"]) / tot * 100 - num(r["weight_pct"])) for r in rows if num(r["weight_pct"]) >= 1)
        check(rel <= 0.01, "5. FXAIX reported weights agree with market value / listed total", f"max absolute difference {rel:.4f} pp")
    # top-10 reference from older fact sheet / review (issuer level, different date): informational
    if meta[t]["top10_weight_pct"] and t not in ("SCHD",):
        iss = defaultdict(float)
        for r in rows:
            if r["asset_class"] == "equity" and eff_weight(r) is not None:
                iss[r["issuer_key"]] += eff_weight(r)
        s = sum(sorted(iss.values(), reverse=True)[:10])
        rep = num(meta[t]["top10_weight_pct"])
        check(abs(s - rep) <= 3, f"5. {t} largest-10 issuers from full holdings close to published top-10 total",
              f"{s:.2f}% ({meta[t]['holdings_as_of']}) vs {rep}% ({meta[t]['top10_as_of']}); different dates, not expected to match exactly",
              soft=True)

# 5b. PDF / file extraction accuracy (recomputed here from fund_holdings.csv where possible) --------
for c in read("extraction_checks.csv"):
    doc, ext, tol = c["document_value"], c["extracted_value"], c["tolerance"]
    if c["check"].startswith("category '") and c["fund_ticker"] == "FXAIX":
        cat = c["check"].split("'")[1]
        got = [r for r in holdings if r["fund_ticker"] == "FXAIX" and r["provider_category"] == cat]
        ext = sum(num(r["market_value_usd"] if "market value" in c["check"] else r["weight_pct"]) for r in got)
    elif c["check"].startswith("top ten market value"):
        ext = sum(sorted((num(r["market_value_usd"]) for r in holdings if r["fund_ticker"] == "FXAIX"), reverse=True)[:10])
    if tol == "":
        check(True, f"5b. {c['fund_ticker']} {c['check']}", f"{ext} ({c['notes']})")
    elif re.fullmatch(r"-?[\d.]+", str(doc)) and re.fullmatch(r"-?[\d.]+", str(ext)):
        check(abs(float(doc) - float(ext)) <= float(tol), f"5b. {c['fund_ticker']} {c['check']} matches document",
              f"document {float(doc):,.3f} vs extracted {float(ext):,.3f} (tolerance {tol}); {c['notes']}")
    else:
        check(str(doc) == str(ext), f"5b. {c['fund_ticker']} {c['check']} matches", f"{doc} vs {ext}; {c['notes']}")

# 6. Duplicates, identifiers, share classes and asset classes -----------------------
keys = [(r["fund_ticker"], r["security_key"], r["security_ticker"], r["holding_name"], r["market_value_usd"], r["weight_pct"])
        for r in holdings]
ID_COLS = {"cusip", "isin", "sedol", "figi"}
check(not (ID_COLS & set(holdings[0])), "6. Distributable fund_holdings.csv has no licensed identifier columns",
      ", ".join(sorted(set(holdings[0]))[:0]) or "CUSIP, ISIN, SEDOL, FIGI removed; SEDOL-based keys hashed")
if ident is None:
    check(False, "6. Identifier checks (SEDOL uniqueness, ticker vs SEDOL/CUSIP)", "skipped: data/local/fund_holdings_full.csv "
          "not present (built locally from provider files)", soft=True)
else:
    check(len(ident) == len(holdings) and all(a["fund_ticker"] == b["fund_ticker"] and a["holding_name"] == b["holding_name"]
                                              for a, b in zip(ident, holdings)),
          "6. Local full holdings and distributable holdings have identical rows", f"{len(ident)} rows")
check(len(keys) == len(set(keys)), "6. No duplicate holding rows", f"{len(keys)} rows")
for t in TICKERS:
    rows = [r for r in (ident or []) if r["fund_ticker"] == t]
    sed = [r["sedol"] for r in rows if r["sedol"]]
    if sed:
        check(len(sed) == len(set(sed)), f"6. {t} SEDOLs unique", f"{len(sed)} SEDOLs; {sum(not r['sedol'] for r in rows)} rows without SEDOL")
    if t != "VXUS":
        tick = [r["security_ticker"] for r in holdings if r["fund_ticker"] == t and r["security_ticker"] and r["asset_class"] == "equity"]
        if tick:
            check(len(tick) == len(set(tick)), f"6. {t} equity tickers unique", f"{len(tick)} tickers")
levels = defaultdict(set)
for r in holdings:
    levels[r["fund_ticker"]].add(r["holding_level"])
check(all(len(v) == 1 for v in levels.values()), "6. Each fund uses a single holding level (security or issuer)",
      "; ".join(f"{t}: {','.join(v)}" for t, v in sorted(levels.items())))
check({r["asset_class"] for r in holdings} <= {"equity", "bond", "cash", "derivative", "derivative_offset", "other"},
      "6. Asset classes from the allowed set", ", ".join(sorted({r["asset_class"] for r in holdings})))
for t in TICKERS:
    alpha = [r for r in holdings if r["fund_ticker"] == t and r["security_ticker"] in ("GOOGL", "GOOG")]
    if alpha:
        check(len(alpha) == 2 and len({r["issuer_key"] for r in alpha}) == 1,
              f"6. {t} Alphabet Class A and C kept as separate securities sharing one issuer_key",
              " + ".join(f"{r['security_ticker']} {r['weight_pct']}%" for r in alpha) + f" -> {alpha[0]['issuer_key']}")
# identifier bridges: is the ticker a reliable cross-provider key?
by = defaultdict(dict)
for r in (ident or []):
    if r["asset_class"] == "equity" and r["security_key"].startswith("TICKER:"):
        by[r["fund_ticker"]][r["security_key"]] = r
for a, b, field in ([("FXAIX", "VOO", "sedol"), ("FXAIX", "VTI", "sedol"), ("FXAIX", "VGT", "sedol"), ("FXAIX", "QQQ", "cusip")]
                    if ident else []):
    common = [k for k in by[a] if k in by[b] and by[a][k][field] and by[b][k][field]]
    agree = sum(by[a][k][field] == by[b][k][field] for k in common)
    bad = [k for k in common if by[a][k][field] != by[b][k][field]]
    check(common and agree == len(common), f"6. Ticker key confirmed by {field.upper()}: {a} vs {b}",
          f"{agree}/{len(common)} shared tickers have the same {field.upper()}" + (f"; differ: {bad[:5]}" if bad else ""))
mixed_keys = defaultdict(set)
for r in holdings:
    if r["asset_class"] == "equity" and r["security_key"]:
        mixed_keys[r["security_key"]].add(r["issuer_key"])
check(all(len(v) == 1 for v in mixed_keys.values()), "6. Each security_key maps to one issuer_key across funds",
      f"{len(mixed_keys)} security keys; {sum(r['asset_class'] == 'equity' and not r['security_key'] for r in holdings)} equity rows "
      "without ticker or SEDOL keep a name-based issuer_key only")
neg = [r for r in holdings if r["weight_pct"] and num(r["weight_pct"]) < 0]
check(all(r["asset_class"] == "derivative_offset" for r in neg), "6. Negative weights are only derivative offsets",
      f"{len(neg)} row(s): " + "; ".join(r["holding_name"] for r in neg))
check(all(r["asset_class"] == "fixed_income" for r in sectors if r["fund_ticker"] == "BND")
      and not any(r["fund_ticker"] == "BND" for r in holdings),
      "6. BND has bond-only breakdowns and no equity company rows")

# 6b. Dates, taxonomies and geography conventions ---------------------------------------
for t in TICKERS:
    if meta[t]["holdings_as_of"]:
        check("," not in meta[t]["holdings_as_of"], f"6b. {t} holdings share one effective date", meta[t]["holdings_as_of"])
dates = {t: meta[t]["holdings_as_of"] for t in TICKERS if meta[t]["holdings_as_of"]}
check(len(set(dates.values())) == 1, "6b. Holdings dates synchronized across funds",
      "not synchronized: " + "; ".join(f"{t} {d}" for t, d in dates.items()) + ". Answers must state each date.", soft=True)
for t in TICKERS:
    sch = defaultdict(set)
    for r in sectors:
        if r["fund_ticker"] == t:
            sch[r["breakdown_type"]].add(r["classification_scheme"])
    if sch:
        check(all(len(v) == 1 for v in sch.values()), f"6b. {t} one classification scheme per breakdown",
              "; ".join(f"{b}: {', '.join(sorted(v))}" for b, v in sch.items()))
schemes = sorted({r["classification_scheme"] for r in sectors if r["asset_class"] == "equity"})
check(False, "6b. Equity sector schemes differ across funds (no cross-fund sector sums without a mapping)", "; ".join(schemes), soft=True)
vg_icb = [r for r in holdings if r["sub_industry_scheme"].find("unverified") >= 0]
if vg_icb:
    check(False, "6b. VTI/VXUS sub-industry scheme unverified", f"{len({r['fund_ticker'] for r in vg_icb})} funds: footnote cites ICB "
          "but values look like GICS sub-industries; not used for sector totals", soft=True)
dev = {r["security_key"] for r in holdings if r["fund_ticker"] == "FXAIX" and r["provider_category"] == "Developed Markets"}
voo_c = {r["security_key"]: r["country"] for r in holdings if r["fund_ticker"] == "VOO" and r["security_key"] in dev}
check(False, "6b. Country conventions differ by provider", "securities in FXAIX 'Developed Markets' carry Vanguard COUNTRY "
      + ", ".join(f"{k.split(':')[1]}={v}" for k, v in sorted(voo_c.items())) + "; Schwab uses ISO country (e.g., IE), Invesco its own country "
      "breakdown. Non-US totals across funds mix conventions.", soft=True)
for t in ["VOO", "VTI", "VGT", "VXUS"]:
    g = [r for r in geography if r["fund_ticker"] == t]
    eq_mv = defaultdict(float)
    for r in holdings:
        if r["fund_ticker"] == t and r["asset_class"] == "equity" and r["market_value_usd"] != "":
            eq_mv[r["country"] or "(not reported)"] += num(r["market_value_usd"])
    tot = sum(eq_mv.values())
    diff = max(abs(num(x["weight_pct"]) - eq_mv[x["region_or_country"]] / tot * 100) for x in g) if g and tot else None
    check(diff is not None and diff < 1e-4, f"6b. {t} country allocation reproduces from holdings market values",
          f"{len(g)} countries; max difference {diff}")

# 6c. Reproducibility (scripts/test_ingestion.py) -----------------------------------------
tests_path = DATA / "ingestion_test_results.csv"
if tests_path.exists():
    for r in read("ingestion_test_results.csv"):
        check(r["status"] == "PASS", f"6c. Ingestion test: {r['test']}", r["detail"])
else:
    check(False, "6c. Ingestion tests run", "data/ingestion_test_results.csv missing: run scripts/test_ingestion.py", soft=True)

# 7. Sources --------------------------------------------------------------------
used = {r["source_id"] for r in holdings + sectors + geography}
used |= {m[k] for m in meta.values() for k in ("expense_ratio_source_id", "performance_source_id", "prospectus_source_id") if m.get(k)}
check(used <= set(sources), "7. Every source_id used in data files exists in sources.csv", f"{len(used)} sources used")
for sid in sorted(used):
    s = sources[sid]
    check(bool(s["url"]) and bool(s["retrieval_date"]), f"7. {sid} has URL and retrieval date", s["retrieval_date"])
    if not (s["data_effective_date"] or s["document_date"]):
        check(False, f"7. {sid} has an effective or document date", "no date published by source; retrieval date only", soft=True)
import hashlib
for sid, s in sources.items():
    if s["acquisition_method"] == "manual_download":
        p = ROOT / s["local_path"]
        ok = p.exists() and hashlib.sha256(p.read_bytes()).hexdigest() == s["sha256"]
        check(ok, f"7. Manual input {sid} present and matches recorded checksum", s["local_path"])
        check(bool(s["origin_site"]) and bool(s["original_filename"]), f"7. Manual input {sid} has origin site and original filename",
              f"{s['origin_site']} / {s['original_filename']}")
        if s["provenance_gaps"]:
            check(False, f"7. Manual input {sid} provenance gaps flagged", s["provenance_gaps"], soft=True)
for r in manifest:
    if r["local_path"]:
        check((ROOT / r["local_path"]).exists() and bool(r["sha256"]), f"7. Document {r['doc_id']} present with checksum",
              f"{r['pages']} pages, published {r['publication_date']}")

# 8. Missing data -----------------------------------------------------------------
missing = {}
for t, m in meta.items():
    fields = [k for k in ("expense_ratio_pct", "nav_return_1y_pct", "benchmark", "holdings_count") if not m[k]]
    if m["holdings_coverage"] != "full":
        fields.append(f"holdings={m['holdings_coverage']}")
    if m["geography_coverage"] in ("none", "top_10_countries_only"):
        fields.append(f"geography={m['geography_coverage']}")
    if not m.get("expense_ratio_as_of") and m["expense_ratio_pct"]:
        fields.append("expense_ratio_as_of")
    missing[t] = fields
    check(not fields, f"8. {t} missing fields identified", ", ".join(fields) or "none", soft=True)

# 9. No private data or credentials ----------------------------------------------
# Credential patterns need a key=value / key: value form, so company names such as "Victoria's Secret" do not match.
pat = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+|\b\d{3}-\d{2}-\d{4}\b|(?:api[_-]?key|password|secret|token)\s*[:=]", re.I)
hits = []
for p in list(DATA.glob("*.csv")) + [DATA / "documents/manifest.csv"] + sorted((DATA / "knowledge").glob("*.md")):
    for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        if pat.search(line):
            hits.append(f"{p.name}:{i}")
check(not hits, "9. No emails, SSNs, keys or passwords in data CSVs", ", ".join(hits) or "none found")

# Seed-question numbers -----------------------------------------------------------
pos = defaultdict(float)
plat = defaultdict(float)
for r in portfolio:
    pos[r["fund_ticker"]] += num(r["current_market_value_usd"])
    plat[r["institution"]] += num(r["current_market_value_usd"])
seed = []
seed.append(("Q1", "Total invested $84,000", inv == 84000, f"${inv:,.0f}"))
seed.append(("Q2", "Value $106,500; growth $22,500 (+26.8%)", val == 106500 and round((val - inv) / inv * 100, 1) == 26.8,
             f"${val:,.0f}; ${val - inv:,.0f} ({(val - inv) / inv * 100:.2f}%)"))
exp3 = {"Principal": 52000, "Vanguard": 29900, "Robinhood": 17500, "Fidelity": 7100}
seed.append(("Q3", "Platform balances", dict(plat) == exp3, "; ".join(f"{k} ${v:,.0f}" for k, v in sorted(plat.items()))))
seed.append(("Q4", "FXAIX $59,100 = 55.5%", pos["FXAIX"] == 59100 and round(pos["FXAIX"] / val * 100, 1) == 55.5,
             f"${pos['FXAIX']:,.0f} = {pos['FXAIX'] / val * 100:.2f}%"))
cost = {t: pos[t] * ers[t] / 100 for t in pos if t in ers}
seed.append(("Q7", "Dollar-weighted expense ratio and annual cost (from dataset)", set(cost) == set(pos),
             "annual ${:,.2f}; weighted ER {:.4f}%".format(sum(cost.values()), sum(cost.values()) / val * 100)
             + " [" + "; ".join(f"{t} {ers[t]}% -> ${c:,.2f}" for t, c in sorted(cost.items())) + "]"))
seed.append(("Q13", "Split: VXUS $7,900 (7.1%), BND $2,500 (2.2%) of $111,500",
             round(7900 / 111500 * 100, 1) == 7.1 and round(2500 / 111500 * 100, 1) == 2.2,
             f"VXUS {7900 / 111500 * 100:.2f}%; BND {2500 / 111500 * 100:.2f}%"))
seed.append(("Q22", "Supported fund total $106,500", val == 106500, f"${val:,.0f}"))

# Seed reference values (Q5, Q6, Q8, Q10, Q11, Q12, Q21, S1) ---------------------------------
# Look-through uses each fund's own holdings file at its own date (see 6b): FXAIX 2026-10-30, Vanguard 2026-11-30,
# QQQ and SCHD 2026-12-17. Companies are combined by issuer_key (share classes together; see 6 for the identifier checks).
# Weights: reported % of fund; for Vanguard rows reported '<0.01%', the market-value share of listed positions.
full = {t for t in TICKERS if meta[t]["holdings_coverage"] == "full"}
eq_rows = defaultdict(list)
for r in holdings:
    if r["asset_class"] == "equity" and eff_weight(r) is not None:
        eq_rows[r["fund_ticker"]].append(r)


def lookthrough(positions):
    exp = defaultdict(float)
    for t, v in positions.items():
        for r in eq_rows.get(t, []):
            exp[r["issuer_key"]] += v * eff_weight(r) / 100
    return sorted(exp.items(), key=lambda kv: (-kv[1], kv[0]))


def non_us_pct(t):
    """Non-US equity as % of fund, by the provider's own convention; None when unknown."""
    if t in ("VOO", "VTI", "VGT", "VXUS"):
        return sum(eff_weight(r) for r in eq_rows[t] if r["country"] != "US")
    if t == "FXAIX":
        return sum(num(g["weight_pct"]) for g in geography if g["fund_ticker"] == t and g["region_or_country"] == "Developed Markets"
                   and g["breakdown_type"] == "listing_category")
    if t in ("QQQ", "SCHD"):
        return sum(num(g["weight_pct"]) for g in geography if g["fund_ticker"] == t and g["region_or_country"] not in ("US", "United States"))
    return None


def scenario(add):
    p = dict(pos)
    for t, amt in add.items():
        p[t] = p.get(t, 0) + amt
    total = sum(p.values())
    cost = sum(v * ers[t] / 100 for t, v in p.items())
    lt = lookthrough(p)
    nonus = {t: v * non_us_pct(t) / 100 for t, v in p.items() if non_us_pct(t) is not None}
    return dict(total=total, cost=cost, er=cost / total * 100, top=lt[:10], top_share=sum(v for _, v in lt[:10]) / total * 100,
                vxus_share=p.get("VXUS", 0) / total * 100, non_us=sum(nonus.values()), non_us_share=sum(nonus.values()) / total * 100,
                non_us_by_fund=nonus, equity_covered=sum(v for _, v in lt) / total * 100, weights={t: v / total * 100 for t, v in p.items()})


base = scenario({})
scen = {"Baseline (no new money)": base,
        "+$5,000 VXUS": scenario({"VXUS": 5000}),
        "+$5,000 VTI": scenario({"VTI": 5000}),
        "+$5,000 VOO": scenario({"VOO": 5000}),
        "+$5,000 SCHD": scenario({"SCHD": 5000})}

# Q5: pairwise overlap = sum over shared issuers of min(weight in A, weight in B)
held = ["FXAIX", "VTI", "QQQ", "VGT", "VXUS"]
iss_w = {t: defaultdict(float) for t in TICKERS}
for t, rows in eq_rows.items():
    for r in rows:
        iss_w[t][r["issuer_key"]] += eff_weight(r)
pairs = []
for i, a in enumerate(held):
    for b in held[i + 1:]:
        shared = set(iss_w[a]) & set(iss_w[b])
        ov = sum(min(iss_w[a][k], iss_w[b][k]) for k in shared)
        top = sorted(shared, key=lambda k: -min(iss_w[a][k], iss_w[b][k]))[:3]
        pairs.append((a, b, ov, len(shared), top))
pairs.sort(key=lambda x: -x[2])

# Q11: VOO vs VTI relative to FXAIX (different dates: FXAIX 2026-10-30, Vanguard 2026-11-30)
fx_keys = set(iss_w["FXAIX"])
voo_new = {k: w for k, w in iss_w["VOO"].items() if k not in fx_keys}
vti_new = {k: w for k, w in iss_w["VTI"].items() if k not in fx_keys and k not in set(iss_w["VOO"])}
vti_not_in_voo = sum(w for k, w in iss_w["VTI"].items() if k not in set(iss_w["VOO"]))

# S1 / Q21: NVIDIA
nv_key = next((r["issuer_key"] for r in holdings if r["security_ticker"] == "NVDA"), "NVIDIA")
nv = {t: (pos[t], iss_w[t].get(nv_key)) for t in pos}
nv_ind = sum(v * w / 100 for v, w in nv.values() if w)
direct = 4500

seed.append(("Q5", "Heavy overlap FXAIX/VTI/QQQ/VGT; VXUS very little", pairs[-1][0] == "VXUS" or pairs[-1][1] == "VXUS",
             "; ".join(f"{a}-{b} {ov:.1f}%" for a, b, ov, _, _ in pairs)))
seed.append(("Q6", "Top-10 company look-through (full holdings, mixed dates)", len(base["top"]) == 10,
             "; ".join(f"{k} ${v:,.0f}" for k, v in base["top"][:5]) + f"; top 10 = {base['top_share']:.2f}%"))
seed.append(("Q8", "~5.1% via VXUS plus non-US inside other funds", round(pos["VXUS"] / val * 100, 1) == 5.1,
             f"VXUS {pos['VXUS'] / val * 100:.2f}%; non-US equity look-through {base['non_us_share']:.2f}% (${base['non_us']:,.0f}; mixed provider conventions)"))
seed.append(("Q10 (VXUS)", "VXUS +$5,000 -> ~9.3% of $111,500", round((pos["VXUS"] + 5000) / (val + 5000) * 100, 1) == 9.3,
             f"{(pos['VXUS'] + 5000) / (val + 5000) * 100:.3f}%"))
seed.append(("Q11", "VOO adds almost no new companies vs FXAIX; VTI adds small/mid caps; ER difference",
             len(voo_new) <= 5 and ers["VOO"] - ers["VTI"] == 0,
             f"VOO issuers not in FXAIX: {len(voo_new)} ({sum(voo_new.values()):.2f}% of VOO); VTI issuers not in FXAIX or VOO: "
             f"{len(vti_new)} ({sum(vti_new.values()):.2f}% of VTI); ER VOO {ers['VOO']}% vs VTI {ers['VTI']}%"))
schd_rows = [r for r in holdings if r["fund_ticker"] == "SCHD" and r["asset_class"] == "equity"]
known_keys = {k for k, _ in lookthrough(pos)}
schd_overlap = [r for r in schd_rows if r["issuer_key"] in known_keys]
schd_sector_dollars = [(r["category"], 5000 * num(r["weight_pct"]) / 100) for r in sectors if r["fund_ticker"] == "SCHD"]
check(abs(sum(v for _, v in schd_sector_dollars) - 5000) <= 5, "10. SCHD +$5,000 sector allocation sums to $5,000",
      f"${sum(v for _, v in schd_sector_dollars):,.2f}")
seed.append(("Q10 (SCHD)", "SCHD scenario computable", bool(schd_rows) and "SCHD" in ers,
             f"SCHD 4.48% of $111,500; ER {ers.get('SCHD')}%; {len(schd_overlap)}/{len(schd_rows)} SCHD issuers already held"))
seed.append(("Q12", "SCHD scenario: concentration and sector change", bool(schd_rows) and bool(schd_sector_dollars),
             f"top-10 company share {base['top_share']:.2f}% -> {scen['+$5,000 SCHD']['top_share']:.2f}%"))
seed.append(("S1 / Q21", "NVIDIA direct $4,500 + indirect via funds", nv_ind > 0,
             f"indirect ${nv_ind:,.2f}; total ${nv_ind + direct:,.2f} = {(nv_ind + direct) / (val + direct) * 100:.2f}% of ${val + direct:,.0f}"))

# Report ----------------------------------------------------------------------------
fails = [r for r in results if r[0] == "FAIL"]
out = ["# Data validation report", "",
       "Generated by `scripts/validate_data.py`. PASS = check met; WARN = known, documented gap; FAIL = must be fixed.", "",
       f"**Summary:** {sum(r[0] == 'PASS' for r in results)} pass, {sum(r[0] == 'WARN' for r in results)} warn, {len(fails)} fail.", "",
       "| Status | Check | Detail |", "|---|---|---|"]
out += [f"| {s} | {c} | {d.replace('|', '/')} |" for s, c, d in results]
out += ["", "## Seed-question numeric checks", "", "| Seed | Expected (Task 1) | Matches | Computed from data |", "|---|---|---|---|"]
out += [f"| {q} | {e} | {'yes' if ok else 'NO'} | {d} |" for q, e, ok, d in seed]
dl = "; ".join(f"{t} {meta[t]['holdings_as_of']}" for t in held)
out += ["", "## Seed reference values (Q5, Q6, Q8, Q10, Q11, Q12, Q21, S1)", "",
        f"Computed from **full holdings for every held fund**, but the holdings files have **different dates** ({dl}; SCHD "
        f"{meta['SCHD']['holdings_as_of']}). This is not a synchronized snapshot; answers must state the dates. Companies are combined by "
        "`issuer_key` (Alphabet Class A + C together). Weights are reported % of fund; for Vanguard rows reported as '<0.01%' "
        "the market-value share of listed positions is used. Expense ratios are as of 2026-09-30 (fact sheets / quarterly review).", "",
        "| Scenario | Total | Est. annual expenses | Weighted ER | VXUS share | Non-US equity look-through | Top-10 company share | Equity look-through covered |",
        "|---|---|---|---|---|---|---|---|"]
out += [f"| {k} | ${s['total']:,.0f} | ${s['cost']:,.2f} | {s['er']:.4f}% | {s['vxus_share']:.2f}% | {s['non_us_share']:.2f}% | "
        f"{s['top_share']:.2f}% | {s['equity_covered']:.2f}% |" for k, s in scen.items()]
out += ["", "Non-US equity look-through uses each provider's own convention, which **differ** (see 6b): Vanguard COUNTRY "
        "(Linde and Aon are coded US), FXAIX listing category 'Developed Markets' (2026-10-30), Invesco's country breakdown "
        "(2026-11-30) and Schwab's ISO country (2026-12-17). Treat the total as indicative.", "",
        "| Fund | Non-US % of fund | Baseline dollars | Convention |", "|---|---|---|---|"]
conv = {"FXAIX": "Fidelity listing category", "QQQ": "Invesco country breakdown", "SCHD": "Schwab ISO country",
        "VOO": "Vanguard COUNTRY", "VTI": "Vanguard COUNTRY", "VGT": "Vanguard COUNTRY", "VXUS": "Vanguard COUNTRY"}
out += [f"| {t} | {non_us_pct(t):.3f}% | ${base['non_us_by_fund'].get(t, 0):,.2f} | {conv[t]} |" for t in held + ["SCHD"]]
out += ["", "**Q5: pairwise overlap** (sum over shared issuers of the smaller of the two weights)", "",
        "| Pair | Weight overlap | Shared issuers | Largest shared |", "|---|---|---|---|"]
out += [f"| {a} / {b} | {ov:.2f}% | {n} | {', '.join(top)} |" for a, b, ov, n, top in pairs]
for k in ["Baseline (no new money)", "+$5,000 SCHD"]:
    out += ["", f"**Top 10 look-through companies, {k}**", "", "| Company (issuer_key) | Exposure | % of total |", "|---|---|---|"]
    out += [f"| {c} | ${v:,.2f} | {v / scen[k]['total'] * 100:.2f}% |" for c, v in scen[k]["top"]]
out += ["", "**Q11: VOO vs VTI** (relative to FXAIX's 2026-10-30 listing; Vanguard files 2026-11-30)", "",
        f"- VOO issuers not in FXAIX: {len(voo_new)} ({sum(voo_new.values()):.2f}% of VOO): "
        + (", ".join(sorted(voo_new)) or "none") + ". Index changes between the two dates can explain differences.",
        f"- VTI issuers not in FXAIX or VOO: {len(vti_new)} ({sum(vti_new.values()):.2f}% of VTI); VTI weight outside VOO's issuers: {vti_not_in_voo:.2f}%.",
        f"- Expense ratios: VOO {ers['VOO']}%, VTI {ers['VTI']}% (difference {ers['VOO'] - ers['VTI']:.2f} pp).",
        f"- +$5,000 VOO: top-10 company share {scen['+$5,000 VOO']['top_share']:.2f}%; +$5,000 VTI: {scen['+$5,000 VTI']['top_share']:.2f}% "
        f"(baseline {base['top_share']:.2f}%)."]
out += ["", "**S1 / Q21: NVIDIA**", "", "| Fund | Value | NVDA weight | Exposure | Holdings date |", "|---|---|---|---|---|"]
out += [f"| {t} | ${v:,.0f} | {w:.4f}% | ${v * w / 100:,.2f} | {meta[t]['holdings_as_of']} |" if w is not None else
        f"| {t} | ${v:,.0f} | not held per file | $0.00 (full holdings: not listed) | {meta[t]['holdings_as_of']} |"
        for t, (v, w) in sorted(nv.items())]
out += [f"| **Indirect total** | | | **${nv_ind:,.2f}** | |", f"| Direct NVDA shares (Task 1) | | | ${direct:,.2f} | |",
        f"| **Combined** | | | **${nv_ind + direct:,.2f}** = {(nv_ind + direct) / (val + direct) * 100:.2f}% of ${val + direct:,.0f} | |"]
out += ["", "**+$5,000 SCHD: dollars added by GICS sector (SCHD fact sheet, 2026-09-30)**", "", "| Sector | Added |", "|---|---|"]
out += [f"| {c} | ${v:,.2f} |" for c, v in schd_sector_dollars]
out += ["", f"**SCHD incremental coverage:** {len(schd_rows)} equity securities; {len(schd_overlap)} match an issuer already held "
        f"through the current funds (full holdings, mixed dates); {len(schd_rows) - len(schd_overlap)} are not in any current fund's file: "
        + ", ".join(sorted(r["security_ticker"] for r in schd_rows if r["issuer_key"] not in known_keys)) + "."]
(DATA / "validation_report.md").write_text("\n".join(out) + "\n", encoding="utf-8")
for s, c, d in results:
    if s != "PASS":
        print(f"{s}: {c} -- {d}")
for q, e, ok, d in seed:
    print(f"{q}: {'OK ' if ok else 'MISMATCH'} {d}")
print(f"\n{len(results)} checks: {len(results) - len(fails)} pass/warn, {len(fails)} fail. Report: data/validation_report.md")
sys.exit(1 if fails else 0)
