"""Fetch and build the FundLens AI fund reference datasets.

Usage (Python 3.9+, requires `pip install -r requirements-data.txt`):

    python scripts/reference_data.py fetch   # download retrievable sources into data/raw and data/documents
    python scripts/reference_data.py build   # parse local files into the CSVs under data/
    python scripts/test_ingestion.py         # repeatability + missing-manual-file tests (temporary copies only)
    python scripts/validate_data.py          # validation report (standard library only)

`build` is deterministic: the same inputs give byte-identical CSVs. Manual downloads in
data/manual_downloads/ (see MANUAL_INPUTS) take priority over automated sources; a missing manual
file gives a warning and null / top-10 fallback values, never a failure or a zero.

Every value written by `build` is parsed from a retrieved official file. Nothing is
typed in by hand except source descriptions, fund names and classifications that are
recorded in SOURCES / FUNDS below. Missing values are written as empty cells (null).

Re-running `fetch` downloads the providers' *current* files, which may have newer
effective dates than the ones recorded here. Update the dated file names in SOURCES
and DOCUMENTS when refreshing.
"""

import csv
import hashlib
import json
import re
import sys
import urllib.request
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RETRIEVAL_DATE = "2026-12-19"
USER_AGENT = "FundLens-AI-data-collection/0.1"
TICKERS = ["FXAIX", "VOO", "VTI", "QQQ", "VXUS", "VGT", "SCHD", "BND"]

# ---------------------------------------------------------------------------
# Source register. access_status: retrieved | retrieved_not_parsed | blocked | manual_download_required
# ---------------------------------------------------------------------------
SOURCES = [
    dict(source_id="INV-QQQ-HOLDINGS", fund_ticker="QQQ", provider="Invesco", source_type="provider_api_json",
         title="Invesco QQQ holdings (Invesco public holdings API used by invesco.com)",
         url="https://dng-api.invesco.com/cache/v1/accounts/en_US/shareclasses/QQQ/holdings/fund?idType=ticker&productType=ETF",
         local_path="data/raw/invesco/QQQ_holdings_2026-12-17.json", data_effective_date="2026-12-17", document_date="",
         coverage="full holdings: 106 positions incl. cash, collateral and index futures", access_status="retrieved",
         redistribution="raw file not committed; derived values pending terms-of-use review", notes=""),
    dict(source_id="INV-QQQ-SECTOR", fund_ticker="QQQ", provider="Invesco", source_type="provider_api_json",
         title="Invesco QQQ sector breakdown (Invesco public weighted-holdings API)",
         url="https://dng-api.invesco.com/cache/v1/accounts/en_US/shareclasses/QQQ/weightedHoldings/fund?idType=ticker&productType=ETF&breakdown=sector",
         local_path="data/raw/invesco/QQQ_sector_2026-11-30.json", data_effective_date="2026-11-30", document_date="",
         coverage="full sector breakdown (9 sectors)", access_status="retrieved",
         redistribution="raw file not committed; derived values pending terms-of-use review", notes="Monthly; different effective date from holdings."),
    dict(source_id="INV-QQQ-COUNTRY", fund_ticker="QQQ", provider="Invesco", source_type="provider_api_json",
         title="Invesco QQQ country breakdown (Invesco public weighted-holdings API)",
         url="https://dng-api.invesco.com/cache/v1/accounts/en_US/shareclasses/QQQ/weightedHoldings/fund?idType=ticker&productType=ETF&breakdown=country",
         local_path="data/raw/invesco/QQQ_country_2026-11-30.json", data_effective_date="2026-11-30", document_date="",
         coverage="full country breakdown (6 countries)", access_status="retrieved",
         redistribution="raw file not committed; derived values pending terms-of-use review", notes="Monthly; different effective date from holdings."),
    dict(source_id="INV-QQQ-PAGE", fund_ticker="QQQ", provider="Invesco", source_type="provider_product_page",
         title="Invesco QQQ Trust, Series 1 product page",
         url="https://www.invesco.com/us/en/financial-products/etfs/invesco-qqq-trust-series-1.html",
         local_path="data/raw/invesco/QQQ_product_page_retrieved_2026-12-19.html", data_effective_date="", document_date="",
         coverage="expense ratio (net and total), share class inception date, CUSIP", access_status="retrieved",
         redistribution="raw file not committed", notes="Expense ratio has no as-of date on the page; dated by retrieval date only."),
    dict(source_id="INV-QQQ-FACTSHEET", fund_ticker="QQQ", provider="Invesco", source_type="fact_sheet_pdf",
         title="Invesco QQQ ETF fact sheet",
         url="https://www.invesco.com/content/dam/invesco/us/en/product-documents/etf/fact-sheet/qqq-invesco-qqq-etf-fact-sheet.pdf",
         local_path="", data_effective_date="", document_date="",
         coverage="performance, top holdings, objective (expected)", access_status="manual_download_required",
         redistribution="link only", notes="Automated request returned Invesco's country/role selection page instead of the PDF. Download manually after selecting 'US / Individual investor'."),
    dict(source_id="INV-QQQ-PROSPECTUS", fund_ticker="QQQ", provider="Invesco", source_type="summary_prospectus_pdf",
         title="Invesco QQQ prospectus / summary prospectus (Fund documents section of product page)",
         url="https://www.invesco.com/us/en/financial-products/etfs/invesco-qqq-trust-series-1.html",
         local_path="", data_effective_date="", document_date="",
         coverage="objective, strategy, risks, fees", access_status="manual_download_required",
         redistribution="link only", notes="Direct PDF URL not identified within the time box. The 2025 shareholder proxy statement found by search was excluded (123 pages; not a current disclosure)."),
    dict(source_id="FID-FXAIX-QFR", fund_ticker="FXAIX", provider="Fidelity", source_type="quarterly_fund_review_pdf",
         title="Fidelity 500 Index Fund Quarterly Fund Review",
         url="https://www.fidelity.com/bin-public/060_www_fidelity_com/documents/SHDOCS/FXAIX/hosts/sh_comm_qfr.000650.RETAIL_pdf.pdf",
         local_path="data/documents/FXAIX/FXAIX_quarterly_fund_review_2026-09-30.pdf", data_effective_date="2026-09-30", document_date="2026-09-30",
         coverage="top 10 issuers with weights, market-segment (sector) weights, asset allocation, performance, gross expense ratio", access_status="retrieved",
         redistribution="PDF not committed (copyright Fidelity); link and fetch script only", notes=""),
    dict(source_id="FID-FXAIX-COMPOSITION", fund_ticker="FXAIX", provider="Fidelity", source_type="provider_product_page",
         title="Fidelity 500 Index Fund composition page",
         url="https://fundresearch.fidelity.com/mutual-funds/composition/315911750",
         local_path="", data_effective_date="", document_date="",
         coverage="composition (rendered client-side)", access_status="retrieved_not_parsed",
         redistribution="link only", notes="Page loads its data with JavaScript; no data in the static HTML."),
    dict(source_id="FID-FXAIX-SUMPRO", fund_ticker="FXAIX", provider="Fidelity", source_type="summary_prospectus_pdf",
         title="Fidelity 500 Index Fund Summary Prospectus",
         url="https://institutional.fidelity.com/app/proxy/content?literatureURL=%2FB-CU5I-U5A-SUM.PDF",
         local_path="", data_effective_date="", document_date="",
         coverage="objective, strategy, risks, fees", access_status="blocked",
         redistribution="link only", notes="TLS certificate verification failed for institutional.fidelity.com on the collection machine (verification was not disabled). Download manually in a browser."),
    dict(source_id="FID-FXAIX-HOLDINGS", fund_ticker="FXAIX", provider="Fidelity", source_type="holdings_listing_pdf",
         title="Portfolio Holdings Listing, Fidelity 500 Index Fund",
         url="https://institutional.fidelity.com/app/proxy/content?literatureURL=%2FUSEIPFA-HRMNTH.PDF",
         local_path="", data_effective_date="", document_date="",
         coverage="full holdings (expected)", access_status="blocked",
         redistribution="link only", notes="Same TLS issue as FID-FXAIX-SUMPRO. Would provide full FXAIX holdings."),
    dict(source_id="SCH-SCHD-DOCS", fund_ticker="SCHD", provider="Schwab Asset Management", source_type="provider_documents_page",
         title="Schwab U.S. Dividend Equity ETF documents page",
         url="https://www.schwabassetmanagement.com/products/schd/documents",
         local_path="", data_effective_date="", document_date="",
         coverage="fact sheet, holdings file, summary prospectus (expected)", access_status="blocked",
         redistribution="link only", notes="HTTP 403 for automated requests (documents page and holdings page). Resolved by manual download: see SCH-SCHD-HOLDINGS, SCH-SCHD-FACTSHEET, SCH-SCHD-SUMPRO and SCH-SCHD-PERF."),
    dict(source_id="SEC-EDGAR-NPORT", fund_ticker="", provider="U.S. SEC", source_type="regulatory_filing",
         title="SEC EDGAR Form N-PORT-P filings (full holdings for all eight funds)",
         url="https://www.sec.gov/edgar/search/",
         local_path="", data_effective_date="", document_date="",
         coverage="full holdings with CUSIP/ISIN, country and asset category, quarterly with a lag", access_status="blocked",
         redistribution="public record", notes="www.sec.gov returned 403: SEC requires a User-Agent with contact details. Not sent without the project owner's approval. data.sec.gov submissions API is reachable (e.g., Vanguard Index Funds, CIK 36405, latest N-PORT-P report date 2026-09-30)."),
    dict(source_id="VG-HOLDINGS-FULL", fund_ticker="", provider="Vanguard", source_type="provider_product_page",
         title="Vanguard ETF product pages, Portfolio composition tab (full holdings)",
         url="https://investor.vanguard.com/investment-products/etfs/profile/voo",
         local_path="", data_effective_date="", document_date="",
         coverage="full holdings for VOO, VTI, VXUS, VGT, BND (expected)", access_status="manual_download_required",
         redistribution="link only", notes="Holdings load client-side behind a holdings-disclaimer acceptance; not scraped. Use the page's export manually, or SEC N-PORT."),
]

