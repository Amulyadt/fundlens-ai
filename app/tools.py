"""The six agent tools (Task 2, section 2.3; `calculate` added in Task 6 V2). All are read-only.

Portfolio numbers come from `get_portfolio`, `analyze_portfolio` and `simulate_investment` (deterministic Python). Dated fund
figures may also be quoted from `search_fund_documents` (RAG over the Qdrant index) and `search_live_fund_data` (the external
Tavily tool). `calculate` does deterministic arithmetic (differences, basis points, percent changes, ratios, sums) on numbers
the agent already has; it records their provenance but cannot verify that they were read correctly.
Tool outputs are compact JSON (top-N lists, not raw holdings tables).
"""

from __future__ import annotations

import json
import time
from typing import Literal

from langchain_core.tools import tool
from pydantic import BaseModel, Field

from app import analytics
from app.config import get_settings
from app.data import SUPPORTED_TICKERS, get_reference_data

AUTHORITATIVE_DOMAINS = ["vanguard.com", "investor.vanguard.com", "fidelity.com", "invesco.com", "schwab.com",
                         "schwabassetmanagement.com", "sec.gov", "finra.org", "spglobal.com", "nasdaq.com", "morningstar.com"]


class TransientError(RuntimeError):
    pass


def with_retries(fn, attempts: int | None = None):
    """Retry transient failures (timeouts, rate limits, 5xx) with exponential backoff; 3 total attempts."""
    attempts = attempts or get_settings().tool_attempts
    last = None
    for i in range(attempts):
        try:
            return fn()
        except analytics.InputError:
            raise
        except Exception as e:  # noqa: BLE001
            msg = str(e).lower()
            transient = isinstance(e, (TimeoutError, ConnectionError, TransientError)) or any(
                k in msg for k in ("timeout", "timed out", "rate limit", "429", "502", "503", "504", "temporarily"))
            if not transient or i == attempts - 1:
                raise
            last = e
            time.sleep(0.5 * 2 ** i)
    raise last  # pragma: no cover


def dump(obj) -> str:
    return json.dumps(obj, default=str, separators=(",", ":"))


def safe(fn):
    """Return invalid-input errors to the model as data (not retried, not raised)."""
    try:
        return dump(fn())
    except analytics.InputError as e:
        return dump({"error": "invalid_input", "message": str(e), "supported_funds": SUPPORTED_TICKERS})


# ------------------------------------------------------------------------------ tools
@tool
def get_portfolio() -> str:
    """Return the user's fund positions (platform, account type, fund, invested capital, current value) and any
    individual stock positions. Use for any question about the user's own holdings."""
    ref = get_reference_data()
    return dump({"fund_positions": [{k: r[k] for k in ("institution", "account_type", "fund_ticker", "invested_capital_usd",
                                                       "current_market_value_usd")} for r in ref.portfolio],
                 "individual_stocks": [{k: r[k] for k in ("institution", "account_type", "symbol", "company_name",
                                                          "invested_capital_usd", "current_market_value_usd")} for r in ref.stocks],
                 "note": "Fictional demo portfolio; no snapshot date is defined. Portfolio totals, balances and growth refer to the FUND "
                         "positions only. Mention individual_stocks only if the user asks about individual stocks or a company's total exposure."})


class AnalyzeArgs(BaseModel):
    analysis: Literal["summary", "expenses", "lookthrough", "company_exposure", "overlap", "geography", "sectors", "fund_facts"] = Field(
        description="summary: invested, value, growth, per platform/fund. expenses: weighted expense ratio and annual cost. "
                    "lookthrough: the USER's top company exposures across their funds. company_exposure: the USER's exposure to one "
                    "company across their funds plus direct shares (not a fund's holding weight; for a fund's own holdings and "
                    "weights use search_fund_documents). "
                    "overlap: pairwise fund overlap. geography: international / non-US exposure. sectors: each fund's own sector "
                    "breakdown. fund_facts: expense ratio, benchmark, holdings count, historical returns and dates.")
    tickers: list[str] | None = Field(default=None, description="Fund tickers for overlap, sectors or fund_facts (default: held funds).")
    company: str | None = Field(default=None, description="Company name or stock ticker for company_exposure, e.g. 'NVDA'.")
    top_n: int = Field(default=10, ge=1, le=25, description="Number of companies for lookthrough.")


@tool(args_schema=AnalyzeArgs)
def analyze_portfolio(analysis: str, tickers: list[str] | None = None, company: str | None = None, top_n: int = 10) -> str:
    """Deterministic portfolio calculations from the dated reference dataset: the user's portfolio and fund facts
    (expense ratios, benchmarks, returns). Not for a fund's individual holding weights: use search_fund_documents."""
    ref = get_reference_data()
    held = sorted(analytics.positions(ref))

    def run():
        if analysis == "summary":
            return analytics.portfolio_summary(ref)
        if analysis == "expenses":
            return analytics.expenses(ref)
        if analysis == "lookthrough":
            return analytics.lookthrough(ref, top_n=top_n)
        if analysis == "company_exposure":
            if not company:
                raise analytics.InputError("company_exposure needs a company name or ticker.")
            return analytics.company_exposure(ref, company)
        if analysis == "overlap":
            return analytics.overlap(ref, tickers or held)
        if analysis == "geography":
            return analytics.geography(ref)
        if analysis == "sectors":
            return analytics.sectors(ref, tickers or held)
        if analysis == "fund_facts":
            return analytics.fund_facts(ref, tickers or held)
        raise analytics.InputError(f"Unknown analysis '{analysis}'.")
    return safe(run)


