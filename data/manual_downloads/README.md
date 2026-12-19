# Manually downloaded source files

Some providers block automated downloads. Their official files are downloaded by hand in a browser and placed here, one folder per fund ticker. The files themselves are **not committed** (git-ignored; copyrighted provider material). Only this README is tracked.

`scripts/reference_data.py build` reads these files as local source inputs. It never contacts the provider's website. For each file it:

1. Checks the ticker and as-of date in the **file content** (not the filename).
2. Compares the SHA-256 checksum with the value recorded in `MANUAL_INPUTS` in the script, and warns if it differs.
3. Copies PDFs to `data/documents/<TICKER>/` under dated names for RAG ingestion. This folder is never modified.
4. Records the original filename, origin site, checksum and provenance gaps in `data/sources.csv` and `data/documents/manifest.csv`.

Manual files take priority over automated sources for the same facts. If a file is missing, `build` prints a warning and leaves that data null, or falls back to the fact sheet's top 10 for holdings. It does not fail. `scripts/test_ingestion.py` checks this in a temporary copy of the repository; the originals here are never moved, deleted or rewritten.

## Vanguard VOO, VTI, VGT, VXUS (downloaded 2026-12-19, origin advisors.vanguard.com)

Each `holdings.csv` is a "Holdings details" export: UTF-8 with BOM, CRLF line endings, title lines, then three sections (Equity, Fixed income, Short-term reserves). Each section has its own "as of" date and header row, followed by disclosure footers.

| Fund | Equity rows | Other sections | Reported equity weight | `<0.01%` rows | Effective date |
|---|---|---|---|---|---|
| VOO | 506 (incl. 3 contingent value rights) | 3 reserves | 99.75% | 5 | 2026-11-30 |
| VTI | 3,486 (incl. CVRs, warrants, rights) | 10 reserves | 94.31% | 2,668 | 2026-11-30 |
| VGT | 324 | 3 reserves | 99.37% | 42 | 2026-11-30 |
| VXUS | 8,857 (51 countries; ADR, GDR and other receipts) | 3 bonds, 62 reserves (currencies, synthetic cash) | 81.58% | 7,453 | 2026-11-30 |

Market values cover the whole Vanguard fund (all share classes). Some VTI rows have no SEDOL, and some VTI and VXUS rows have no ticker; VXUS repeats tickers across exchanges, so SEDOL is the key there.

## FXAIX (downloaded 2026-12-19, origin actionsxchangerepository.fidelity.com)

| File | Content (verified) | Date |
|---|---|---|
| `monthly_holding_report.pdf` | Portfolio Holdings Listing, Fidelity 500 Index Fund: **full** listing of 507 rows (502 domestic equities, 2 developed-market equities, 3 cash/T-bill). Parsed totals equal the printed category totals within $1 per row and the printed top-ten total exactly. | as of 2026-10-30 |
| `summary_prospectus.pdf` | Summary prospectus (fee table 0.015%) | 2026-04-29 |

## QQQ (downloaded 2026-12-19)

| File | Content (verified) | Date |
|---|---|---|
| `fact_sheet.pdf` | Q3 2026 fact sheet (origin invesco.com): NAV and market price returns, 0.18% total expense ratio, top 10, geography, ICB sectors | as of 2026-09-30 |
| `prospectus.pdf` | Statutory prospectus (origin pex.broadridge.com) | 2026-12-18 |

**Provenance gaps (all of the above):** exact file URLs not recorded; download dates from file modification times.

## SCHD (downloaded 2026-12-19)

| File | Content (verified) | Effective date |
|---|---|---|
| `holdings.csv` | All holdings: 102 rows incl. money market, cash and 2 index futures | 2026-12-17 |
| `fact_sheet.pdf` | Fact sheet | 2026-09-30 |
| `summary_prospectus.pdf` | Summary prospectus | 2026-02-27 |
| `Fund_performance.pdf` | Schwab ETFs Performance Summary (multi-fund). Only its quarter-end (2026-09-30) SCHD columns are compared with the fact sheet. Its month-end (2026-11-30) columns cover a different period and are not used. | 2026-11-30 (quarter-end columns 2026-09-30) |

**Provenance gaps:** The exact download URLs were not recorded. macOS download metadata gives only the origin site: schwabassetmanagement.com, or tools.rightprospectus.com for the summary prospectus. The download date comes from the file modification times.

**To refresh any fund:** download the current files and replace the files here, keeping the same file names. Then update the dates, checksums and content checks in `MANUAL_INPUTS` / `VG_HOLDINGS` in `scripts/reference_data.py`, and rerun `build`, `scripts/test_ingestion.py` and `scripts/validate_data.py`. If possible, note the exact file URLs. (SCHD documents page: https://www.schwabassetmanagement.com/products/schd/documents)