# Vanguard fact sheets and summary prospectuses (retrieved).
VANGUARD = {
    # ticker: (fact sheet id, summary prospectus id, summary prospectus date, note)
    "VOO": ("F0968", "sp968", "2026-04-28", ""),
    "VTI": ("F0970", "sp970", "2026-04-28", "File begins with a supplement dated 2026-07-29 renaming the fund (Vanguard Total Stock Market ETF -> Vanguard Morningstar Total Stock Market ETF)."),
    "VXUS": ("F3369", "sp3369", "2026-02-27", ""),
    "VGT": ("F0958", "sp958", "2026-12-18", ""),
    "BND": ("F0928", "sp928", "2026-04-28", ""),
}
for t, (fs, sp, spdate, note) in VANGUARD.items():
    SOURCES.append(dict(source_id=f"VG-{t}-FACTSHEET", fund_ticker=t, provider="Vanguard", source_type="fact_sheet_pdf",
                        title=f"Vanguard {t} fact sheet", url=f"https://fund-docs.vanguard.com/{fs}.pdf",
                        local_path=f"data/documents/{t}/{t}_fact_sheet_2026-09-30.pdf", data_effective_date="2026-09-30", document_date="2026-09-30",
                        coverage="top 10 holdings, sector or bond breakdowns, expense ratio, performance, holdings count", access_status="retrieved",
                        redistribution="PDF not committed (copyright Vanguard); link and fetch script only", notes=""))
    fname = f"{t}_summary_prospectus_{spdate}" + ("_with_supplement_2026-07-29" if t == "VTI" else "") + ".pdf"
    SOURCES.append(dict(source_id=f"VG-{t}-SUMPRO", fund_ticker=t, provider="Vanguard", source_type="summary_prospectus_pdf",
                        title=f"Vanguard {t} summary prospectus", url=f"https://personal1.vanguard.com/pub/Pdf/{sp}.pdf",
                        local_path=f"data/documents/{t}/{fname}", data_effective_date="", document_date=spdate,
                        coverage="objective, strategy, principal risks, fee table, performance history", access_status="retrieved",
                        redistribution="PDF not committed (copyright Vanguard); link and fetch script only", notes=note))

# ---------------------------------------------------------------------------
# Manually downloaded inputs (sources that block automated access).
# The project owner places the files in data/manual_downloads/<TICKER>/. `build` reads them from there,
# checks the ticker and as-of date inside the file content, compares the SHA-256 with the value recorded
# here, and copies PDFs into data/documents/<TICKER>/ under dated names for RAG ingestion.
# `fetch` never downloads these. If a file is replaced with a newer version, update the entry
# (dates, checksum); `build` warns on a checksum mismatch and skips a missing file without failing.
# origin_site comes from the macOS download metadata (kMDItemWhereFroms); exact file URLs were not recorded.
# ---------------------------------------------------------------------------
SCHD_PAGE = "https://www.schwabassetmanagement.com/products/schd/documents"
MANUAL_INPUTS = [
    dict(source_id="SCH-SCHD-HOLDINGS", fund_ticker="SCHD", source_type="holdings_file_csv",
         title="Schwab U.S. Dividend Equity ETF portfolio holdings (all holdings)",
         path="data/manual_downloads/SCHD/holdings.csv", original_filename="holdings.csv", doc_dest="",
         origin_site="https://www.schwabassetmanagement.com/", data_effective_date="2026-12-17", document_date="",
         content_checks=[r"(?m)^As-Of-Date,Symbol", r"(?m)^2026-12-17,"],
         sha256="2ae28cc6e165ea5db4bea8251c830e53aea43e41749e98d19b1e627ae21d46f5",
         coverage="full holdings: 102 rows incl. money market, cash and index futures; per-holding country and sector",
         downloaded="2026-12-19"),
    dict(source_id="SCH-SCHD-FACTSHEET", fund_ticker="SCHD", source_type="fact_sheet_pdf",
         title="Schwab U.S. Dividend Equity ETF fact sheet",
         path="data/manual_downloads/SCHD/fact_sheet.pdf", original_filename="fact_sheet.pdf",
         doc_dest="data/documents/SCHD/SCHD_fact_sheet_2026-09-30.pdf",
         origin_site="https://www.schwabassetmanagement.com/", data_effective_date="2026-09-30", document_date="2026-09-30",
         content_checks=[r"All Information as of September 30, 2026", r"SCHD"],
         sha256="f3cd8b840ec1e199f050a13c310c9678ef5f2ee6c81240e1b6c45bc4252d3c4c",
         coverage="expense ratio, NAV and market price returns, top 10 holdings, GICS sector weights, fund details",
         downloaded="2026-12-19"),
    dict(source_id="SCH-SCHD-SUMPRO", fund_ticker="SCHD", source_type="summary_prospectus_pdf",
         title="Schwab U.S. Dividend Equity ETF summary prospectus",
         path="data/manual_downloads/SCHD/summary_prospectus.pdf", original_filename="summary_prospectus.pdf",
         doc_dest="data/documents/SCHD/SCHD_summary_prospectus_2026-02-27.pdf",
         origin_site="https://tools.rightprospectus.com/", data_effective_date="", document_date="2026-02-27",
         content_checks=[r"Summary Prospectus \| February 27, 2026", r"Ticker Symbol: SCHD"],
         sha256="1bf384841273c063727dd8a0debcce651bdb8966290f7405e82e8957fdcde6cf",
         coverage="objective, principal strategies, principal risks, fee table, performance",
         downloaded="2026-12-19"),
    dict(source_id="SCH-SCHD-PERF", fund_ticker="SCHD", source_type="performance_summary_pdf",
         title="Schwab ETFs Performance Summary, Monthly Performance and Fund Net Assets Report (multi-fund)",
         path="data/manual_downloads/SCHD/Fund_performance.pdf", original_filename="Fund_performance.pdf", doc_dest="",
         origin_site="https://www.schwabassetmanagement.com/", data_effective_date="2026-11-30", document_date="2026-11-30",
         content_checks=[r"As of Novemb ?er 30, 2026", r"SCHDSchwab U\.S\. Dividend Equity ETF \(NAV Returns\)"],
         sha256="ed4d9531cf2aa8fdabb5d77306647410667f72c5dc913a79aed9f6b0f6a7ae7e",
         coverage="SCHD quarter-end (2026-09-30) and month-end (2026-11-30) NAV and market price returns, expense ratio, fund net assets (2026-11-30)",
         downloaded="2026-12-19"),
]
for mi in MANUAL_INPUTS:
    mi.update(provider="Schwab Asset Management", url=SCHD_PAGE,
              url_note="url column is the provider's SCHD documents page (expected landing page), not a verified file URL")

VG_HOLDINGS = {  # ticker: (fund label inside the file, sha256)
    "VOO": ("S&P 500 ETF (VOO)", "f14aa8db363c47c0e5deffc0a7d17482d1104583e2a06a34189ded5cae3574c9"),
    "VTI": ("Morningstar Total Stock Market ETF (VTI)", "4e11f364dcb9c6b7814c46b7920f80d427f3a9dfcb76cac3d6324b3d154541f5"),
    "VGT": ("Information Technology ETF (VGT)", "61d56a094c2799444f939ff692bd262f2fc473e6390a381f034c683709dbaf3d"),
    "VXUS": ("Total International Stock ETF (VXUS)", "77f9ac4785d95fdce075cca61ee6d603e0e89e714a6b9aaea785b24a6a365b02"),
}
for t, (label, digest) in VG_HOLDINGS.items():
    MANUAL_INPUTS.append(dict(
        source_id=f"VG-{t}-HOLDINGS", fund_ticker=t, source_type="holdings_file_csv", provider="Vanguard",
        title=f"Vanguard {label} holdings details export (equity, fixed income, short-term reserves)",
        path=f"data/manual_downloads/{t}/holdings.csv", original_filename="holdings.csv", doc_dest="",
        origin_site="https://advisors.vanguard.com/", url="https://advisors.vanguard.com/",
        url_note="url column is the download origin site from file metadata, not a file URL",
        data_effective_date="2026-11-30", document_date="",
        content_checks=[re.escape(label), r"(?m)^Equity,as of 11/30/2026", r"(?m)^Short-term reserves,as of 11/30/2026"],
        sha256=digest, coverage="full holdings (all sections) with SEDOL, ticker, % of fund, sub-industry, country, market value",
        downloaded="2026-12-19"))
MANUAL_INPUTS += [
    dict(source_id="FID-FXAIX-LISTING", fund_ticker="FXAIX", source_type="holdings_listing_pdf", provider="Fidelity",
         title="Portfolio Holdings Listing, Fidelity 500 Index Fund (monthly)",
         path="data/manual_downloads/FXAIX/monthly_holding_report.pdf", original_filename="monthly_holding_report.pdf",
         doc_dest="data/documents/FXAIX/FXAIX_holdings_listing_2026-10-30.pdf",
         origin_site="https://www.actionsxchangerepository.fidelity.com/", url="https://www.actionsxchangerepository.fidelity.com/",
         url_note="url column is the download origin site from file metadata, not a file URL",
         data_effective_date="2026-10-30", document_date="2026-10-30",
         content_checks=[r"Portfolio Holdings Listing\s+Fidelity 500 Index Fund\s+as of October 30, 2026", r"FULL HOLDINGS LISTING"],
         sha256="516b8229d152620c87d0552a3690b698ee81431e6dc2eda4bd58f04c6015fe02",
         coverage="full holdings listing with market value, % of net assets, ticker, CUSIP, ISIN, SEDOL; category and top-ten totals",
         downloaded="2026-12-19"),
    dict(source_id="FID-FXAIX-SUMPRO-DL", fund_ticker="FXAIX", source_type="summary_prospectus_pdf", provider="Fidelity",
         title="Fidelity 500 Index Fund Summary Prospectus",
         path="data/manual_downloads/FXAIX/summary_prospectus.pdf", original_filename="summary_prospectus.pdf",
         doc_dest="data/documents/FXAIX/FXAIX_summary_prospectus_2026-04-29.pdf",
         origin_site="https://www.actionsxchangerepository.fidelity.com/", url="https://www.actionsxchangerepository.fidelity.com/",
         url_note="url column is the download origin site from file metadata, not a file URL",
         data_effective_date="", document_date="2026-04-29",
         content_checks=[r"500 Index Fund/FXAIX", r"Summary Prospectus\s+April 29, 2026"],
         sha256="c788435cfa250cdf514651fa5e397ef1c26fb2a60dca8a946b1a99f7be03f605",
         coverage="objective, strategy, principal risks, fee table, performance history", downloaded="2026-12-19"),
    dict(source_id="INV-QQQ-FACTSHEET-DL", fund_ticker="QQQ", source_type="fact_sheet_pdf", provider="Invesco",
         title="Invesco QQQ Trust, Series 1 fact sheet (Q3 2026; footer code 10/26, i.e., printed October 2026)",
         path="data/manual_downloads/QQQ/fact_sheet.pdf", original_filename="fact_sheet.pdf",
         doc_dest="data/documents/QQQ/QQQ_fact_sheet_2026-09-30.pdf",
         origin_site="https://www.invesco.com/", url="https://www.invesco.com/",
         url_note="url column is the download origin site from file metadata, not a file URL",
         data_effective_date="2026-09-30", document_date="",  # only a month is printed (10/26); not turned into a day
         content_checks=[r"As of September 30, 2026", r"Fund ticker\s+QQQ"],
         sha256="be3ed415e36f2af218371b513c31514d5cb75dbb471c822d757e0f02a69ec6fe",
         coverage="expense ratio, management fee, NAV and market price returns, calendar-year NAV returns, top 10 holdings, "
                  "geography and ICB sector weights (2026-09-30)", downloaded="2026-12-19"),
    dict(source_id="INV-QQQ-PROSPECTUS-DL", fund_ticker="QQQ", source_type="prospectus_pdf", provider="Invesco",
         title="Invesco QQQ Trust, Series 1 prospectus",
         path="data/manual_downloads/QQQ/prospectus.pdf", original_filename="prospectus.pdf",
         doc_dest="data/documents/QQQ/QQQ_prospectus_2026-12-18.pdf",
         origin_site="https://pex.broadridge.com/", url="https://pex.broadridge.com/",
         url_note="url column is the download origin site from file metadata (Broadridge document host), not a file URL",
         data_effective_date="", document_date="2026-12-18",
         content_checks=[r"Prospectus December 18, 2026", r"Invesco QQQ Trust"],
         sha256="4d44fab25f4bd4d761b122e416c4898d00ade8f464fe2cdc01b781885c20f13a",
         coverage="objective, strategy, risks, fee table, performance, trust structure", downloaded="2026-12-19"),
]
REDISTRIBUTION = {"Schwab Asset Management": "Schwab", "Vanguard": "Vanguard", "Fidelity": "Fidelity", "Invesco": "Invesco"}
NOT_RAG = {"SCH-SCHD-PERF": "Multi-fund report; used for SCHD rows only; not indexed for RAG.",
           "FID-FXAIX-LISTING": "Holdings table; used as structured data; not indexed for RAG."}
