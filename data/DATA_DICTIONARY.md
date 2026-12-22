# FundLens AI Data Dictionary

> **Status: final.** Built in Task 3, last regenerated in Task 4, and unchanged through V4. Collected on 2026-12-19. Full holdings for FXAIX, VOO, VTI, VGT and VXUS, the FXAIX summary prospectus and the QQQ fact sheet and prospectus come from official files downloaded manually (see `data/manual_downloads/README.md`). Every held fund now has full holdings, but **each fund's holdings have their own date** (2026-10-30 to 2026-12-17); see [Coverage and gaps](#coverage-and-gaps).

## Conventions

| Convention | Rule |
|---|---|
| **Percentages** | Every column ending in `_pct` is in **percent units**: `8.07` means 8.07%, and an expense ratio of `0.03` means 0.03% a year. Fractions (0.0807) are never used. |
| **Money** | `_usd` columns are US dollars. `_musd` columns are millions of US dollars. |
| **Dates** | ISO `YYYY-MM-DD`. `effective_date` is the date the source says the data applies to. `retrieval_date` is when we downloaded it. Each source keeps its own effective date; sources are never forced onto a common date. |
| **Missing values** | An **empty cell is null**, meaning unknown or not collected. Null is never zero. |
| **Incomplete holdings** | When a fund's holdings coverage is `top_10_only`, a company **not listed is unknown, not zero exposure**. Look-through results from such funds are lower bounds and must be labeled that way. With `full` coverage, a company not listed is not held **as of that file's date**. Today only BND lacks holdings (bond fund). If a manual file is missing, `build` falls back to top-10 rows and the lower-bound rule applies again. |
| **Holdings dates** | Holdings are **not a synchronized snapshot**: FXAIX 2026-10-30, Vanguard funds 2026-11-30, QQQ and SCHD 2026-12-17. Breakdowns and expense ratios from fact sheets are 2026-09-30. Any combined figure must state the dates it mixes. |
| **Reported vs. derived weights** | `weight_pct` is the provider's reported weight. Vanguard reports small positions as `<0.01%`: `weight_pct` is then null and `weight_reported` keeps the text. `mv_share_of_listed_pct` = market value ÷ the sum of market values of **all positions listed in the same file**. That denominator is listed positions, not total net assets (net other assets are not listed), so it is a separate column and never written into `weight_pct`. Look-through calculations use `weight_pct` and fall back to `mv_share_of_listed_pct` only for `<0.01%` rows (documented in `validation_report.md`). |
| **Holding level** | All current rows are `security` rows (GOOGL and GOOG are separate rows in every fund). `issuer` rows exist only in the top-10 fallback (Vanguard and Fidelity top-10 lists show "Alphabet Inc." once). Within a fund, the two levels are never mixed. Issuer-level figures are computed by summing `security` rows by `issuer_key`; they are never stored as rows. |
| **Share classes of funds** | VOO, VTI, VXUS, VGT and BND are ETF share classes of larger Vanguard funds. Holdings and breakdowns describe the whole fund portfolio, so they apply to the ETF share class as-is. `share_class_net_assets_musd` and `fund_total_net_assets_musd` record both sizes. |
| **Bond fund (BND)** | BND has bond breakdowns only (issuer type, credit quality, effective maturity). It has no equity sectors and no company rows, and must not be included in equity company-overlap or equity-sector calculations. |
| **Classification schemes** | Sector names come from different schemes: GICS (VOO, FXAIX, SCHD, VGT sub-industries), ICB (VTI, VXUS fact sheets) and Invesco's labels (QQQ, ICB-style). Compare sectors across funds only after mapping between schemes, or report each fund's own labels. Vanguard holdings files add a per-holding `sub_industry`: the VOO and VGT files cite GICS. The VTI and VXUS files' footnotes cite ICB, but the values look like GICS sub-industry names, so their scheme is recorded as **unverified**. Holding-level sub-industries are not rolled up into sectors. |
| **Country conventions** | Country fields follow each provider's own convention, and they differ. Vanguard `country` codes Linde and Aon as `US`, while Fidelity's listing puts both under "Developed Markets". Schwab uses ISO country codes (Accenture = `IE`), and Invesco publishes its own country breakdown. Cross-fund non-US totals therefore mix conventions and are labeled indicative. |
| **NAV vs. market price returns** | ETF returns are stored in two separate column sets: `nav_return_*` (based on net asset value) and `market_return_*` (based on the official closing price). FXAIX is a mutual fund and has NAV-based returns only; its `market_return_*` columns are null. QQQ's market price return is the bid/ask midpoint at 4 p.m. ET, per its fact sheet. QQQ has no 3-month figure. |
| **Company matching across funds** | `security_key` identifies one security across providers. US-listed funds use `TICKER:<ticker>`, with `.`, `/` and spaces unified (BRK.B = BRK/B). The validator checks this key against identifiers: shared tickers have identical SEDOLs in FXAIX and the Vanguard files, and identical CUSIPs in FXAIX and QQQ. VXUS, which repeats tickers across exchanges, and rows without tickers use `SEDOL:<sedol>` in the local file, and `SID:<first 16 hex chars of SHA-256>` in the distributable file. `issuer_key` groups share classes: it is the normalized issuer name from the first fund in the order FXAIX, VOO, VTI, VGT, QQQ, SCHD, VXUS that lists the security, so SCHD's abbreviated names inherit FXAIX's. A VXUS row joins a US-fund issuer only if its ticker or its full legal name also matches. Pfizer Ltd (India) and Pfizer Inc, for example, stay separate, with a country-qualified key. |
| **Manual inputs** | Files from providers that block automated access sit in `data/manual_downloads/<TICKER>/` and are read by `build` as local inputs (content-checked and checksummed). Manual files take priority over automated sources for the same facts. Provenance that was not recorded (exact file URLs) is flagged in `provenance_gaps`, not filled in. A missing file produces a warning and null values, never a failure or a zero. |
| **Fictional data** | `portfolio.csv` is the fictional Task 1 portfolio. All fund reference data is real, published provider data. |