class Scenario(BaseModel):
    name: str | None = Field(default=None, description="Short label, e.g. '+$5,000 VXUS'.")
    allocations: dict[str, float] = Field(description="New money per fund ticker in USD, e.g. {'VXUS': 5000}.")


class SimulateArgs(BaseModel):
    scenarios: list[Scenario] = Field(min_length=1, max_length=4, description="One to four what-if scenarios to compare.")


@tool(args_schema=SimulateArgs)
def simulate_investment(scenarios: list) -> str:
    """Simulate adding new money to one or more supported funds and compare scenarios: fund weights, expense
    ratio and cost, top-10 company concentration, non-US share, companies new to the portfolio and sector
    dollars added. Only for new-money what-if scenarios the user asks about, not for looking up fund facts or
    holdings. Estimates allocations only; never predicts returns."""
    ref = get_reference_data()
    sc = [s.model_dump() if hasattr(s, "model_dump") else dict(s) for s in scenarios]
    return safe(lambda: analytics.simulate(ref, sc))


class DocArgs(BaseModel):
    query: str = Field(description="What to look up, e.g. 'investment objective and index tracked'.")
    tickers: list[str] | None = Field(default=None, description="Funds to search; each fund is searched separately.")


@tool(args_schema=DocArgs)
def search_fund_documents(query: str, tickers: list[str] | None = None) -> str:
    """Search the indexed fund documents (FundLens profile cards; fact sheets and prospectuses when indexed) for
    citable, dated information: objective, index tracked, strategy, risks, fees, a fund's largest holdings and their
    weights, sector and country breakdowns, and reported returns. Returns dated passages; figures in them may be
    quoted with the document and its as-of date."""
    from app.rag import index

    def run():
        t = analytics.check_tickers(tickers) if tickers else None
        if not index.index_ready():
            return {"error": "index_unavailable", "message": "The document index is not built. Run scripts/build_index.py."}
        hits = with_retries(lambda: index.search(query, t))
        return {"passages": [{**h, "text": h["text"][:1200]} for h in hits],
                "note": "Cite title, section, page (if any) and effective_date. Passages are dated; check freshness."}
    return safe(run)


class LiveArgs(BaseModel):
    query: str = Field(description="Search query about current or recent fund information.")
    ticker: str | None = Field(default=None, description="Supported fund ticker the question is about, if any.")


@tool(args_schema=LiveArgs)
def search_live_fund_data(query: str, ticker: str | None = None) -> str:
    """Search the live web (Tavily) for CURRENT or RECENT fund information that may be newer than the dataset,
    e.g. a recent expense ratio change. Prefers issuer and regulatory sites. Returns URLs and dates."""
    s = get_settings()
    if not s.tavily_api_key:
        return dump({"error": "live_search_unavailable", "message": "Live search is not configured. Use search_fund_documents "
                     "and state the documents' as-of dates."})
    from langchain_tavily import TavilySearch

    q = f"{ticker} {query}" if ticker and ticker.upper() not in query.upper() else query

    def call(domains):
        tv = TavilySearch(max_results=5, tavily_api_key=s.tavily_api_key, include_domains=domains or None)
        return tv.invoke({"query": q})

    try:
        res = with_retries(lambda: call(AUTHORITATIVE_DOMAINS))
        if not res.get("results"):
            res = with_retries(lambda: call(None))
    except Exception as e:  # noqa: BLE001 (fallback path is documented in Task 2)
        return dump({"error": "live_search_failed", "message": f"{type(e).__name__}: {e}"[:300],
                     "fallback": "Use search_fund_documents and state the documents' as-of dates."})
    return dump({"query": q, "results": [{"title": r.get("title"), "url": r.get("url"), "published_date": r.get("published_date"),
                                          "content": (r.get("content") or "")[:800]} for r in res.get("results", [])[:5]],
                 "note": "Live web results: cite URL and date; if they conflict with the dataset, report both with dates."})


class CalcValue(BaseModel):
    label: str = Field(description="What the number is, e.g. 'SCHD 1-year NAV return'.")
    value: float = Field(description="The number exactly as it appears in a tool result or retrieved document.")
    unit: Literal["pct", "usd", "number"] = Field(description="pct for percentages (8.07 = 8.07%), usd for dollars, number otherwise.")
    source: str | None = Field(default=None, description="Where the number came from: tool name or document title / source id.")
    as_of: str | None = Field(default=None, description="The number's as-of date, if it has one.")


class CalcArgs(BaseModel):
    operation: Literal["difference", "percent_change", "ratio", "sum"] = Field(
        description="difference: first minus second (percentages give percentage points and basis points). percent_change: "
                    "relative change from the first to the second value, in percent of the first. ratio: first / second. "
                    "sum: 2-10 values.")
    values: list[CalcValue] = Field(min_length=2, max_length=10, description="The numbers, with labels, units and provenance.")


@tool(args_schema=CalcArgs)
def calculate(operation: str, values: list) -> str:
    """Deterministic arithmetic on numbers you already have from tool results or retrieved documents: a difference
    (with basis points for percentages), percent change, ratio or sum. Use it instead of doing arithmetic yourself.
    It checks units and inputs but cannot verify that the input numbers were read correctly from their sources."""
    vals = [x.model_dump() if hasattr(x, "model_dump") else dict(x) for x in values]
    return safe(lambda: analytics.derive(operation, vals))


TOOLS = [get_portfolio, analyze_portfolio, search_fund_documents, search_live_fund_data, simulate_investment, calculate]