for mi in MANUAL_INPUTS:
    SOURCES.append(dict(source_id=mi["source_id"], fund_ticker=mi["fund_ticker"], provider=mi["provider"],
                        source_type=mi["source_type"], title=mi["title"], url=mi["url"], local_path=mi["path"],
                        data_effective_date=mi["data_effective_date"], document_date=mi["document_date"],
                        coverage=mi["coverage"], access_status="manual_download", acquisition_method="manual_download",
                        original_filename=mi["original_filename"], origin_site=mi["origin_site"],
                        provenance_gaps="exact file URL not recorded (download metadata gives origin site only); "
                                        + mi["url_note"] + "; download date from file modification time",
                        redistribution=f"file not committed (copyright {REDISTRIBUTION[mi['provider']]}); manual download required",
                        notes=NOT_RAG.get(mi["source_id"], "")))

# Earlier automated attempts that the manual downloads resolve (kept for the access history).
RESOLVED_BY = {"FID-FXAIX-SUMPRO": "FID-FXAIX-SUMPRO-DL", "FID-FXAIX-HOLDINGS": "FID-FXAIX-LISTING",
               "INV-QQQ-FACTSHEET": "INV-QQQ-FACTSHEET-DL", "INV-QQQ-PROSPECTUS": "INV-QQQ-PROSPECTUS-DL",
               "VG-HOLDINGS-FULL": "VG-VOO-HOLDINGS, VG-VTI-HOLDINGS, VG-VGT-HOLDINGS, VG-VXUS-HOLDINGS (BND not downloaded)"}
for s in SOURCES:
    if s["source_id"] in RESOLVED_BY:
        s["access_status"] = "superseded_by_manual_download"
        s["notes"] = f"Automated access failed: {s['notes']} Resolved by manual download: {RESOLVED_BY[s['source_id']]}."

# Static fund identity and classification (not financial values).
FUNDS = {
    "FXAIX": dict(fund_name="Fidelity 500 Index Fund", provider="Fidelity", vehicle="mutual fund", asset_class="equity", region_focus="US"),
    "VOO": dict(fund_name="Vanguard S&P 500 ETF", provider="Vanguard", vehicle="ETF share class of Vanguard 500 Index Fund", asset_class="equity", region_focus="US"),
    "VTI": dict(fund_name="Vanguard Morningstar Total Stock Market ETF", provider="Vanguard", vehicle="ETF share class of Vanguard Morningstar Total Stock Market Index Fund", asset_class="equity", region_focus="US"),
    "QQQ": dict(fund_name="Invesco QQQ Trust, Series 1", provider="Invesco", vehicle="ETF", asset_class="equity", region_focus="US"),
    "VXUS": dict(fund_name="Vanguard Total International Stock ETF", provider="Vanguard", vehicle="ETF share class of Vanguard Total International Stock Index Fund", asset_class="equity", region_focus="ex-US"),
    "VGT": dict(fund_name="Vanguard Information Technology ETF", provider="Vanguard", vehicle="ETF share class of Vanguard Information Technology Index Fund", asset_class="equity", region_focus="US"),
    "SCHD": dict(fund_name="Schwab U.S. Dividend Equity ETF", provider="Schwab Asset Management", vehicle="ETF", asset_class="equity", region_focus="US"),
    "BND": dict(fund_name="Vanguard Total Bond Market ETF", provider="Vanguard", vehicle="ETF share class of Vanguard Total Bond Market Index Fund", asset_class="fixed_income", region_focus="US"),
}

PCT_LINE = re.compile(r"^(?P<label>.*?\S)\s+(?P<value>-?\d+(?:\.\d+)?)\s*%\s*$")


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def pdf_text(path, write_txt=True):
    import pypdf  # imported lazily so `fetch` works without it
    reader = pypdf.PdfReader(str(path))
    text = "\n".join((p.extract_text() or "") for p in reader.pages)
    if write_txt:  # extracted text next to the PDF, for later RAG ingestion (not committed)
        path.with_suffix(".txt").write_text(text, encoding="utf-8")
    return text, len(reader.pages)


def section(lines, start_pattern, max_rows=40):
    """Rows of 'Label 12.3 %' that follow the first line matching start_pattern."""
    for i, line in enumerate(lines):
        if re.search(start_pattern, line, re.I):
            rows = []
            for nxt in lines[i + 1:i + 1 + max_rows]:
                m = PCT_LINE.match(nxt.strip())
                if m and re.match(r"(?i)^top ten as", m.group("label")):
                    break  # summary line, not a holding or category
                if not m:
                    if rows:
                        break
                    continue
                rows.append((m.group("label").strip(), float(m.group("value"))))
            return rows
    return []


def first(pattern, text, group=1):
    m = re.search(pattern, text, re.M)
    return m.group(group) if m else ""


def iso_from_long(date_text):
    months = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August",
                                           "September", "October", "November", "December"], 1)}
    m = re.match(r"(\w+) (\d{1,2}), (\d{4})", date_text.strip())
    return f"{m.group(3)}-{months[m.group(1)]:02d}-{int(m.group(2)):02d}" if m else ""


def write_csv(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: ("" if r.get(k) is None else r.get(k)) for k in fields})
    print(f"wrote {path.relative_to(ROOT)} ({len(rows)} rows)")


def issuer_from_security(name):
    """Derived issuer name: strip share-class suffixes such as ' Class A'."""
    return re.sub(r"(?i)\s+Class\s+[A-Z]$", "", name).strip()


PERIODS7 = ["3m", "ytd", "1y", "3y", "5y", "10y", "since_inception"]


def set_returns(m, kind, values, periods=PERIODS7):
    """kind is 'nav' or 'market'. Only sets a value when the source reports one."""
    for p, v in zip(periods, values):
        if v is not None:
            m[f"{kind}_return_{p}_pct"] = v