## Files

| File | Grain (one row per) | Rows |
|---|---|---|
| `portfolio.csv` | fictional position (account × fund) | 6 |
| `fund_metadata.csv` | fund | 8 |
| `fund_holdings.csv` | fund × holding (security or issuer); distributable, identifiers removed | 13,969 |
| `local/fund_holdings_full.csv` | same rows with CUSIP/ISIN/SEDOL/FIGI; **local only, git-ignored** | 13,969 |
| `knowledge/<TICKER>.md` | generated fund profile card for RAG (derived facts with source_id and dates; no provider text) | 8 files |
| `fund_sectors.csv` | fund × breakdown type × category | 104 |
| `fund_geography.csv` | fund × breakdown type × country or region | 71 |
| `sources.csv` | source (retrieved, manually downloaded or attempted) | 35 |
| `documents/manifest.csv` | document (collected, excluded or not collected) | 18 |
| `extraction_checks.csv` | extraction check: a total printed in a source vs. the value rebuilt from parsed rows | 13 |
| `ingestion_test_results.csv` | reproducibility test from `scripts/test_ingestion.py` | 9 |
| `validation_report.md` | generated by `scripts/validate_data.py` | — |

### Relationships

```
portfolio.fund_ticker ──► fund_metadata.fund_ticker ◄── fund_holdings / fund_sectors / fund_geography .fund_ticker
fund_holdings / fund_sectors / fund_geography .source_id ──► sources.source_id
fund_metadata.{expense_ratio,performance,prospectus}_source_id ──► sources.source_id
documents/manifest.doc_id ──► sources.source_id
```

### `portfolio.csv`

| Column | Type | Description |
|---|---|---|
| `account_id` | text | Fictional placeholder ID (`FICT-` prefix). Not a real account number. |
| `institution` | text | Platform name from Task 1. |
| `account_type` | text | 401(k), Roth IRA, HSA, Brokerage. |
| `fund_ticker` | text | One of the eight supported tickers. |
| `invested_capital_usd` | number | Total contributed (Task 1). |
| `current_market_value_usd` | number | Current value (Task 1). |
| `currency` | text | `USD`. |
| `snapshot_date` | date | **Null.** Task 1 does not define a snapshot date, so none was invented. |
| `data_origin` | text | `fictional_task1`. |

