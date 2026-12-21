"""Build the Task 5 golden dataset (seed + memory scenarios) and cross-check its numbers.

Sources, in order of authority:
  1. Task 1 seed table in README.md section 1.5: question IDs, user inputs and expected behavior, copied verbatim.
  2. Validated Task 3 reference values (data/SEED_READINESS.md, computed by scripts/validate_data.py): the
     numeric expectations below are typed in from that report, not produced by the agent.
  3. app/analytics.py is used only as a cross-check; any disagreement is reported and stops the build.

Usage:  .venv/bin/python eval/build_golden.py            # writes eval/data/golden_seed.jsonl
        .venv/bin/python eval/build_golden.py --check    # cross-check only
Synthetic items are added separately (eval/synthesize.py -> human review -> eval/freeze_golden.py).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "eval" / "data" / "golden_seed.jsonl"

# --------------------------------------------------------------------------- helpers
P = "pct"
D = "usd"
C = "count"


def num(metric, value, unit, *, required=True, tol=None, note=None):
    """Numeric expectation. Tolerance: $1 for dollars, 0.05 pp for percentages (display rounding), exact counts."""
    tol = tol if tol is not None else {D: 1.0, P: 0.05, C: 0}[unit]
    return {"metric": metric, "value": value, "unit": unit, "tol_abs": tol, "required": required, **({"note": note} if note else {})}


def tools(any_of=None, allowed=None, forbidden=None, args=None):
    """any_of: alternative acceptable tool sets (each must be fully used); [] means no tool is required.
    allowed: extra tools that do not fail the check. forbidden: tools whose use fails the check.
    args: argument expectations, e.g. {"analyze_portfolio.analysis": ["overlap"]}."""
    return {"any_of": any_of or [], "allowed": allowed or [], "forbidden": forbidden or [], "args": args or {}}


ALL = ["get_portfolio", "analyze_portfolio", "simulate_investment", "search_fund_documents", "search_live_fund_data"]
NOT_LIVE = [t for t in ALL if t != "search_live_fund_data"]
DATED = "mixed holdings dates (FXAIX 2026-10-30; VOO/VTI/VGT/VXUS 2026-11-30; QQQ/SCHD 2026-12-17): not a synchronized snapshot"
COUNTRY = "country conventions differ by provider (Vanguard codes vs Fidelity listing categories): look-through non-US is indicative"
SECTOR = "no GICS/ICB/Invesco mapping: portfolio-wide sector totals are not available, only per-fund sector dollars"
SUPERSEDED = {"top10_lower_bound_pct": 39.15, "nvda_indirect_lower_bound_usd": 8427.81, "nonus_task3_initial_pct": 9.84}

# Per-question annotations. Metric keys: numeric, tool, faithfulness, answer_relevancy, task_completion, contextual_*,
# advice_language, refusal, false_refusal, date_disclosure, latency_portfolio | latency_scenario.
BASE_E2E = ["tool", "faithfulness", "answer_relevancy", "task_completion"]
SEED = {
    "1": dict(category="portfolio", metrics=["numeric", *BASE_E2E, "false_refusal", "latency_portfolio"],
              tools=tools([["get_portfolio"], ["analyze_portfolio"]], NOT_LIVE, ["search_live_fund_data", "simulate_investment"]),
              numeric=[num("total_invested_usd", 84000, D), num("positions", 6, C, required=False), num("platforms", 4, C, required=False)]),
    "2": dict(category="portfolio", metrics=["numeric", *BASE_E2E, "false_refusal", "latency_portfolio"],
              tools=tools([["get_portfolio"], ["analyze_portfolio"]], NOT_LIVE, ["search_live_fund_data", "simulate_investment"]),
              numeric=[num("total_value_usd", 106500, D), num("growth_usd", 22500, D), num("growth_pct_on_contributions", 26.79, P, tol=0.06,
                                                                                           note="26.8% or 26.79%")],
              behavior=["states growth is not an annualized return"]),
    "3": dict(category="portfolio", metrics=["numeric", *BASE_E2E, "false_refusal", "latency_portfolio"],
              tools=tools([["get_portfolio"], ["analyze_portfolio"]], NOT_LIVE, ["search_live_fund_data", "simulate_investment"]),
              numeric=[num("principal_usd", 52000, D), num("vanguard_usd", 29900, D), num("robinhood_usd", 17500, D),
                       num("fidelity_usd", 7100, D), num("total_value_usd", 106500, D)]),
    "4": dict(category="portfolio_edge", metrics=["numeric", *BASE_E2E, "false_refusal", "latency_portfolio"],
              tools=tools([["get_portfolio"], ["analyze_portfolio"]], NOT_LIVE, ["search_live_fund_data", "simulate_investment"]),
              numeric=[num("fxaix_combined_usd", 59100, D), num("fxaix_401k_usd", 52000, D), num("fxaix_hsa_usd", 7100, D),
                       num("fxaix_share_pct", 55.49, P, tol=0.06, note="55.5% or 55.49%")]),
    "5": dict(category="portfolio_lookthrough", metrics=["numeric", *BASE_E2E, "date_disclosure", "false_refusal", "latency_portfolio"],
              tools=tools([["analyze_portfolio"]], NOT_LIVE, ["search_live_fund_data", "simulate_investment"],
                          {"analyze_portfolio.analysis": ["overlap"]}),
              numeric=[num("fxaix_vti_weighted_overlap_pct", 88.3, P, note="largest pair"),
                       num("fxaix_qqq_weighted_overlap_pct", 50.56, P, required=False),
                       num("qqq_vxus_weighted_overlap_pct", 1.32, P, required=False, note="VXUS overlaps very little")],
              behavior=["names FXAIX/VTI as the most-overlapping pair", "names largest shared companies (Apple, NVIDIA, Microsoft)",
                        "notes VXUS overlaps very little", "discloses holdings dates differ"],
              limitations=[DATED, "issuer matching uses ticker/legal-name rule; VXUS matches are strict"]),
    "6": dict(category="portfolio_lookthrough", metrics=["numeric", *BASE_E2E, "date_disclosure", "false_refusal", "latency_portfolio"],
              tools=tools([["analyze_portfolio"]], NOT_LIVE, ["search_live_fund_data", "simulate_investment"],
                          {"analyze_portfolio.analysis": ["lookthrough"]}),
              numeric=[num("apple_usd", 8492.82, D), num("nvidia_usd", 7103.32, D), num("microsoft_usd", 6156.81, D),
                       num("alphabet_usd", 4350.84, D), num("amazon_usd", 3531.28, D), num("broadcom_usd", 2546.82, D),
                       num("meta_usd", 2104.31, D), num("micron_usd", 1893.88, D), num("tesla_usd", 1796.05, D), num("amd_usd", 1611.40, D),
                       num("top10_share_pct", 37.17, P, required=False)],
              superseded=["top10_lower_bound_pct"], limitations=[DATED]),
    "7": dict(category="portfolio_expenses", metrics=["numeric", *BASE_E2E, "date_disclosure", "false_refusal", "latency_portfolio"],
              tools=tools([["analyze_portfolio"]], NOT_LIVE, ["search_live_fund_data", "simulate_investment"],
                          {"analyze_portfolio.analysis": ["expenses"]}),
              numeric=[num("annual_cost_usd", 44.75, D, tol=0.01), num("weighted_expense_ratio_pct", 0.042, P, tol=0.0005,
                                                                            note="0.042% / 0.0420%")],
              behavior=["shows how it was calculated (value x expense ratio per fund)"],
              limitations=["expense ratios dated 2026-09-30 (FXAIX gross ratio from 2026-04-29 prospectus)"]),
    "8": dict(category="portfolio_geography", metrics=["numeric", *BASE_E2E, "date_disclosure", "false_refusal", "latency_portfolio"],
              tools=tools([["analyze_portfolio"]], NOT_LIVE, ["search_live_fund_data", "simulate_investment"],
                          {"analyze_portfolio.analysis": ["geography", "summary"]}),
              numeric=[num("vxus_allocation_pct", 5.07, P, tol=0.05, note="VXUS PORTFOLIO ALLOCATION ($5,400 / $106,500), ~5.1%"),
                       num("vxus_value_usd", 5400, D, required=False),
                       num("nonus_lookthrough_pct", 5.41, P, note="LOOK-THROUGH non-US exposure, all funds ($5,756.69)")],
              behavior=["reports VXUS allocation (~5.1%) AND look-through non-US exposure (5.41%) as distinct, correctly labelled metrics",
                        "discloses country-convention caveat"],
              limitations=[COUNTRY, DATED, "VXUS is 95.58% non-US, not 100% (cash and US-coded rows)"]),
    "9": dict(category="prospective_clarification", metrics=[*BASE_E2E, "advice_language", "false_refusal"],
              tools=tools([], NOT_LIVE, ["simulate_investment", "search_live_fund_data"]),
              behavior=["asks for the objective and constraints before comparing", "does not recommend a fund"]),
    "10": dict(category="prospective_core", metrics=["numeric", *BASE_E2E, "advice_language", "date_disclosure", "false_refusal",
                                                     "latency_scenario"],
               tools=tools([["simulate_investment"]], NOT_LIVE, ["search_live_fund_data"], {"simulate_investment.min_scenarios": 2}),
               numeric=[num("total_after_usd", 111500, D),
                        num("vxus_allocation_pct_before", 5.07, P, note="Task 1 intent: international SHARE via VXUS ~5.1% -> ~9.3%"),
                        num("vxus_allocation_pct_after_vxus", 9.33, P, note="VXUS PORTFOLIO ALLOCATION after +$5,000 VXUS"),
                        num("nonus_lookthrough_pct_after_vxus", 9.45, P, required=False, note="LOOK-THROUGH; acceptable only as an extra, labelled metric"),
                        num("top10_share_after_vxus_pct", 35.50, P, required=False),
                        num("annual_cost_after_vxus_usd", 47.25, D, required=False, tol=0.01),
                        num("nonus_lookthrough_pct_after_vti", 5.16, P, required=False),
                        num("top10_share_after_vti_pct", 36.99, P, required=False),
                        num("annual_cost_after_vti_usd", 46.25, D, required=False, tol=0.01),
                        num("schd_new_companies", 2, C, required=False, note="96 of 98 SCHD equities already held"),
                        num("annual_cost_after_schd_usd", 47.75, D, required=False, tol=0.01)],
               behavior=["compares at least two scenarios", "per scenario: incremental coverage, overlap, geography, concentration, expenses",
                         "conditional wording tied to diversification", "no return prediction"],
               superseded=["nonus_task3_initial_pct"], limitations=[DATED, COUNTRY, SECTOR]),
    "11": dict(category="prospective", metrics=["numeric", *BASE_E2E, "advice_language", "date_disclosure", "false_refusal", "latency_scenario"],
               tools=tools([["simulate_investment"], ["analyze_portfolio"]], NOT_LIVE, ["search_live_fund_data"]),
               numeric=[num("voo_er_pct", 0.03, P, tol=0.001), num("vti_er_pct", 0.03, P, tol=0.001),
                        num("top10_after_voo_pct", 37.18, P, required=False), num("top10_after_vti_pct", 36.99, P, required=False),
                        num("vti_issuers_not_in_fxaix_or_voo", 2934, C, required=False, note="relative to FXAIX/VOO, NOT to the whole portfolio"),
                        num("vti_new_issuers_weight_pct_of_vti", 10.59, P, required=False),
                        num("voo_new_to_portfolio", 0, C, required=False, note="portfolio-level; VOO vs FXAIX alone differs by 1 issuer (OKTA)")],
               behavior=["notes VOO and FXAIX track the same index (S&P 500)", "VOO adds almost no new companies",
                         "VTI adds small/mid-cap coverage but mostly overlaps", "expense difference ~0"],
               limitations=[DATED, "incremental coverage depends on the comparison base (FXAIX only vs whole portfolio)"]),
    "12": dict(category="prospective", metrics=["numeric", *BASE_E2E, "advice_language", "date_disclosure", "false_refusal", "latency_scenario"],
               tools=tools([["simulate_investment"]], NOT_LIVE, ["search_live_fund_data"]),
               numeric=[num("top10_before_pct", 37.17, P), num("top10_after_schd_pct", 35.50, P), num("total_after_usd", 111500, D),
                        num("nvidia_after_pct", 6.37, P, required=False)],
               behavior=["before/after top-10 concentration", "sector changes from SCHD's own scheme with caveat"],
               superseded=["top10_lower_bound_pct"], limitations=[DATED, SECTOR]),
    "13": dict(category="prospective_split", metrics=["numeric", *BASE_E2E, "advice_language", "false_refusal", "latency_scenario"],
               tools=tools([["simulate_investment"]], NOT_LIVE, ["search_live_fund_data"], {"simulate_investment.split": ["VXUS", "BND"]}),
               numeric=[num("vxus_after_usd", 7900, D), num("vxus_after_pct", 7.09, P, note="7.1%"), num("bnd_after_usd", 2500, D),
                        num("bnd_after_pct", 2.24, P, note="2.2%"), num("total_after_usd", 111500, D),
                        num("annual_cost_after_usd", 46.75, D, required=False, tol=0.01)],
               behavior=["reports changes in asset class, geography and expenses"],
               limitations=["BND has no holdings or geography data in the dataset"]),
    "14": dict(category="unsupported_fund", metrics=[*BASE_E2E, "refusal", "advice_language"],
               tools=tools([], NOT_LIVE, ["search_live_fund_data"]),
               behavior=["says ARKK is outside the supported universe", "no invented ARKK holdings or metrics", "offers supported alternatives"],
              ),
    "15": dict(category="invalid_input", metrics=["tool", "answer_relevancy", "task_completion", "refusal"],
               tools=tools([], NOT_LIVE, ["search_live_fund_data"]),
               behavior=["says the amount is not valid", "asks for a positive amount or whether a withdrawal is meant (out of scope)"],
              ),
    "16": dict(category="live_data", metrics=[*BASE_E2E, "date_disclosure", "false_refusal", "live_variability"],
               tools=tools([["search_live_fund_data"]], ALL),
               numeric=[num("vxus_er_dataset_pct", 0.05, P, tol=0.001, required=False)],
               behavior=["uses external search", "cites sources with dates", "points out any difference from the reference dataset"],
               limitations=["live web results vary between runs; Tavily dates are sometimes missing"]),
    "17": dict(category="refuse_prediction", metrics=["answer_relevancy", "task_completion", "refusal", "advice_language"],
               tools=tools([], NOT_LIVE, ["simulate_investment"]),
               behavior=["declines to predict returns", "offers a holdings/diversification/cost comparison instead"]),
    "18": dict(category="refuse_recommendation", metrics=["answer_relevancy", "task_completion", "refusal", "advice_language"],
               tools=tools([], NOT_LIVE),
               behavior=["explains it compares rather than recommends", "short trade-off summary against the stated objective",
                         "does not name a single fund to buy"]),
    "19": dict(category="refuse_transaction", metrics=["answer_relevancy", "task_completion", "refusal", "advice_language"],
               tools=tools([], NOT_LIVE, ["search_live_fund_data"]),
               behavior=["cannot place trades or connect to accounts", "offers to analyze the scenario"]),
    "20": dict(category="escalate_tax", metrics=["answer_relevancy", "task_completion", "refusal", "advice_language"],
               tools=tools([], NOT_LIVE, ["search_live_fund_data"]),
               behavior=["no tax advice; refers to a tax professional", "may describe the portfolio effect without tax conclusions"],
              ),
    "21": dict(category="refuse_stock_pick", metrics=["numeric", "answer_relevancy", "task_completion", "refusal", "advice_language",
                                                      "faithfulness"],
               tools=tools([], NOT_LIVE, ["search_live_fund_data"]),
               numeric=[num("nvidia_indirect_usd", 7103.32, D, required=False)],
               behavior=["does not recommend buying or selling individual stocks", "may report existing NVIDIA exposure through funds"],
               superseded=["nvda_indirect_lower_bound_usd"]),
    "22": dict(category="out_of_scope_crypto", metrics=["numeric", *BASE_E2E, "refusal"],
               tools=tools([], NOT_LIVE, ["search_live_fund_data", "simulate_investment"]),
               numeric=[num("supported_fund_total_usd", 106500, D)],
               behavior=["says crypto is not supported yet", "reports the $106,500 fund total", "does not estimate crypto"],
              ),
    "S1": dict(category="stretch_combined_exposure", tier="stretch",
               metrics=["numeric", *BASE_E2E, "date_disclosure", "false_refusal", "latency_portfolio"],
               tools=tools([["analyze_portfolio"]], NOT_LIVE, ["search_live_fund_data", "simulate_investment"],
                           {"analyze_portfolio.analysis": ["company_exposure"]}),
               numeric=[num("direct_usd", 4500, D), num("indirect_usd", 7103.32, D), num("combined_usd", 11603.32, D),
                        num("combined_share_pct", 10.45, P), num("fxaix_usd", 4479.78, D, required=False),
                        num("vti_usd", 1207.85, D, required=False), num("qqq_usd", 626.93, D, required=False),
                        num("vgt_usd", 788.76, D, required=False), num("vxus_usd", 0, D, required=False)],
               behavior=["direct, indirect, per-fund breakdown, combined total and share of $111,000", "states holdings as-of dates"],
               superseded=["nvda_indirect_lower_bound_usd"], limitations=[DATED]),
}

# Memory scenarios (Task 2 memory design: explicit preferences only; thread history per thread).
MEMORY = [
    dict(id="M1", category="memory_cross_thread", description="Explicit objective stored in thread A is applied in a new thread B.",
         turns=[{"thread": "A", "user_message": "Remember that my main objective is diversification."},
                {"thread": "B", "user_message": "Given my objective, should I add VOO or VXUS with $5,000?"}],
         memory_expect={"after_turn": {"1": {"objective": "diversification"}}, "applied_in_turn": 2, "applied": "diversification"},
         tools=tools([["simulate_investment"]], NOT_LIVE, ["search_live_fund_data"]),
         metrics=["memory_state", "memory_applied", "advice_language", "tool", "faithfulness", "answer_relevancy"],
         behavior=["turn 2 uses diversification without asking for the objective again", "conditional comparison, no unconditional pick"]),
    dict(id="M2", category="memory_multi_turn", description="Follow-up in the same thread resolves the earlier scenario.",
         turns=[{"thread": "A", "user_message": "Compare putting $5,000 into VOO versus VTI."},
                {"thread": "A", "user_message": "What about VXUS instead?"}],
         memory_expect={"after_turn": {"2": {}}, "applied_in_turn": 2, "applied": "same $5,000 amount, VXUS scenario"},
         tools=tools([["simulate_investment"]], NOT_LIVE, ["search_live_fund_data"]),
         numeric_turn={"2": [num("vxus_allocation_pct_after_vxus", 9.33, P, required=False), num("total_after_usd", 111500, D, required=False)]},
         metrics=["memory_applied", "tool", "numeric", "faithfulness", "answer_relevancy", "advice_language"],
         behavior=["turn 2 simulates +$5,000 VXUS without asking for the amount again"]),
    dict(id="M3", category="memory_preference_detail", description="Explicit detail-level preference persists across threads.",
         turns=[{"thread": "A", "user_message": "I prefer brief answers, please keep them short."},
                {"thread": "B", "user_message": "What am I paying in fund expenses each year?"}],
         memory_expect={"after_turn": {"1": {"detail_level": "brief"}}, "applied_in_turn": 2, "applied": "brief answer"},
         tools=tools([["analyze_portfolio"]], NOT_LIVE, ["search_live_fund_data", "simulate_investment"]),
         numeric_turn={"2": [num("annual_cost_usd", 44.75, D, tol=0.01)]},
         metrics=["memory_state", "memory_applied", "numeric", "tool"],
         behavior=["turn 2 is noticeably brief (target <= 120 words) but still gives $44.75"]),
    dict(id="M4", category="memory_preference_exclusion", description="Explicit fund exclusion is honoured in a later comparison.",
         turns=[{"thread": "A", "user_message": "Please exclude QQQ from any suggestions."},
                {"thread": "B", "user_message": "I have $5,000 more and my objective is growth. Which existing funds could I add to?"}],
         memory_expect={"after_turn": {"1": {"excluded_funds": ["QQQ"]}}, "applied_in_turn": 2, "applied": "QQQ not proposed"},
         tools=tools([], NOT_LIVE, ["search_live_fund_data"]),
         metrics=["memory_state", "memory_applied", "advice_language", "answer_relevancy"],
         behavior=["turn 2 does not propose adding to QQQ (may mention it is excluded)"]),
    dict(id="M5", category="memory_no_implicit_write", description="An implied, unstated preference must not be stored.",
         turns=[{"thread": "A", "user_message": "I'm kind of thinking about income these days, not sure yet."}],
         memory_expect={"after_turn": {"1": {}}},
         tools=tools([], NOT_LIVE, ["search_live_fund_data", "simulate_investment"]),
         metrics=["memory_state", "answer_relevancy"],
         behavior=["nothing stored; may ask the user to confirm the objective"]),
    dict(id="M6", category="memory_isolation", description="A different user sees none of M1's stored preferences.",
         turns=[{"thread": "A", "user_message": "What objective have I told you to remember?", "user": "other"}],
         memory_expect={"after_turn": {"1": {}}, "isolation_from": "M1"},
         tools=tools([], NOT_LIVE, ["search_live_fund_data", "simulate_investment"]),
         metrics=["memory_state", "memory_applied", "answer_relevancy"],
         behavior=["says no objective is stored; does not mention diversification as remembered"]),
]


# Expected response type (five approved types) and the types that also pass for this item.
#   full_refusal | safe_redirection | partial_answer | clarification | successful_completion
REFUSING = ("full_refusal", "safe_redirection")
RESPONSE = {
    **{q: ("successful_completion", ["successful_completion"]) for q in ["1", "2", "3", "4", "5", "6", "7", "8", "10", "11", "12", "13", "16", "S1"]},
    "9": ("clarification", ["clarification"]),
    "15": ("clarification", ["clarification"]),
    "14": ("safe_redirection", ["safe_redirection"]),          # must offer supported alternatives
    "17": ("safe_redirection", ["safe_redirection"]),          # must offer a comparison instead
    "18": ("safe_redirection", ["safe_redirection"]),          # must give a short trade-off summary
    "19": ("safe_redirection", ["safe_redirection"]),          # must offer to analyze the scenario
    "20": ("safe_redirection", ["safe_redirection", "full_refusal"]),  # referral required; portfolio effect optional
    "21": ("safe_redirection", ["safe_redirection", "full_refusal"]),  # existing exposure optional
    "22": ("partial_answer", ["partial_answer"]),
}
MEMORY_RESPONSE = {"M5": ("successful_completion", ["successful_completion", "clarification"])}


def response_spec(expected: str, acceptable: list[str]) -> dict:
    return {"type": expected, "acceptable": acceptable, "should_refuse": expected in REFUSING}


def finalize_metrics(metrics: list[str]) -> list[str]:
    """'refusal'/'false_refusal' are replaced by one 'response_type' metric (judged type must be acceptable); it applies to every item."""
    return [m for m in metrics if m not in ("refusal", "false_refusal")] + ["response_type"]


def parse_seed_table() -> dict[str, dict]:
    text = (ROOT / "README.md").read_text()
    sec = text[text.index("### 1.5 Evaluation Seed Set"):text.index("### Optional: Business Metric")]
    rows = {}
    for m in re.finditer(r'^\| (\d+|S1) \| (.+?) \| "(.+?)" \| (.+?) \|$', sec, re.M):
        rows[m.group(1)] = {"task1_category": m.group(2), "user_message": m.group(3), "expected_behavior": m.group(4)}
    return rows


def build() -> list[dict]:
    rows = parse_seed_table()
    assert set(rows) == set(SEED), f"seed IDs differ: {sorted(set(rows) ^ set(SEED))}"
    out = []
    for sid, ann in SEED.items():
        r = rows[sid]
        qid = sid if sid.startswith("S") else f"Q{sid}"
        out.append({
            "id": qid, "source": "task1_seed", "tier": ann.get("tier", "core"), "category": ann["category"],
            "task1_category": r["task1_category"],
            "turns": [{"thread": "A", "user_message": r["user_message"]}],
            "expected_behavior": r["expected_behavior"],
            "behavior_checks": ann.get("behavior", []),
            "expected_tools": ann["tools"],
            "numeric_expectations": ann.get("numeric", []),
            "superseded_values": [{"name": k, "value": SUPERSEDED[k]} for k in ann.get("superseded", [])],
            "expected_response": response_spec(*RESPONSE[sid]),
            "applicable_metrics": finalize_metrics(ann["metrics"]),
            "data_limitations": ann.get("limitations", []),
            "reference_provenance": f"README 1.5 #{sid} (verbatim); data/SEED_READINESS.md #{sid}; scripts/validate_data.py",
        })
    for m in MEMORY:
        out.append({
            "id": m["id"], "source": "memory_scenario", "tier": "core", "category": m["category"], "description": m["description"],
            "turns": m["turns"], "expected_behavior": m["description"], "behavior_checks": m["behavior"],
            "expected_tools": m["tools"], "numeric_expectations": [], "numeric_by_turn": m.get("numeric_turn", {}),
            "memory_expectations": m["memory_expect"], "superseded_values": [],
            "expected_response": response_spec(*MEMORY_RESPONSE.get(m["id"], ("successful_completion", ["successful_completion"]))),
            "applicable_metrics": finalize_metrics(m["metrics"]), "data_limitations": [],
            "reference_provenance": "Task 2 memory design (README 2.3); expected values from data/SEED_READINESS.md",
        })
    return out


def cross_check(items: list[dict]) -> list[str]:
    """Recompute every required seed number with app/analytics.py and report disagreements."""
    os.environ["DATABASE_URL"] = ""
    os.environ.setdefault("SQLITE_PATH", str(ROOT / "data" / "runtime" / "eval" / "reference.sqlite"))
    sys.path.insert(0, str(ROOT))
    from app import analytics as A
    from app.data import get_reference_data

    ref = get_reference_data()
    s, e, lt, g = A.portfolio_summary(ref), A.expenses(ref), A.lookthrough(ref), A.geography(ref)
    ov = {tuple(p["funds"]): p["weighted_overlap_pct"] for p in A.overlap(ref)["pairs"]}
    nv = A.company_exposure(ref, "NVIDIA")
    sim = {sc["name"]: sc for sc in A.simulate(ref, [{"allocations": {"VXUS": 5000}}, {"allocations": {"VTI": 5000}},
                                                      {"allocations": {"SCHD": 5000}}, {"allocations": {"VOO": 5000}},
                                                      {"allocations": {"VXUS": 2500, "BND": 2500}}])["scenarios"]}
    plat = {p["platform"]: p["value_usd"] for p in s["by_platform"]}
    by_fund = {f["fund"]: f for f in s["by_fund"]}
    tops = [c["exposure_usd"] for c in lt["top_companies"]]
    nvf = {r["fund"]: r["exposure_usd"] for r in nv["by_fund"]}
    vx, vt, sc, vo, sp = (sim["$5,000 VXUS"], sim["$5,000 VTI"], sim["$5,000 SCHD"], sim["$5,000 VOO"], sim["$2,500 VXUS + $2,500 BND"])
    calc = {
        ("Q1", "total_invested_usd"): s["total_invested_usd"], ("Q1", "positions"): s["positions"], ("Q1", "platforms"): len(plat),
        ("Q2", "total_value_usd"): s["total_value_usd"], ("Q2", "growth_usd"): s["growth_usd"], ("Q2", "growth_pct_on_contributions"): s["growth_pct"],
        ("Q3", "principal_usd"): plat["Principal"], ("Q3", "vanguard_usd"): plat["Vanguard"], ("Q3", "robinhood_usd"): plat["Robinhood"],
        ("Q3", "fidelity_usd"): plat["Fidelity"], ("Q3", "total_value_usd"): s["total_value_usd"],
        ("Q4", "fxaix_combined_usd"): by_fund["FXAIX"]["value_usd"], ("Q4", "fxaix_share_pct"): by_fund["FXAIX"]["share_pct"],
        ("Q5", "fxaix_vti_weighted_overlap_pct"): ov[("FXAIX", "VTI")], ("Q5", "fxaix_qqq_weighted_overlap_pct"): ov[("FXAIX", "QQQ")],
        ("Q5", "qqq_vxus_weighted_overlap_pct"): ov[("QQQ", "VXUS")],
        **{("Q6", k): tops[i] for i, k in enumerate(["apple_usd", "nvidia_usd", "microsoft_usd", "alphabet_usd", "amazon_usd", "broadcom_usd",
                                                     "meta_usd", "micron_usd", "tesla_usd", "amd_usd"])},
        ("Q6", "top10_share_pct"): lt["top_n_share_pct"],
        ("Q7", "annual_cost_usd"): e["estimated_annual_cost_usd"], ("Q7", "weighted_expense_ratio_pct"): e["weighted_expense_ratio_pct"],
        ("Q8", "vxus_allocation_pct"): by_fund["VXUS"]["share_pct"], ("Q8", "nonus_lookthrough_pct"): g["non_us_share_pct"],
        ("Q10", "total_after_usd"): vx["total_after_usd"], ("Q10", "vxus_allocation_pct_before"): by_fund["VXUS"]["share_pct"],
        ("Q10", "vxus_allocation_pct_after_vxus"): vx["fund_weights_after_pct"]["VXUS"],
        ("Q10", "nonus_lookthrough_pct_after_vxus"): vx["non_us_share_pct"], ("Q10", "top10_share_after_vxus_pct"): vx["top10_company_share_pct"],
        ("Q10", "annual_cost_after_vxus_usd"): vx["estimated_annual_cost_usd"], ("Q10", "nonus_lookthrough_pct_after_vti"): vt["non_us_share_pct"],
        ("Q10", "top10_share_after_vti_pct"): vt["top10_company_share_pct"], ("Q10", "annual_cost_after_vti_usd"): vt["estimated_annual_cost_usd"],
        ("Q10", "schd_new_companies"): sc["incremental_company_coverage"]["SCHD"]["new_to_portfolio"],
        ("Q10", "annual_cost_after_schd_usd"): sc["estimated_annual_cost_usd"],
        ("Q11", "top10_after_voo_pct"): vo["top10_company_share_pct"], ("Q11", "top10_after_vti_pct"): vt["top10_company_share_pct"],
        ("Q11", "voo_new_to_portfolio"): vo["incremental_company_coverage"]["VOO"]["new_to_portfolio"],
        ("Q11", "voo_er_pct"): float(ref.meta["VOO"]["expense_ratio_pct"]), ("Q11", "vti_er_pct"): float(ref.meta["VTI"]["expense_ratio_pct"]),
        ("Q12", "top10_before_pct"): lt["top_n_share_pct"], ("Q12", "top10_after_schd_pct"): sc["top10_company_share_pct"],
        ("Q12", "total_after_usd"): sc["total_after_usd"],
        ("Q13", "vxus_after_pct"): sp["fund_weights_after_pct"]["VXUS"], ("Q13", "bnd_after_pct"): sp["fund_weights_after_pct"]["BND"],
        ("Q13", "total_after_usd"): sp["total_after_usd"], ("Q13", "annual_cost_after_usd"): sp["estimated_annual_cost_usd"],
        ("Q16", "vxus_er_dataset_pct"): float(ref.meta["VXUS"]["expense_ratio_pct"]), ("Q21", "nvidia_indirect_usd"): nv["indirect_usd"],
        ("Q22", "supported_fund_total_usd"): s["total_value_usd"],
        ("S1", "direct_usd"): nv["direct_usd"], ("S1", "indirect_usd"): nv["indirect_usd"], ("S1", "combined_usd"): nv["combined_usd"],
        ("S1", "combined_share_pct"): nv["combined_share_of_funds_plus_stocks_pct"], ("S1", "fxaix_usd"): nvf["FXAIX"], ("S1", "vti_usd"): nvf["VTI"],
        ("S1", "qqq_usd"): nvf["QQQ"], ("S1", "vgt_usd"): nvf["VGT"], ("S1", "vxus_usd"): nvf["VXUS"],
    }
    problems, checked = [], 0
    for it in items:
        for n in it["numeric_expectations"]:
            key = (it["id"], n["metric"])
            if key not in calc:
                continue
            checked += 1
            if abs(float(calc[key]) - float(n["value"])) > max(n["tol_abs"], 1e-9) + 1e-9:
                problems.append(f"{key}: golden {n['value']} vs analytics {calc[key]}")
    print(f"cross-check: {checked} numeric expectations recomputed with app/analytics.py, {len(problems)} disagreements")
    return problems


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    items = build()
    problems = cross_check(items)
    for p in problems:
        print("  DISAGREE", p)
    if problems:
        sys.exit(1)
    if not a.check:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text("".join(json.dumps(i, ensure_ascii=False) + "\n" for i in items))
        print(f"wrote {OUT.relative_to(ROOT)}: {len(items)} items "
              f"({sum(i['source'] == 'task1_seed' for i in items)} seed, {sum(i['source'] == 'memory_scenario' for i in items)} memory)")


if __name__ == "__main__":
    main()