def sha256_of(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_manual_input(mi):
    """Return (path, text) for a manual input after content and checksum checks; None if absent."""
    path = ROOT / mi["path"]
    if not path.exists():
        print(f"WARNING: manual input missing: {mi['path']} ({mi['source_id']}); its data will be null")
        return None
    digest = sha256_of(path)
    if digest != mi["sha256"]:
        print(f"WARNING: {mi['path']} checksum {digest[:12]}... differs from recorded {mi['sha256'][:12]}...; "
              "update MANUAL_INPUTS (dates, checksum) after verifying the new file")
    if path.suffix.lower() == ".pdf":
        text, pages = pdf_text(path, write_txt=False)  # never write into data/manual_downloads
    else:
        text, pages = path.read_text(encoding="utf-8-sig"), ""
    for pattern in mi["content_checks"]:
        if not re.search(pattern, text):
            raise SystemExit(f"{mi['path']}: content check failed ({pattern!r}); wrong or changed file")
    if mi["doc_dest"]:
        dest = ROOT / mi["doc_dest"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(path.read_bytes())
        pdf_text(dest)  # extracted text next to the RAG copy
    return path, text, pages, digest


def money(text):
    """'$1,234.50' / '-$5.00' -> float; anything else -> None."""
    t = (text or "").strip().replace(",", "")
    m_ = re.fullmatch(r"(-)?\$(-)?(\d+(?:\.\d+)?)", t)
    return (-1 if (m_.group(1) or m_.group(2)) else 1) * float(m_.group(3)) if m_ else None


def blank(v):
    return "" if v in (None, "---", "--") else v.strip()


def parse_vanguard_holdings(text, t, src):
    """Section-aware parse of a Vanguard 'Holdings details' CSV export.

    The file has title lines, then sections ('Equity', 'Fixed income', 'Short-term reserves'), each with
    its own 'as of' date and header row, then disclosure footers. Weights are '% of fund' as reported
    (rounded to 0.01; '<0.01%' -> weight_pct null, reported text kept). Market values are the whole
    fund's (all share classes), so mv_share_of_listed_pct = MV / sum of MV of every listed position in
    the file. That denominator is the listed positions, not total net assets (net other assets are not listed).
    """
    rows, sec, date, hdr = [], None, None, None
    for r in csv.reader(text.splitlines()):
        if len(r) == 2 and re.fullmatch(r"as of \d\d/\d\d/\d{4}", r[1] or ""):
            sec, date, hdr = r[0], r[1][6:], None
            continue
        if len(r) > 3 and r[1] == "SEDOL":
            hdr = r
            continue
        if hdr and len(r) == len(hdr) and r[0] == "" and any(r[1:]):
            rows.append(dict(zip(hdr, r), _section=sec, _date=date))
    if not rows:
        raise SystemExit(f"{src}: no holdings rows parsed")
    total_mv = sum(money(r["MARKET VALUE*"]) or 0 for r in rows)
    scheme_note = {"GICS": "file footnote cites GICS", "ICB": "file footnote cites ICB, but values resemble GICS sub-industry names: scheme unverified"}
    footer_scheme = "GICS" if "Global Industry Classification Standard" in text else ("ICB" if "Industry Classification Benchmark" in text else "")
    out = []
    for r in rows:
        name, tick, sec = r["HOLDINGS"].strip(), blank(r["TICKER"]), r["_section"]
        if sec == "Equity":
            if re.search(r"-\s*CVR\b", name):
                ac, st = "other", "contingent value right"
            elif re.search(r"/WS$", tick) or re.search(r"\bWARRANTS?\b", name, re.I):
                ac, st = "other", "warrant"
            elif re.search(r"\bRIGHTS?\b|\bRTS\b", name):
                ac, st = "other", "right"
            elif re.search(r"-?PREF\b|\bPFD\b", name + " " + tick):
                ac, st = "equity", "preferred stock"
            else:
                ac, st = "equity", "equity" + ("" if blank(r.get("SECURITYDEPOSITORYRECEIPTTYPE")) == "" else f" ({r['SECURITYDEPOSITORYRECEIPTTYPE']})")
        elif sec == "Fixed income":
            ac, st = "bond", "bond"
        elif sec == "Short-term reserves":
            if name.startswith("Synthetic Cash"):
                ac, st = "cash", "synthetic cash (provider label)"
            elif re.fullmatch(r"[A-Z]{3}", tick or "") and not re.search(r"\d", name):
                ac, st = "cash", "currency balance"
            else:
                ac, st = "cash", "short-term reserve (cash management vehicle; provider code)"
        else:
            ac, st = "other", sec
        rep = r["% OF FUNDS*"].strip()
        w = float(rep.rstrip("%")) if re.fullmatch(r"-?\d+(\.\d+)?%", rep) else None
        mv = money(r["MARKET VALUE*"])
        notes = []
        if rep.startswith("<"):
            notes.append("weight reported as <0.01%; weight_pct null")
        if sec == "Fixed income":
            notes.append(f"face {r.get('FACEAMOUNT', '')}; coupon {r.get('COUPONYIELD', '')}; maturity {r.get('MATURITY DATE', '')}")
        out.append(dict(fund_ticker=t, holding_level="security", holding_name=name,
                        issuer_name=name if ac == "equity" else "", security_ticker=tick, cusip="",
                        sedol=blank(r["SEDOL"]), isin="", security_type=st, asset_class=ac,
                        weight_pct=w, weight_reported=rep, weight_basis="pct_of_fund_as_reported",
                        market_value_usd=mv if mv is not None else "",
                        mv_share_of_listed_pct=round(mv / total_mv * 100, 6) if mv is not None and total_mv else "",
                        sector="", sector_scheme="", sub_industry=blank(r.get("SUB-INDUSTRY", "")),
                        sub_industry_scheme=("Vanguard holdings file: " + scheme_note.get(footer_scheme, "scheme not stated in file"))
                        if blank(r.get("SUB-INDUSTRY", "")) else "",
                        country=blank(r.get("COUNTRY", "")), provider_category=sec, coverage="full",
                        effective_date=iso_from_slash(r["_date"]), source_id=src, notes="; ".join(notes)))
    return out, total_mv


def iso_from_slash(d):
    mm, dd, yy = d.split("/")
    return f"{yy}-{mm}-{dd}"


FXAIX_ROW = re.compile(r"^(?P<name>.+?) \$(?P<mv>[\d,]+) (?P<pct>\d+\.\d{3})%(?: (?P<ids>.*))?$")


def parse_fxaix_listing(text, src):
    """Parse the FULL HOLDINGS LISTING table of the Fidelity Portfolio Holdings Listing PDF text.

    Row: 'Name $MV pct% [TICKER] [CUSIP] [ISIN] [SEDOL]' (identifiers may be missing). Category headers
    ('Domestic Equities', 'Developed Markets', 'Cash and Other Securities') precede their rows and end with
    '<Category> Total: $X Y%'. Returns rows plus the document's category and top-ten totals for verification.
    """
    as_of = iso_from_long(first(r"as of (\w+ \d{1,2}, \d{4})", text))
    lines = text.splitlines()
    start = next(i for i, l in enumerate(lines) if l.strip() == "FULL HOLDINGS LISTING")
    cats = ["Domestic Equities", "Developed Markets", "Emerging Markets", "Cash and Other Securities"]
    cat, rows, totals = None, [], {}
    for l in lines[start + 1:]:
        s = l.strip()
        if s in cats:
            cat = s
            continue
        mt = re.match(r"^(.+?) Total: \$([\d,]+) (\d+\.\d)%$", s)
        if mt:
            totals[mt.group(1)] = (float(mt.group(2).replace(",", "")), float(mt.group(3)))
            continue
        mr = FXAIX_ROW.match(s)
        if mr and cat:
            ids = (mr.group("ids") or "").split()
            isin = next((x for x in ids if re.fullmatch(r"[A-Z]{2}[A-Z0-9]{9}\d", x)), "")
            cusip = next((x for x in ids if re.fullmatch(r"[0-9A-Z]{8}\d", x) and x != isin), "")
            sedol = ids[-1] if ids and re.fullmatch(r"[0-9B-DF-HJ-NP-TV-Z]{6}\d", ids[-1]) and ids[-1] not in (isin, cusip) else ""
            tick = ids[0] if ids and ids[0] not in (isin, cusip, sedol) else ""
            rows.append(dict(name=mr.group("name"), mv=float(mr.group("mv").replace(",", "")), pct=float(mr.group("pct")),
                             ticker=tick, cusip=cusip, isin=isin, sedol=sedol, category=cat))
    top_total = re.search(r"Top Ten Holdings Total: \$([\d,]+) (\d+\.\d)%", text)
    top = re.findall(r"(?m)^(.+?) \$([\d,]+) (\d+\.\d)%$", text.split("FULL HOLDINGS LISTING")[0].split("TOP TEN HOLDINGS")[-1])
    out = []
    for r in rows:
        if r["category"] == "Cash and Other Securities":
            if "Treasury" in r["name"]:
                ac, st = "bond", "U.S. Treasury bill"
            elif "Cash Central Fund" in r["name"]:
                ac, st = "cash", "money market fund (affiliated cash management fund)"
            else:
                ac, st = "cash", "cash collateral"
        else:
            ac, st = "equity", "equity"
        out.append(dict(fund_ticker="FXAIX", holding_level="security", holding_name=r["name"],
                        issuer_name=issuer_from_security(r["name"]) if ac == "equity" else "",
                        security_ticker=r["ticker"], cusip=r["cusip"], sedol=r["sedol"], isin=r["isin"],
                        security_type=st, asset_class=ac, weight_pct=r["pct"], weight_reported=f"{r['pct']:.3f}%",
                        weight_basis="pct_of_net_assets", market_value_usd=r["mv"], mv_share_of_listed_pct="",
                        sector="", sector_scheme="", sub_industry="", sub_industry_scheme="",
                        country="", provider_category=r["category"], coverage="full", effective_date=as_of, source_id=src,
                        notes=("issuer_name derived by removing share-class suffix" if ac == "equity" and issuer_from_security(r["name"]) != r["name"] else "")))
    checks = []
    for c, (mv, pct) in totals.items():
        got = [r for r in rows if r["category"] == c]
        checks.append(dict(fund_ticker="FXAIX", source_id=src, check=f"category '{c}' market value total (USD)",
                           document_value=mv, extracted_value=sum(r["mv"] for r in got), tolerance=len(got),
                           notes=f"{len(got)} rows; document category weight {pct}%; tolerance $1 per row (rows are rounded to whole dollars)"))
        checks.append(dict(fund_ticker="FXAIX", source_id=src, check=f"category '{c}' weight total (%)",
                           document_value=pct, extracted_value=round(sum(r["pct"] for r in got), 3), tolerance=0.06,
                           notes="document total rounded to 0.1; rows rounded to 0.001"))
    if top_total:
        top_mv = sorted((r["mv"] for r in rows), reverse=True)[:10]
        checks.append(dict(fund_ticker="FXAIX", source_id=src, check="top ten market value total (USD)",
                           document_value=float(top_total.group(1).replace(",", "")), extracted_value=sum(top_mv), tolerance=0,
                           notes=f"document top ten weight {top_total.group(2)}%; {len(top)} top-ten rows in document"))
    return out, as_of, checks


NAME_SUFFIX = {"INC", "CORP", "CORPORATION", "CO", "COMPANY", "LTD", "PLC", "NV", "AG", "INCORPORATED", "THE", "SA", "SE", "LLC"}
KEY_PRIORITY = ["FXAIX", "VOO", "VTI", "VGT", "QQQ", "SCHD", "VXUS"]  # whose issuer name wins for a shared security_key


def norm_name(name):
    words = re.sub(r"[^A-Z0-9& ]", " ", issuer_from_security(name).upper()).split()
    while words and (words[-1] in NAME_SUFFIX or words[-1] == "&"):
        words.pop()
    return " ".join(words)


def assign_keys(holdings):
    """security_key: identifies one security across providers; issuer_key: groups share classes of one issuer.

    US-listed funds: security_key = TICKER:<ticker with . / and space unified> (tickers verified against
    FXAIX/Vanguard SEDOL and FXAIX/QQQ CUSIP in validate_data.py). VXUS and rows without a ticker: SEDOL:<sedol>.
    issuer_key = normalized issuer name (share-class suffix and legal suffixes removed) taken from the first
    fund in KEY_PRIORITY that lists the same security_key, so the same company gets one key across providers.
    Only equity rows get keys. Ranks are assigned per fund by weight, then market value, then name.
    """
    for r in holdings:
        r["security_key"] = r["issuer_key"] = ""
        if r["asset_class"] != "equity":
            continue
        tick = (r.get("security_ticker") or "").upper()
        if r["fund_ticker"] != "VXUS" and tick and tick != "---":
            r["security_key"] = "TICKER:" + re.sub(r"[./ ]", ".", tick)
        elif r.get("sedol"):
            r["security_key"] = "SEDOL:" + r["sedol"]
    canon = {}
    for t in KEY_PRIORITY:
        for r in holdings:
            if r["fund_ticker"] == t and r["security_key"] and r["security_key"] not in canon and r["holding_level"] == "security":
                canon[r["security_key"]] = norm_name(r["issuer_name"] or r["holding_name"])
    for r in holdings:
        if r["asset_class"] == "equity":
            r["issuer_key"] = canon.get(r["security_key"]) or norm_name(r["issuer_name"] or r["holding_name"])
    # VXUS (SEDOL-keyed, non-US listings) joins a US-fund issuer only when the ticker (ignoring '*') or the full name
    # including its legal form agrees; a bare name match (e.g., Pfizer Ltd, India vs Pfizer Inc) gets a country-qualified key.
    strict = lambda n: " ".join(re.sub(r"[^A-Z0-9& ]", " ", issuer_from_security(n).upper()).split())
    us_side = defaultdict(set)
    for r in holdings:
        if r["asset_class"] == "equity" and r["fund_ticker"] != "VXUS":
            us_side[r["issuer_key"]].update({"T:" + (r["security_ticker"] or "").rstrip("*"), "N:" + strict(r["holding_name"])})
    for r in holdings:
        if r["asset_class"] == "equity" and r["fund_ticker"] == "VXUS" and r["issuer_key"] in us_side:
            mine = {"T:" + (r["security_ticker"] or "").rstrip("*"), "N:" + strict(r["holding_name"])}
            if not mine & us_side[r["issuer_key"]]:
                r["issuer_key"] = f"{r['issuer_key']} [{r['country'] or '?'}]"
                r["notes"] = "; ".join(x for x in [r["notes"], "issuer_key country-qualified: name matches a US-fund issuer "
                                                   "but ticker and legal name differ"] if x)
    by_fund = defaultdict(list)
    for r in holdings:
        by_fund[r["fund_ticker"]].append(r)
    for t, rows in by_fund.items():
        if all(r.get("rank") for r in rows):
            continue
        rows.sort(key=lambda r: (-(r["weight_pct"] if isinstance(r["weight_pct"], (int, float)) else -1),
                                 -(r["market_value_usd"] if isinstance(r.get("market_value_usd"), (int, float)) else 0),
                                 r["holding_name"], r.get("sedol") or "", r.get("security_ticker") or ""))
        for i, r in enumerate(rows, 1):
            r["rank"] = i
    holdings[:] = [r for t in TICKERS for r in sorted(by_fund.get(t, []), key=lambda r: r["rank"])]


ID_FIELDS = ("cusip", "isin", "sedol", "figi")  # licensed security identifiers: kept out of distributable files


def distributable(r):
    d = {k: v for k, v in r.items() if k not in ID_FIELDS}
    if str(d.get("security_key", "")).startswith("SEDOL:"):
        d["security_key"] = "SID:" + hashlib.sha256(d["security_key"].encode()).hexdigest()[:16]
    return d


def write_profiles(meta, sectors, geography, holdings):
    """Write data/knowledge/<TICKER>.md: distributable fund profile cards for RAG.

    Built only from the structured facts above (no provider text is copied). Every fact line names its
    source_id and date. These cards stand in for the provider documents when those are not available.
    """
    out_dir = DATA / "knowledge"
    out_dir.mkdir(exist_ok=True)
    by_id = {s_["source_id"]: s_ for s_ in SOURCES}
    def cite(sid):
        s_ = by_id.get(sid, {})
        return f"[{sid}; {s_.get('url', '')}]" if sid else ""
    for t in TICKERS:
        m = meta[t]
        lines = [f"---", f"ticker: {t}", f"provider: {m['provider']}", "doc_type: fund_profile_card (derived, distributable)",
                 f"effective_date: {m.get('expense_ratio_as_of') or ''}", "generated_by: scripts/reference_data.py build", "---", "",
                 f"# {m['fund_name']} ({t})", "",
                 "> Derived summary generated from FundLens structured data. Not a provider document. "
                 "Facts carry their own source and date; see data/sources.csv.", "",
                 "## Fund facts", "",
                 f"- Vehicle: {m['vehicle']}; asset class: {m['asset_class']}; region focus: {m['region_focus']}.",
                 f"- Benchmark: {m.get('benchmark') or 'not recorded'}. Inception: {m.get('inception_date') or 'not recorded'}.",
                 f"- Expense ratio: {m.get('expense_ratio_pct') or 'unknown'}% ({m.get('expense_ratio_type', '')}), as of "
                 f"{m.get('expense_ratio_as_of') or 'undated'} {cite(m.get('expense_ratio_source_id'))}.",
                 ]
        if m.get("prospectus_total_expense_pct"):
            lines.append(f"- Prospectus fee table total annual operating expenses: {m['prospectus_total_expense_pct']}% "
                         f"(prospectus dated {m.get('prospectus_date')}) {cite(m.get('prospectus_source_id'))}.")
        lines += ["", "## Performance (historical, not a forecast)", ""]
        if m.get("nav_return_1y_pct"):
            for kind in ("nav", "market"):
                vals = [f"{p} {m.get(f'{kind}_return_{p}_pct')}%" for p in PERIODS7 if m.get(f"{kind}_return_{p}_pct") not in (None, "")]
                if vals:
                    lines.append(f"- {'NAV' if kind == 'nav' else 'Market price'} total returns as of {m['performance_as_of']}: "
                                 + ", ".join(vals) + f" {cite(m.get('performance_source_id'))}.")
            lines.append(f"- Basis: {m.get('performance_basis', '')}.")
        else:
            lines.append("- Not available in the collected data.")
        lines += ["", "## Holdings", ""]
        h = [r for r in holdings if r["fund_ticker"] == t]
        if h:
            eq = [r for r in h if r["asset_class"] == "equity"]
            lines.append(f"- {len(h)} holdings rows ({len(eq)} equity) as of {m.get('holdings_as_of')}, coverage {m['holdings_coverage']} "
                         f"{cite(m.get('holdings_source_id', '').split(',')[0])}.")
            iss = defaultdict(float)
            for r in eq:
                if isinstance(r["weight_pct"], (int, float)):
                    iss[r["issuer_name"] or r["holding_name"]] += r["weight_pct"]
            top = sorted(iss.items(), key=lambda kv: (-kv[1], kv[0]))[:10]
            lines.append("- Largest issuers by reported weight: " + "; ".join(f"{n} {w:.2f}%" for n, w in top) + ".")
        else:
            lines.append("- No holdings collected (bond fund breakdowns only)." if t == "BND" else "- No holdings collected.")
        lines += ["", "## Breakdowns", ""]
        for r in [x for x in sectors if x["fund_ticker"] == t][:15]:
            lines.append(f"- {r['breakdown_type']} ({r['classification_scheme']}): {r['category']} {r['weight_pct']}% "
                         f"as of {r['effective_date']} [{r['source_id']}].")
        geo = sorted([x for x in geography if x["fund_ticker"] == t], key=lambda x: -float(x["weight_pct"]))[:8]
        for r in geo:
            lines.append(f"- {r['breakdown_type']}: {r['region_or_country']} {float(r['weight_pct']):.2f}% ({r['weight_basis']}) "
                         f"as of {r['effective_date']} [{r['source_id']}].")
        (out_dir / f"{t}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote data/knowledge/ ({len(TICKERS)} fund profile cards)")


# ---------------------------------------------------------------------------
# fetch
# ---------------------------------------------------------------------------
def fetch():
    for s in SOURCES:
        if s["access_status"] != "retrieved" or not s["local_path"]:
            print(f"skip   {s['source_id']}: {s['access_status']}")
            continue
        dest = ROOT / s["local_path"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(s["url"], headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=60) as resp:
            dest.write_bytes(resp.read())
        print(f"saved  {s['source_id']} -> {s['local_path']}")


# ---------------------------------------------------------------------------
# build
# ---------------------------------------------------------------------------
def build():
    meta, holdings, sectors, geography, documents, checks = {}, [], [], [], [], []
    for t in TICKERS:
        meta[t] = dict(fund_ticker=t, **FUNDS[t])
    manual = {mi["source_id"]: mi for mi in MANUAL_INPUTS}
    loaded = {sid: load_manual_input(mi) for sid, mi in sorted(manual.items())}

    # ---- Vanguard fact sheets and summary prospectuses ----
    for t in VANGUARD:
        fs_src = f"VG-{t}-FACTSHEET"
        text, pages = pdf_text(ROOT / next(s["local_path"] for s in SOURCES if s["source_id"] == fs_src))
        lines = text.splitlines()
        as_of = iso_from_long(first(r"^As of (\w+ \d{1,2}, \d{4})", text))
        nav = [float(x) for x in re.findall(r"-?\d+\.\d+", first(r"^Net asset value \(NAV\) return(.*)$", text))]
        mkt = [float(x) for x in re.findall(r"-?\d+\.\d+", first(r"^Market price return(.*)$", text))]
        m = meta[t]
        m.update(
            benchmark=first(r"^Benchmark (.+?)\s*$", text),
            expense_ratio_pct=first(r"^Expense ratio\s+\d\s+(\d+\.\d+)%", text),
            expense_ratio_type="expense ratio as reported in most recent prospectus (fact sheet)",
            expense_ratio_as_of=as_of, expense_ratio_source_id=fs_src,
            inception_date=first(r"^Inception date (\d{4}-\d{2}-\d{2})", text),
            share_class_net_assets_musd=first(r"^ETF total net assets \$([\d,]+) million", text).replace(",", ""),
            fund_total_net_assets_musd=first(r"^Fund total net assets \$([\d,]+) million", text).replace(",", ""),
            holdings_count=first(r"^Number of (?:stocks|bonds) ([\d,]+)", text).replace(",", ""),
            holdings_count_as_of=as_of,
            performance_as_of=as_of, performance_basis="total return, pre-tax, net of expenses; periods over 1 year annualized; market price = official closing price",
            performance_source_id=fs_src,
        )
        if len(nav) == 7:
            set_returns(m, "nav", nav)
        if len(mkt) == 7:
            set_returns(m, "market", mkt)
        # summary prospectus fee table cross-check
        sp_src = f"VG-{t}-SUMPRO"
        sp_path = ROOT / next(s["local_path"] for s in SOURCES if s["source_id"] == sp_src)
        sp_text, sp_pages = pdf_text(sp_path)
        m["prospectus_total_expense_pct"] = first(r"T\s?otal Annual Fund Operating Expenses\s+(\d+\.\d+)%", sp_text)
        m["prospectus_date"] = next(s["document_date"] for s in SOURCES if s["source_id"] == sp_src)
        m["prospectus_source_id"] = sp_src

        scheme = "GICS" if "Global Industry Classification Standard" in text else ("ICB" if "Industry Classification Benchmark" in text else "")
        vg_full = loaded.get(f"VG-{t}-HOLDINGS")
        if vg_full:
            rows, total_mv = parse_vanguard_holdings(vg_full[1], t, f"VG-{t}-HOLDINGS")
            holdings.extend(rows)
            m["holdings_listed_market_value_usd"] = round(total_mv, 2)
            eq = [r for r in rows if r["asset_class"] == "equity"]
            eq_mv = sum(r["market_value_usd"] for r in eq if r["market_value_usd"] != "")
            by_country = defaultdict(float)
            for r in eq:
                if r["market_value_usd"] != "":
                    by_country[r["country"] or "(not reported)"] += r["market_value_usd"]
            for c, v in sorted(by_country.items(), key=lambda kv: (-kv[1], kv[0])):
                geography.append(dict(fund_ticker=t, breakdown_type="country", region_or_country=c,
                                      weight_pct=round(v / eq_mv * 100, 6), weight_basis="pct_of_listed_equity_market_value",
                                      coverage="full", effective_date=rows[0]["effective_date"], source_id=f"VG-{t}-HOLDINGS",
                                      notes="Derived: market value of equity-section rows by the file's COUNTRY code / total equity-section market value. "
                                            "Not % of net assets; excludes cash, bonds and other sections."))
            checks.append(dict(fund_ticker=t, source_id=f"VG-{t}-HOLDINGS", check="equity rows reported weight sum (%), rows with a numeric weight",
                               document_value="", extracted_value=round(sum(r["weight_pct"] for r in eq if r["weight_pct"] is not None), 2),
                               tolerance="", notes=f"{sum(r['weight_pct'] is None for r in eq)} equity rows reported as <0.01% (null)"))
        if FUNDS[t]["asset_class"] == "equity" and not vg_full:
            top = section(lines, r"^Ten largest holdings and % of total net assets")
            for rank, (name, w) in enumerate(top, 1):
                holdings.append(dict(fund_ticker=t, holding_level="issuer", rank=rank, holding_name=name, issuer_name=name,
                                     security_ticker="", cusip="", security_type="common stock (issuer total as reported)",
                                     asset_class="equity", weight_pct=w, weight_basis="pct_of_total_net_assets",
                                     sector="", sector_scheme="", country="", coverage="top_10_only",
                                     effective_date=as_of, source_id=fs_src,
                                     notes="Excludes temporary cash investments and equity index products (per source)."))
        if FUNDS[t]["asset_class"] == "equity":
            m["top10_weight_pct"] = first(r"^Top ten as % of total net assets ([\d.]+)%", text)
            m["top10_as_of"] = as_of
            sec = section(lines, r"^Sector Diversification")
            level, sch = "sector", scheme
            if not sec:
                sec = section(lines, r"^Subindustry diversification as % of common stock")
                level, sch = "sub_industry", "GICS"
            for name, w in sec:
                note = "Label truncated in source PDF text." if name.endswith("Periphera") else ""
                sectors.append(dict(fund_ticker=t, asset_class="equity", breakdown_type=level, classification_scheme=sch,
                                    category=name, weight_pct=w,
                                    weight_basis="pct_of_common_stock" if level == "sub_industry" else "pct_of_fund_as_reported",
                                    effective_date=as_of, source_id=fs_src, notes=note))
            for name, w in ([] if vg_full else section(lines, r"^Ten largest market allocations as % of common stock")):
                geography.append(dict(fund_ticker=t, breakdown_type="country", region_or_country=name, weight_pct=w,
                                      weight_basis="pct_of_common_stock", coverage="top_10_countries_only",
                                      effective_date=as_of, source_id=fs_src, notes=""))
        else:  # BND: bond-specific breakdowns only; no equity sector or company-overlap fields
            for header, btype in [(r"^Distribution by issuer", "fixed_income_issuer_type"),
                                  (r"^Distribution by credit quality", "credit_quality"),
                                  (r"^Dist(?:r)?ibution by effective maturity", "effective_maturity")]:
                for name, w in section(lines, header):
                    sectors.append(dict(fund_ticker=t, asset_class="fixed_income", breakdown_type=btype,
                                        classification_scheme="Vanguard fact sheet", category=name, weight_pct=w,
                                        weight_basis="pct_of_fund_as_reported", effective_date=as_of, source_id=fs_src,
                                        notes="Bond breakdown; not an equity sector."))
            m["average_duration_years"] = first(r"^Average duration \d\s+([\d.]+) years", text)
            m["average_effective_maturity_years"] = first(r"^Average effective maturity \d\s+([\d.]+) years", text)
        for src, path, pg in [(fs_src, ROOT / f"data/documents/{t}/{t}_fact_sheet_2026-09-30.pdf", pages), (sp_src, sp_path, sp_pages)]:
            documents.append((src, path, pg))

    # ---- Fidelity FXAIX quarterly fund review ----
    src = "FID-FXAIX-QFR"
    path = ROOT / "data/documents/FXAIX/FXAIX_quarterly_fund_review_2026-09-30.pdf"
    text, pages = pdf_text(path)
    documents.append((src, path, pages))
    lines = text.splitlines()
    as_of = iso_from_long(first(r"AS OF ([A-Z]+ \d{1,2}, \d{4})", text).title())
    vals = [float(x) for x in re.findall(r"-?\d+\.\d+", first(r"Gross Expense Ratio:(.*)$", text))]
    inc = first(r"Fund inception date: (\d\d)/(\d\d)/(\d{4})", text, 0)
    m = meta["FXAIX"]
    m.update(benchmark="S&P 500 Index" if "S&P 500 Index" in text else "",
             expense_ratio_type="gross expense ratio from most recent prospectus (quarterly fund review)",
             expense_ratio_as_of=as_of, expense_ratio_source_id=src,
             inception_date=(lambda d: f"{d[2]}-{d[0]}-{d[1]}")(re.findall(r"\d+", inc)) if inc else "",
             holdings_count=first(r"Total Number of Holdings (\d+)", text), holdings_count_as_of=as_of,
             issuer_count=first(r"Total Number of Issuers (\d+)", text),
             performance_as_of=as_of, performance_basis="mutual fund total return (NAV based; no market price); periods over 1 year annualized; 10-year figure is 10 Year/LOF",
             performance_source_id=src,
             top10_weight_pct=first(r"10 Largest Issuers as a % of Net Assets ([\d.]+)%", text))
    if vals:
        m["expense_ratio_pct"] = vals[0]
        set_returns(m, "nav", vals[1:7], PERIODS7[:6])
    # Sector lookup from the '10 LARGEST HOLDINGS' table (security level, sectors but no weights).
    # Matched to the issuer table by exact upper-case issuer name only; unmatched issuers keep a null sector.
    seg_of = {}
    i0 = next((i for i, l in enumerate(lines) if l.strip() == "10 LARGEST HOLDINGS"), None)
    segments = ["Information Technology", "Communication Services", "Consumer Discretionary", "Health Care",
                "Financials", "Industrials", "Consumer Staples", "Energy", "Utilities", "Materials", "Real Estate"]
    if i0 is not None:
        for l in lines[i0 + 2:i0 + 14]:
            for sname in segments:
                if l.strip().endswith(" " + sname):
                    sec_name = l.strip()[: -len(sname)].strip()
                    seg_of[issuer_from_security(sec_name).upper()] = sname
    m["top10_as_of"] = as_of  # top10_weight_pct above is the QFR's 10 largest issuers (2026-09-30)
    fx = loaded.get("FID-FXAIX-LISTING")
    if fx:
        rows, fx_as_of, fx_checks = parse_fxaix_listing(fx[1], "FID-FXAIX-LISTING")
        holdings.extend(rows)
        checks.extend(fx_checks)
        m["holdings_listed_market_value_usd"] = round(sum(r["market_value_usd"] for r in rows), 2)
        documents.append(("FID-FXAIX-LISTING", ROOT / manual["FID-FXAIX-LISTING"]["doc_dest"], fx[2]))
        for c in ("Domestic Equities", "Developed Markets"):
            got = [r for r in rows if r["provider_category"] == c]
            if got:
                geography.append(dict(fund_ticker="FXAIX", breakdown_type="listing_category", region_or_country=c,
                                      weight_pct=round(sum(r["weight_pct"] for r in got), 3), weight_basis="pct_of_net_assets",
                                      coverage="full", effective_date=fx_as_of, source_id="FID-FXAIX-LISTING",
                                      notes="Derived: sum of listed security weights in the listing's category. Category is Fidelity's "
                                            "domestic/developed-market grouping, not a country of risk."))
    sp = loaded.get("FID-FXAIX-SUMPRO-DL")
    if sp:
        m.update(prospectus_total_expense_pct=first(r"Total annual operating expenses\s+(\d+\.\d+)%", sp[1]),
                 prospectus_date=manual["FID-FXAIX-SUMPRO-DL"]["document_date"], prospectus_source_id="FID-FXAIX-SUMPRO-DL")
        documents.append(("FID-FXAIX-SUMPRO-DL", ROOT / manual["FID-FXAIX-SUMPRO-DL"]["doc_dest"], sp[2]))
    i_top = next(i for i, l in enumerate(lines) if "10 LARGEST HOLDINGS BY ISSUER" in l)
    rank = 0
    for l in ([] if fx else lines[i_top + 1:i_top + 20]):
        mm_ = re.match(r"^([A-Z0-9.&' ,-]+?)\s+(\d+\.\d+)%$", l.strip())
        if mm_:
            rank += 1
            name = mm_.group(1).strip()
            sector = seg_of.get(name.upper(), "")
            holdings.append(dict(fund_ticker="FXAIX", holding_level="issuer", rank=rank, holding_name=name, issuer_name=name,
                                 security_ticker="", cusip="", security_type="equity issuer total", asset_class="equity",
                                 weight_pct=float(mm_.group(2)), weight_basis="pct_of_net_assets",
                                 sector=sector, sector_scheme="Fidelity market segment (GICS sectors)" if sector else "",
                                 country="", coverage="top_10_only", effective_date=as_of, source_id=src,
                                 notes="Issuer level: combines share classes (e.g., Alphabet Class A and C)."))
        elif rank:
            break
    i_seg = next(i for i, l in enumerate(lines) if l.strip() == "MARKET-SEGMENT DIVERSIFICATION")
    for l in lines[i_seg + 1:i_seg + 25]:
        mm_ = re.match(r"^(.+?)\s+(\d+\.\d+)%\s+(?:\d+\.\d+%|--)$", l.strip())
        if mm_:
            sectors.append(dict(fund_ticker="FXAIX", asset_class="equity", breakdown_type="sector",
                                classification_scheme="Fidelity market segment (GICS sectors)", category=mm_.group(1),
                                weight_pct=float(mm_.group(2)), weight_basis="pct_of_fund_as_reported",
                                effective_date=as_of, source_id=src, notes=""))
        elif l.strip().startswith("10 LARGEST HOLDINGS"):
            break
    for label, btype in [("Domestic Equities", "domestic_vs_international"), ("International Equities", "domestic_vs_international"),
                         ("Developed Markets", "international_subset"), ("Emerging Markets", "international_subset"),
                         ("Tax-Advantaged Domiciles", "international_subset")]:
        v = first(rf"^{re.escape(label)} (\d+\.\d+)%", text)
        if v:
            geography.append(dict(fund_ticker="FXAIX", breakdown_type=btype, region_or_country=label, weight_pct=float(v),
                                  weight_basis="pct_of_fund_as_reported", coverage="full", effective_date=as_of, source_id=src,
                                  notes="From ASSET ALLOCATION table; international subsets are part of International Equities."))

    # ---- Invesco QQQ ----
    raw = json.loads((DATA / "raw/invesco/QQQ_holdings_2026-12-17.json").read_text(encoding="utf-8"))
    eff = raw["effectiveDate"]
    m = meta["QQQ"]
    m.update(holdings_count=raw["totalNumberOfHoldings"], holdings_count_as_of=eff)
    asset_map = {"COM": "equity", "ADR": "equity", "DRNY": "equity", "IFUT": "derivative", "SYN": "derivative_offset",
                 "CURR": "cash", "CURRCOL": "cash"}
    ranked = sorted(raw["holdings"], key=lambda h: -(h["percentageOfTotalNetAssets"] or 0))
    for rank, h in enumerate(ranked, 1):
        name = (h["issuerName"] or "").replace("&amp;", "&")
        ac = asset_map.get(h["securityTypeCode"], "other")
        holdings.append(dict(fund_ticker="QQQ", holding_level="security", rank=rank, holding_name=name,
                             issuer_name=issuer_from_security(name) if ac == "equity" else "",
                             security_ticker=h["ticker"] or "", cusip=h["cusip"] or "", security_type=h["securityTypeName"],
                             asset_class=ac, weight_pct=h["percentageOfTotalNetAssets"], weight_basis="pct_of_total_net_assets",
                             sector="", sector_scheme="", country="", coverage="full", effective_date=eff,
                             source_id="INV-QQQ-HOLDINGS",
                             notes=("issuer_name derived by removing share-class suffix" if ac == "equity" and issuer_from_security(name) != name else "")
                                   + ("weight not reported by source" if h["percentageOfTotalNetAssets"] is None else "")))
    for fname, btype, target, src in [("QQQ_sector_2026-11-30.json", "sector", sectors, "INV-QQQ-SECTOR"),
                                      ("QQQ_country_2026-11-30.json", "country", geography, "INV-QQQ-COUNTRY")]:
        g = json.loads((DATA / "raw/invesco" / fname).read_text(encoding="utf-8"))
        for row in g["holdingWeights"]:
            if btype == "sector":
                target.append(dict(fund_ticker="QQQ", asset_class="equity", breakdown_type="sector",
                                   classification_scheme="Invesco reported (ICB-style labels)", category=row["name"],
                                   weight_pct=row["value"], weight_basis="pct_of_fund_as_reported",
                                   effective_date=g["effectiveDate"], source_id=src, notes=""))
            else:
                target.append(dict(fund_ticker="QQQ", breakdown_type="country", region_or_country=row["name"],
                                   weight_pct=row["value"], weight_basis="pct_of_fund_as_reported", coverage="full",
                                   effective_date=g["effectiveDate"], source_id=src, notes=""))
    page = (DATA / "raw/invesco/QQQ_product_page_retrieved_2026-12-19.html").read_text(encoding="utf-8", errors="ignore")
    import html as _html
    page = _html.unescape(page)
    er = first(r'"totalExpenseRatio":\{[^}]*"value":"([\d.]+)"', page)
    m.update(expense_ratio_pct=er, expense_ratio_type="total expense ratio (product page; net expense ratio also "
             + first(r'"netExpenseRatio":\{[^}]*"value":"([\d.]+)"', page) + ")",
             expense_ratio_as_of="", expense_ratio_source_id="INV-QQQ-PAGE",
             inception_date=first(r'"shareClassInceptionDate":"(\d{4}-\d{2}-\d{2})"', page),
             benchmark="Nasdaq-100 Index" if "Nasdaq-100 Index" in page else "")

    qfs = loaded.get("INV-QQQ-FACTSHEET-DL")
    if qfs:
        fs, src = qfs[1], "INV-QQQ-FACTSHEET-DL"
        as_of = iso_from_long(first(r"As of (\w+ \d{1,2}, \d{4})", fs))
        order = ["ytd", "1y", "3y", "5y", "10y", "since_inception"]  # column order in the fact sheet table
        for kind, label in [("nav", "ETF - NAV"), ("market", "ETF - Market Price")]:
            vals = [float(x) for x in re.findall(r"-?\d+\.\d{2}", first(rf"(?m)^{re.escape(label)} ([-\d. ]+)$", fs))]
            if len(vals) == 6:
                set_returns(m, kind, vals, order)
            else:
                print(f"WARNING: QQQ {kind} returns not parsed from fact sheet ({len(vals)} values)")
        inc = iso_from_long(first(r"Fund inception: (\w+ \d{1,2}, \d{4})", fs))
        if inc and m.get("inception_date") and inc != m["inception_date"]:
            print(f"WARNING: QQQ inception {inc} (fact sheet) differs from {m['inception_date']} (product page)")
        m.update(expense_ratio_pct=first(r"Total expense ratio (\d+\.\d+)%", fs),
                 expense_ratio_type="total expense ratio (fact sheet); management fee " + first(r"Management fee (\d+\.\d+)%", fs) + "%",
                 expense_ratio_as_of=as_of, expense_ratio_source_id=src,
                 performance_as_of=as_of, performance_source_id=src,
                 performance_basis="total return; returns under 1 year cumulative, longer periods annualized (per fact sheet); "
                                   "market price = midpoint of bid/ask at 4 p.m. ET; no 3-month figure in source",
                 holdings_count=first(r"Holdings\s+(\d+)", fs), holdings_count_as_of=as_of)
        top10 = re.findall(r"(?m)^(.+?) (\d+\.\d{2}) ?$", fs.split("Top ETF holdings (%)")[-1].split("Please see the website")[0])
        checks.append(dict(fund_ticker="QQQ", source_id=src, check="fact sheet top-10 holdings parsed",
                           document_value=10, extracted_value=len(top10), tolerance=0,
                           notes="Fact sheet top 10 (2026-09-30) not stored as holdings: full holdings come from INV-QQQ-HOLDINGS (2026-12-17)."))
        documents.append((src, ROOT / manual[src]["doc_dest"], qfs[2]))
    qp = loaded.get("INV-QQQ-PROSPECTUS-DL")
    if qp:
        m.update(prospectus_total_expense_pct=first(r"Total Annual Fund Operating Expenses (\d+\.\d+)", qp[1]),
                 prospectus_date=manual["INV-QQQ-PROSPECTUS-DL"]["document_date"], prospectus_source_id="INV-QQQ-PROSPECTUS-DL")
        documents.append(("INV-QQQ-PROSPECTUS-DL", ROOT / manual["INV-QQQ-PROSPECTUS-DL"]["doc_dest"], qp[2]))

    # ---- Schwab SCHD (manual downloads) ----
    m = meta["SCHD"]
    if loaded["SCH-SCHD-SUMPRO"]:
        _, sp, pages, _ = loaded["SCH-SCHD-SUMPRO"]
        m.update(prospectus_total_expense_pct=first(r"Total annual fund operating expenses\s+(\d+\.\d+)", sp),
                 prospectus_date=manual["SCH-SCHD-SUMPRO"]["document_date"], prospectus_source_id="SCH-SCHD-SUMPRO",
                 benchmark="Dow Jones U.S. Dividend 100 Index" if re.search(r"Dow Jones U\.S\. Dividend\s+100", sp) else "")
    if loaded["SCH-SCHD-FACTSHEET"]:
        path, fs, pages, _ = loaded["SCH-SCHD-FACTSHEET"]
        src, as_of = "SCH-SCHD-FACTSHEET", manual["SCH-SCHD-FACTSHEET"]["data_effective_date"]
        inc = re.search(r"(\d\d)/(\d\d)/(\d\d)Inception date", fs)
        tna = first(r"\$([\d,]+)Total net assets", fs).replace(",", "")
        m.update(expense_ratio_pct=first(r"(\d+\.\d+)%Expense ratio", fs),
                 expense_ratio_type="expense ratio as stated in the prospectus (fact sheet)",
                 expense_ratio_as_of=as_of, expense_ratio_source_id=src,
                 inception_date=f"20{inc.group(3)}-{inc.group(1)}-{inc.group(2)}" if inc else "",
                 fund_total_net_assets_musd=round(int(tna) / 1e6, 3) if tna else "",
                 holdings_count=first(r"(\d+)Number of securities", fs), holdings_count_as_of=as_of,
                 top10_weight_pct=first(r"(?m)^(\d+\.\d+)TOTAL$", fs), top10_as_of=as_of,
                 performance_as_of=as_of, performance_source_id=src,
                 performance_basis="total return; periods over 1 year annualized; market price = official closing price; "
                                   "month-end (2026-11-30) returns also in SCH-SCHD-PERF")
        order = ["since_inception", "10y", "5y", "3y", "1y", "ytd", "3m"]  # column order in the fact sheet table
        for kind, label in [("nav", "Fund (NAV Returns)"), ("market", "Fund (Market Price Returns)")]:
            vals = [float(x) for x in re.findall(r"-?\d+\.\d{2}", first(rf"(?m)^([-\d.]+){re.escape(label)}$", fs))]
            if len(vals) == 7:
                set_returns(m, kind, vals, order)
            else:
                print(f"WARNING: SCHD {kind} returns not parsed from fact sheet ({len(vals)} values)")
        # Sector weights: chart labels and values are separate text runs, so pair them by page position.
        import pypdf
        items = []
        pypdf.PdfReader(str(path)).pages[1].extract_text(
            visitor_text=lambda t, cm, tm, fd, fs_: items.append((tm[5] * cm[3] + cm[5], tm[4] * cm[0] + cm[4], t.strip()))
            if t.strip() else None)
        gics = ["Consumer Staples", "Health Care", "Energy", "Information Technology", "Industrials", "Financials",
                "Consumer Discretionary", "Communication Services", "Utilities", "Materials", "Real Estate"]
        for y, x, t in items:
            label = next((g for g in gics if t == g or t.startswith(g + " ")), None)
            if not label:
                continue
            inline = re.match(rf"{re.escape(label)} (\d+\.\d+)$", t)
            near = [v for (yy, xx, v) in items if abs(yy - y) <= 1.5 and xx > x and re.fullmatch(r"\d+\.\d+", v)]
            value = inline.group(1) if inline else (near[0] if len(near) == 1 else None)
            if value is None:
                print(f"WARNING: SCHD sector {label}: could not pair a value ({near}); left out")
                continue
            sectors.append(dict(fund_ticker="SCHD", asset_class="equity", breakdown_type="sector", classification_scheme="GICS",
                                category=label, weight_pct=float(value), weight_basis="pct_of_portfolio",
                                effective_date=as_of, source_id=src,
                                notes="Label and value paired by page position (chart)."))
        documents.append((src, ROOT / manual[src]["doc_dest"], pages))
    if loaded["SCH-SCHD-SUMPRO"]:
        documents.append(("SCH-SCHD-SUMPRO", ROOT / manual["SCH-SCHD-SUMPRO"]["doc_dest"], loaded["SCH-SCHD-SUMPRO"][2]))
    if loaded["SCH-SCHD-PERF"]:  # cross-check only: the report's QUARTER-END (2026-09-30) NAV columns vs the 2026-09-30 fact sheet
        _, perf, _, _ = loaded["SCH-SCHD-PERF"]
        row = first(r"(?m)^(.*)SCHDSchwab U\.S\. Dividend Equity ETF \(NAV Returns\)$", perf)
        nums = [float(x) for x in re.findall(r"-?\d+\.\d{2}(?=%)", row)]
        if nums:
            er, q = nums[0], nums[1:6]  # expense ratio, then quarter-end SI, 10y, 5y, 3y, 1y
            expected = [m.get(f"nav_return_{p}_pct") for p in ["since_inception", "10y", "5y", "3y", "1y"]]
            same = q == expected and str(er) == str(float(m.get("expense_ratio_pct") or "nan"))
            if not same:
                print(f"WARNING: SCHD performance summary quarter-end {er}% / {q} differs from fact sheet {m.get('expense_ratio_pct')}% / {expected}")
            checks.append(dict(fund_ticker="SCHD", source_id="SCH-SCHD-PERF",
                               check="quarter-end 2026-09-30 NAV returns (SI, 10y, 5y, 3y, 1y) vs fact sheet 2026-09-30",
                               document_value=" ".join(map(str, expected)), extracted_value=" ".join(map(str, q)), tolerance=0,
                               notes="Same period compared (quarter-end columns only). The report's month-end 2026-11-30 columns "
                                     "cover a different period and are not compared or stored."))
            m["performance_crosscheck_source_id"] = "SCH-SCHD-PERF"
    if loaded["SCH-SCHD-HOLDINGS"]:
        _, text, _, _ = loaded["SCH-SCHD-HOLDINGS"]
        rows = [r for r in csv.DictReader(text.splitlines()) if re.match(r"\d{4}-\d{2}-\d{2}$", r.get("As-Of-Date") or "")]
        country_tot = defaultdict(float)
        rows.sort(key=lambda r: -float(r["Percent of Assets"] or 0))
        for rank, r in enumerate(rows, 1):
            name, sector = r["Name"].strip(), (r["Sector"] or "").strip()
            if sector:
                ac = "equity"
            elif r["Symbol"] == "USD" or re.search(r"\bMM\b", name):
                ac = "cash"
            elif re.search(r"\b(MAR|JUN|SEP|DEC) \d\d$", name):
                ac = "derivative"
            else:
                ac = "other"
            w = float(r["Percent of Assets"]) if r["Percent of Assets"] else None
            holdings.append(dict(fund_ticker="SCHD", holding_level="security", rank=rank, holding_name=name,
                                 issuer_name=issuer_from_security(name) if ac == "equity" else "",
                                 security_ticker=r["Symbol"], cusip="", figi=r["BBG FIGI"], security_type=ac,
                                 asset_class=ac, weight_pct=w, weight_basis="pct_of_assets", sector=sector,
                                 sector_scheme="Schwab holdings file (GICS sector names)" if sector else "",
                                 country=r["Country"], coverage="full", effective_date=r["As-Of-Date"],
                                 source_id="SCH-SCHD-HOLDINGS",
                                 notes=("futures position reported with 0% weight (notional not included)" if ac == "derivative" else "")
                                       + ("issuer_name derived by removing share-class suffix" if ac == "equity" and issuer_from_security(name) != name else "")))
            if w is not None:
                country_tot[r["Country"] or ""] += w
        eff = rows[0]["As-Of-Date"] if rows else ""
        for c, w in sorted(country_tot.items(), key=lambda kv: -kv[1]):
            geography.append(dict(fund_ticker="SCHD", breakdown_type="country", region_or_country=c or "(not reported)",
                                  weight_pct=round(w, 6), weight_basis="pct_of_assets", coverage="full",
                                  effective_date=eff, source_id="SCH-SCHD-HOLDINGS",
                                  notes="Derived: sum of holdings-file weights by the file's ISO country code; includes cash and money market rows as reported."))

    # ---- identifiers, issuer keys and ranks ----
    assign_keys(holdings)

    # ---- coverage summary per fund ----
    for t in TICKERS:
        h = [r for r in holdings if r["fund_ticker"] == t]
        m = meta[t]
        m["holdings_rows"] = len(h)
        m["holdings_as_of"] = ",".join(sorted({r["effective_date"] for r in h}))
        m["holdings_source_id"] = ",".join(sorted({r["source_id"] for r in h}))
        m["holdings_coverage"] = "full" if any(r["coverage"] == "full" for r in h) else ("top_10_only" if h else "none")
        m["holdings_level"] = ",".join(sorted({r["holding_level"] for r in h}))
        s = [r for r in sectors if r["fund_ticker"] == t]
        m["sector_coverage"] = ",".join(sorted({r["breakdown_type"] for r in s})) or "none"
        g = [r for r in geography if r["fund_ticker"] == t]
        m["geography_coverage"] = ",".join(sorted({r["coverage"] for r in g})) or "none"
        if m.get("top10_weight_pct") and not m.get("top10_as_of"):
            m["top10_as_of"] = m.get("holdings_count_as_of", "")
        if not m.get("expense_ratio_pct"):
            m["data_status"] = "no reference data"
        elif m["holdings_coverage"] != "full":
            m["data_status"] = "partial"
        elif not m.get("nav_return_1y_pct"):
            m["data_status"] = "holdings full; performance missing"
        else:
            m["data_status"] = "complete for MVP fields"

    ret_fields = [f"{k}_return_{p}_pct" for k in ("nav", "market") for p in PERIODS7]
    meta_fields = ["fund_ticker", "fund_name", "provider", "vehicle", "asset_class", "region_focus", "benchmark",
                   "inception_date", "expense_ratio_pct", "expense_ratio_type", "expense_ratio_as_of", "expense_ratio_source_id",
                   "prospectus_total_expense_pct", "prospectus_date", "prospectus_source_id",
                   "performance_as_of", "performance_basis"] + ret_fields + ["performance_source_id",
                   "performance_crosscheck_source_id",
                   "share_class_net_assets_musd", "fund_total_net_assets_musd", "holdings_count", "issuer_count",
                   "holdings_count_as_of", "holdings_rows", "holdings_as_of", "holdings_source_id",
                   "holdings_listed_market_value_usd", "top10_weight_pct", "top10_as_of", "average_duration_years", "average_effective_maturity_years",
                   "holdings_coverage", "holdings_level", "sector_coverage", "geography_coverage", "data_status"]
    write_csv(DATA / "fund_metadata.csv", [meta[t] for t in TICKERS], meta_fields)
    hold_fields = ["fund_ticker", "holding_level", "rank", "holding_name", "issuer_name", "issuer_key", "security_key",
                   "security_ticker", "cusip", "isin", "sedol", "figi",
                   "security_type", "asset_class", "weight_pct", "weight_reported", "weight_basis", "market_value_usd",
                   "mv_share_of_listed_pct", "sector", "sector_scheme", "sub_industry", "sub_industry_scheme", "country",
                   "provider_category", "coverage", "effective_date", "source_id", "notes"]
    # Full version with licensed identifiers: local only (git-ignored data/local/).
    (DATA / "local").mkdir(exist_ok=True)
    write_csv(DATA / "local/fund_holdings_full.csv", holdings, hold_fields)
    # Distributable version: CUSIP, ISIN, SEDOL and FIGI removed; SEDOL-based keys replaced by an opaque hash.
    write_csv(DATA / "fund_holdings.csv", [distributable(r) for r in holdings], [f for f in hold_fields if f not in ID_FIELDS])
    write_profiles(meta, sectors, geography, holdings)
    write_csv(DATA / "extraction_checks.csv", checks,
              ["fund_ticker", "source_id", "check", "document_value", "extracted_value", "tolerance", "notes"])
    write_csv(DATA / "fund_sectors.csv", sectors,
              ["fund_ticker", "asset_class", "breakdown_type", "classification_scheme", "category", "weight_pct",
               "weight_basis", "effective_date", "source_id", "notes"])
    write_csv(DATA / "fund_geography.csv", geography,
              ["fund_ticker", "breakdown_type", "region_or_country", "weight_pct", "weight_basis", "coverage",
               "effective_date", "source_id", "notes"])
    for s in SOURCES:
        mi = manual.get(s["source_id"])
        if mi:
            s["retrieval_date"] = mi["downloaded"] if loaded.get(s["source_id"]) else ""
            s["sha256"] = loaded[s["source_id"]][3] if loaded.get(s["source_id"]) else ""
            if not loaded.get(s["source_id"]):
                s["access_status"] = "manual_download_missing"
        else:
            s["retrieval_date"] = RETRIEVAL_DATE if s["access_status"].startswith("retrieved") else ""
            s.setdefault("acquisition_method", "automated" if s["access_status"].startswith("retrieved") else "")
            if s["local_path"] and (ROOT / s["local_path"]).exists():
                s["sha256"] = sha256_of(ROOT / s["local_path"])
        s["attempted_date"] = RETRIEVAL_DATE
    write_csv(DATA / "sources.csv", SOURCES,
              ["source_id", "fund_ticker", "provider", "source_type", "title", "url", "origin_site", "local_path",
               "original_filename", "sha256", "data_effective_date", "document_date", "retrieval_date", "attempted_date",
               "coverage", "access_status", "acquisition_method", "provenance_gaps", "redistribution", "notes"])

    by_id = {s["source_id"]: s for s in SOURCES}
    doc_rows = []
    for src, path, pg in documents:
        s = by_id[src]
        doc_rows.append(dict(doc_id=src, fund_ticker=s["fund_ticker"], title=s["title"], doc_type=s["source_type"],
                             url=s["url"], origin_site=s.get("origin_site", ""), original_filename=s.get("original_filename", ""),
                             acquisition_method=s.get("acquisition_method", ""),
                             publication_date=s["document_date"], data_effective_date=s["data_effective_date"],
                             retrieval_date=s["retrieval_date"], local_path=str(path.relative_to(ROOT)), pages=pg,
                             bytes=path.stat().st_size, sha256=sha256_of(path),
                             rag_topics="" if src in NOT_RAG else ("objective; strategy; principal risks; fees; performance"
                                                                   if ("SUMPRO" in src or "PROSPECTUS" in src)
                                                                   else "investment approach; holdings; sector mix; fees; performance"),
                             rag_status="excluded" if src in NOT_RAG else "include",
                             committed_to_repo="no", provenance_gaps=s.get("provenance_gaps", ""),
                             notes=("EXCLUDED FROM RAG: " + NOT_RAG[src]) if src in NOT_RAG else s["notes"]))
    collected = {d[0] for d in documents}
    for s in SOURCES:
        if s["source_type"] in ("fact_sheet_pdf", "summary_prospectus_pdf", "prospectus_pdf", "holdings_listing_pdf") \
                and s["source_id"] not in collected and s["access_status"] != "superseded_by_manual_download":
            doc_rows.append(dict(doc_id=s["source_id"], fund_ticker=s["fund_ticker"], title=s["title"], doc_type=s["source_type"],
                                 url=s["url"], committed_to_repo="no", rag_status="not_collected",
                                 notes=f"NOT COLLECTED ({s['access_status']}): {s['notes']}"))
    doc_rows.append(dict(doc_id="SCH-SCHD-PERF", fund_ticker="SCHD", title=by_id["SCH-SCHD-PERF"]["title"],
                         doc_type="performance_summary_pdf", url=by_id["SCH-SCHD-PERF"]["url"],
                         origin_site=by_id["SCH-SCHD-PERF"]["origin_site"], original_filename="Fund_performance.pdf",
                         acquisition_method="manual_download", local_path=by_id["SCH-SCHD-PERF"]["local_path"],
                         sha256=by_id["SCH-SCHD-PERF"].get("sha256", ""), committed_to_repo="no",
                         provenance_gaps=by_id["SCH-SCHD-PERF"]["provenance_gaps"],
                         rag_status="excluded",
                         notes="EXCLUDED FROM RAG: multi-fund performance table, used only as structured data cross-check."))
    write_csv(DATA / "documents/manifest.csv", doc_rows,
              ["doc_id", "fund_ticker", "title", "doc_type", "url", "origin_site", "original_filename", "acquisition_method",
               "publication_date", "data_effective_date", "retrieval_date", "local_path", "pages", "bytes", "sha256",
               "rag_status", "rag_topics", "committed_to_repo", "provenance_gaps", "notes"])


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "fetch":
        fetch()
    elif cmd == "build":
        build()
    else:
        print(__doc__)
        sys.exit(1)