The stretch-only NVDA position is deliberately excluded, matching the Task 1 core MVP totals.

### `fund_metadata.csv`

| Column | Description |
|---|---|
| `fund_ticker`, `fund_name`, `provider`, `vehicle`, `asset_class`, `region_focus` | Identity and classification. `vehicle` records share-class relationships. |
| `benchmark`, `inception_date` | As stated by the source. |
| `expense_ratio_pct`, `expense_ratio_type`, `expense_ratio_as_of`, `expense_ratio_source_id` | Expense ratio in percent, what kind it is (gross, total, net), and the date of the document that reports it. QQQ's product page shows no date, so `expense_ratio_as_of` is null. |
| `prospectus_total_expense_pct`, `prospectus_date`, `prospectus_source_id` | Total annual operating expenses from the summary prospectus fee table. Used to cross-check the fact sheet value. |
| `performance_as_of`, `performance_basis`, `performance_source_id` | Date, definition and source of the returns. |
| `nav_return_{3m,ytd,1y,3y,5y,10y,since_inception}_pct` | NAV total returns, as published. Periods longer than one year are annualized; 3-month and YTD are cumulative. |
| `market_return_{3m,ytd,1y,3y,5y,10y,since_inception}_pct` | Market price total returns (ETFs only), as published. |
| `performance_crosscheck_source_id` | A second source checked against the returns. For SCHD, this is the Schwab performance summary: only its **quarter-end 2026-09-30** columns are compared with the 2026-09-30 fact sheet, and they are identical. Its month-end 2026-11-30 columns cover a different period; they are neither compared nor stored. Returns are shown for context only, never as a forecast. |
| `share_class_net_assets_musd`, `fund_total_net_assets_musd` | ETF share class and whole-fund net assets (Vanguard; SCHD whole fund as of 2026-09-30). |
| `holdings_count`, `issuer_count`, `holdings_count_as_of` | Number of holdings **as published in the fact sheet or review** (2026-09-30). This is not the number of rows in `fund_holdings.csv`, which has its own date. |
| `holdings_rows`, `holdings_as_of`, `holdings_source_id`, `holdings_listed_market_value_usd` | Rows in `fund_holdings.csv` for the fund, their effective date and source, and (Vanguard, FXAIX) the sum of listed market values. For Vanguard this sum covers the **whole fund, all share classes**, not just the ETF. |
| `top10_weight_pct`, `top10_as_of` | Reported top-10 share (2026-09-30, from the fact sheet or quarterly review; issuer level for Vanguard and FXAIX). It is kept as published and is **not** recomputed from the newer holdings files. QQQ's fact sheet lists its top 10 but gives no total, so the field is null. |
| `average_duration_years`, `average_effective_maturity_years` | Bond fund only (BND). |
| `holdings_coverage` | `full`, `top_10_only` or `none`. |
| `holdings_level` | `security` or `issuer`. |
| `sector_coverage`, `geography_coverage` | Which breakdowns exist for the fund (`none` if none). |
| `data_status` | Short summary of overall completeness. |

### `fund_holdings.csv`

| Column | Description |
|---|---|
| `fund_ticker`, `holding_level`, `rank` | Rank by reported weight within the fund (then market value, then name), so ranks are deterministic. |
| `holding_name` | Name as published (capitalization differs between providers). |
| `issuer_name` | FXAIX, QQQ and SCHD: derived by removing a trailing "Class X" (noted in `notes`). Vanguard: as published (Vanguard already gives the issuer name, e.g. "Alphabet Inc" on both GOOGL and GOOG). Null for non-equity rows. |
| `issuer_key`, `security_key` | Cross-provider matching keys, equity rows only (see Conventions). |
| `security_ticker`, `cusip`, `isin`, `sedol`, `figi` | Identifier columns exist **only in `local/fund_holdings_full.csv`**; the distributable file keeps `security_ticker` only. As published: FXAIX gives ticker, CUSIP, ISIN and SEDOL (some rows lack one); Vanguard gives SEDOL and ticker (`---` → null); QQQ gives ticker and CUSIP; SCHD gives ticker and FIGI. |
| `security_type`, `asset_class` | `asset_class` is one of `equity`, `bond`, `cash`, `derivative`, `derivative_offset`, `other`. Vanguard: Equity section → `equity` (preferred shares and depositary receipts noted in `security_type`), except contingent value rights, warrants and rights → `other`. Fixed income section → `bond`. Short-term reserves → `cash`: currency balances, cash management vehicles, and "Synthetic Cash" rows (Vanguard's label, kept as reported). FXAIX: Treasury bill → `bond`; Fidelity Cash Central Fund and futures cash collateral → `cash`. |
| `weight_pct`, `weight_reported`, `weight_basis` | Reported weight in percent and the text exactly as published (`<0.01%`). `weight_basis`: `pct_of_fund_as_reported` (Vanguard), `pct_of_net_assets` (FXAIX, three decimals), `pct_of_total_net_assets` (QQQ) or `pct_of_assets` (SCHD). Null when no numeric weight was published. SCHD futures are reported by Schwab with a weight of exactly 0, so they are stored as 0. |
| `market_value_usd`, `mv_share_of_listed_pct` | Market value as published (Vanguard, FXAIX); the Vanguard-only derived share is described under Conventions. |
| `sector`, `sector_scheme` | Per-holding sector where published (SCHD, GICS sector names). |
| `sub_industry`, `sub_industry_scheme` | Vanguard per-holding sub-industry and the scheme its file cites (VTI/VXUS: unverified). |
| `country` | As published. Vanguard and SCHD use ISO-2 codes, each by its own convention; FXAIX and QQQ give no per-holding country. |
| `provider_category` | The provider's section heading: Vanguard `Equity` / `Fixed income` / `Short-term reserves`; FXAIX `Domestic Equities` / `Developed Markets` / `Cash and Other Securities`. |
| `coverage` | `full` or `top_10_only`. |
| `effective_date`, `source_id`, `notes` | |

### `fund_sectors.csv`

| Column | Description |
|---|---|
| `fund_ticker`, `asset_class` | `equity` or `fixed_income`. |
| `breakdown_type` | Equity: `sector` or `sub_industry` (VGT publishes sub-industries). Bond: `fixed_income_issuer_type`, `credit_quality`, `effective_maturity`. |
| `classification_scheme`, `category`, `weight_pct`, `weight_basis` | `weight_basis` is `pct_of_fund_as_reported`, `pct_of_portfolio` (SCHD) or `pct_of_common_stock`. SCHD sector values come from a chart; the labels were paired with their values by page position, as noted. |
| `effective_date`, `source_id`, `notes` | |

### `fund_geography.csv`

| Column | Description |
|---|---|
| `breakdown_type` | `country`; `domestic_vs_international` and `international_subset` (FXAIX quarterly review, 2026-09-30); `listing_category` (FXAIX holdings listing, 2026-10-30: Domestic Equities and Developed Markets, which sum to 99.97% with the remainder in cash and other securities). |
| `region_or_country`, `weight_pct`, `weight_basis` | VOO, VTI, VGT and VXUS country rows are **derived** from the holdings files: market value of Equity-section rows per `COUNTRY` code ÷ total Equity-section market value (`pct_of_listed_equity_market_value`; not % of net assets, and cash and bonds are excluded). They replace the VXUS fact sheet's top-10 country list (2026-09-30), which is used only when the file is missing. SCHD rows are **derived** by summing the holdings file's per-holding ISO country codes (cash and money market rows count as US, as reported; PR = Puerto Rico, as reported). QQQ rows are Invesco's own breakdown (2026-11-30). |
| `coverage` | `full`, or `top_10_countries_only` (VXUS fallback only). |
| `effective_date`, `source_id`, `notes` | |

### `sources.csv`

`source_id`, `fund_ticker`, `provider`, `source_type`, `title`, `url`, `origin_site`, `local_path`, `original_filename`, `sha256`, `data_effective_date`, `document_date`, `retrieval_date` (null if not retrieved), `attempted_date`, `coverage`, `access_status`, `acquisition_method` (`automated` or `manual_download`), `provenance_gaps`, `redistribution`, `notes`.

`access_status` is one of `retrieved`, `retrieved_not_parsed`, `manual_download`, `manual_download_missing`, `blocked`, `manual_download_required` or `superseded_by_manual_download` (an earlier failed automated attempt; `notes` names the manual source that replaced it). Blocked sources are kept so the gaps are visible and reproducible. For manual downloads, `url` is the SCHD documents page (SCHD) or the download origin site (the others), never a verified file URL. `origin_site` comes from the macOS download metadata (`kMDItemWhereFroms`), and `retrieval_date` is the file modification date. All three are flagged in `provenance_gaps`.

### `documents/manifest.csv`

`doc_id` (equals `source_id`), `fund_ticker`, `title`, `doc_type`, `url`, `origin_site`, `original_filename`, `acquisition_method`, `publication_date`, `data_effective_date`, `retrieval_date`, `local_path`, `pages`, `bytes`, `sha256`, `rag_status` (`include`, `excluded`, `not_collected`), `rag_topics`, `committed_to_repo`, `provenance_gaps`, `notes`. Two documents are listed but **excluded from RAG**: `SCH-SCHD-PERF` (a multi-fund performance table, used only for cross-checking) and `FID-FXAIX-LISTING` (a 16-page holdings table, used as structured data). 16 documents are marked `include`.

### `extraction_checks.csv`

`fund_ticker`, `source_id`, `check`, `document_value` (a total printed in the source), `extracted_value` (the same total rebuilt from the parsed rows), `tolerance`, `notes`. `validate_data.py` recomputes the FXAIX values from `fund_holdings.csv` itself rather than trusting this file.

### `ingestion_test_results.csv`

`test`, `status`, `detail`, written by `scripts/test_ingestion.py`. That script builds in temporary copies of the repository, so the real data and the original downloads are never touched. It checks two builds for byte-identical output, the current `data/` for equality with a fresh build, and a build with no manual downloads (it must still succeed, mark them missing and fall back to top-10 or null values).

## Coverage and gaps

| Fund | Holdings | Sectors | Geography | Expense ratio | Performance | RAG documents |
|---|---|---|---|---|---|---|
| FXAIX | **Full**, 504 equities + 3 cash/T-bill (2026-10-30, listing PDF) | Full (Fidelity GICS segments, 2026-09-30) | Domestic/international (2026-09-30); listing categories (2026-10-30) | 0.015% gross; prospectus 0.015% (2026-04-29) | NAV only (mutual fund, 2026-09-30) | Quarterly review, summary prospectus |
| VOO | **Full**, 503 equities + 3 CVRs + 3 reserves (2026-11-30) | Full (GICS, 2026-09-30) | Country, derived (2026-11-30) | 0.03% | NAV and market (2026-09-30) | Fact sheet, summary prospectus |
| VTI | **Full**, 3,456 equities + 30 other + 10 reserves (2026-11-30) | Full (ICB, 2026-09-30) | Country, derived (2026-11-30) | 0.03% | NAV and market (2026-09-30) | Fact sheet, summary prospectus + supplement |
| QQQ | **Full**, 106 rows (2026-12-17) | Full (2026-11-30) | Full country (2026-11-30) | 0.18% (fact sheet 2026-09-30; prospectus 2026-12-18) | NAV and market (2026-09-30) | Fact sheet, prospectus |
| VXUS | **Full**, 8,846 equities + 11 other + 3 bonds + 62 reserves (2026-11-30) | Full (ICB, 2026-09-30) | Country, derived (2026-11-30) | 0.05% | NAV and market (2026-09-30) | Fact sheet, summary prospectus |
| VGT | **Full**, 324 equities + 3 reserves (2026-11-30) | Sub-industry (2026-09-30) | Country, derived (2026-11-30) | 0.09% | NAV and market (2026-09-30) | Fact sheet, summary prospectus |
| SCHD | **Full**, 98 equities + cash/futures (2026-12-17) | Full (GICS, 2026-09-30) | Full country, derived (2026-12-17) | 0.06% | NAV and market (2026-09-30) | Fact sheet, summary prospectus |
| BND | None (bond fund; not needed for equity overlap) | Bond breakdowns | **None** | 0.03% | NAV and market (2026-09-30) | Fact sheet, summary prospectus |

Weight coverage of the Vanguard files: VXUS reports 7,453 equity rows as `<0.01%`, so reported equity weights sum to only 81.58% (VTI 94.31%, VGT 99.37%, VOO 99.75%). The remainder is present as market value (`mv_share_of_listed_pct`) but has no reported weight.

### Remaining gaps and manual steps

1. **BND full holdings:** not downloaded, and not needed for equity overlap.
2. **Synchronized dates:** available only by downloading every file for one date, or from SEC N-PORT (quarterly, with a lag). The `www.sec.gov` User-Agent contact string still needs the project owner's approval.
3. **Refreshing a manual file:** see `data/manual_downloads/README.md`. Update the `MANUAL_INPUTS` / `VG_HOLDINGS` entries (date, checksum, content checks) in `scripts/reference_data.py` after verifying the new file.
4. **Sector mapping** across GICS, ICB and Invesco labels for portfolio-wide sector totals (planned for Task 4).

## Redistribution

Provider PDFs, raw provider files and manual downloads are **not committed** (git-ignored: `data/raw/`, `data/documents/**/*.pdf|txt`, `data/manual_downloads/**`). The repository keeps source URLs, checksums, `scripts/reference_data.py` and the manual download instructions, so anyone with access can rebuild the data.

**Decision (2026-12-19, revised): reviewer reproducibility is mandatory.**
- **Committed:**
  - The normalized, application-ready CSVs, including `fund_holdings.csv` (13,969 rows) with **CUSIP, ISIN, SEDOL and FIGI removed** and SEDOL-based `security_key` values replaced by `SID:<hash>`.
  - The generated profile cards in `knowledge/`.
  - The validation and test outputs.
  - Source attribution (`source_id`, URLs) and every reporting date are kept.
- **Local only (git-ignored):**
  - `local/fund_holdings_full.csv` (same rows, with identifiers), used by the identifier checks in `validate_data.py` (skipped with a WARN when absent).
  - Provider PDFs and extracted text, raw downloads, manual downloads, credentials and vector indexes.
- **Unresolved:** redistribution permission for provider-derived facts and holdings weights has not been confirmed with Vanguard, Fidelity, Invesco or Schwab. The data is shared for evaluation with attribution. If permission is refused, remove the derived files from the repository. They are reproducible with `fetch` + manual downloads + `build`, and `sample/` is the labeled synthetic fallback.

## Deployment data access (proposal, not implemented)

The deployed app must not depend on files on the project owner's laptop, and it must not publish restricted data. **Private storage does not by itself resolve licensing:** showing provider-derived figures to public users still needs each provider's permission, or a licensed data source.

1. **Build offline, ship derived data privately.** Run `reference_data.py build`, then `validate_data.py`, locally (or in a private CI job with access to the manual files). Load the resulting tables into the deployed **Neon Postgres** database through a one-off, idempotent load script, keyed by `source_id` and `effective_date`. Render then reads only from the database. The raw provider files never leave the build machine.
2. **Private object storage for files the app needs.** RAG PDFs and extracted text go to a private bucket (for example Cloudflare R2 or S3, not public-read), and the Qdrant index is built from there. Credentials come from Render environment variables, never from the repository. A Render persistent disk is the simpler alternative for the Qdrant files.
3. **Public repository, if wanted:** scripts, schema, data dictionary, validation code and a small synthetic or sample fixture so tests run in CI. CI never needs the restricted data.
4. **Refresh:** a documented manual step (download, then build, validate and load), with the validation report attached to each load. The app shows each fund's `effective_date` so stale data is visible.
