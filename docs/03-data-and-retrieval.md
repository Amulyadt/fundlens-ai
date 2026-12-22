# Task 3: Data — Context & Data Strategy

[← README](../README.md) · [Certification checklist](../README.md#certification-checklist)

> **Historical record.** Written when this task was completed and kept as submitted; status notes such as "not yet implemented" describe that point in time. The deployed V4 application is summarised in the README.

Retrieval experiments after Task 3 (hybrid search in V1, `rank_bm25` in V4) are in [06-experiments.md](06-experiments.md). Column-level data reference: [`data/DATA_DICTIONARY.md`](../data/DATA_DICTIONARY.md).

> **Status:** data collection is **frozen** (approved 2026-12-19 for baseline development, subject to the limitations in 3.6). Ingestion of structured data and documents is **implemented and validated**. Chunking, the vector index, live search and deployment are **designed here and built in Task 4**. Detailed references: [`data/DATA_DICTIONARY.md`](../data/DATA_DICTIONARY.md), [`data/SEED_READINESS.md`](../data/SEED_READINESS.md), [`data/validation_report.md`](../data/validation_report.md).

## 3.1 Data Sources and Their Roles

FundLens uses three kinds of context. Each answers a different kind of question:

| Source | What it holds | Role | Used by (Task 2 tool) | Status |
|---|---|---|---|---|
| **Structured reference data** (CSV, loaded into SQLite / Neon Postgres) | The fictional Task 1 portfolio; fund metadata (expense ratios, NAV and market-price returns, benchmarks); full security-level holdings; sector, country and bond breakdowns; source register | **The single source for every number.** Totals, look-through exposure, overlap, concentration, expenses and scenarios are calculated in Python from these tables. They are never recalled by the model or read from document text. | `get_portfolio`, `analyze_portfolio`, `simulate_investment` | ✅ Built and validated |
| **Indexed documents** (RAG) | (a) **16 official provider documents**, 101 pages: 7 fact sheets, 7 summary prospectuses, the QQQ prospectus and the FXAIX quarterly review. These are local only and not redistributed. (b) **8 distributable fund profile cards** (`data/knowledge/<TICKER>.md`), generated from the structured data. Every fact line cites its `source_id` and date. | Qualitative, citable context: objectives, index tracked, strategy, principal risks, fee-table wording, fund structure. Every passage carries its date. The profile cards are the **authorized RAG corpus** for local, deployed and evaluation runs (Task 4.3); the provider documents are kept for verification only. | `search_fund_documents` | ✅ Documents collected and registered; profile cards generated and indexed (Task 4) |
| **Live public search** (Tavily) | Current web results, preferring issuer and regulatory pages | What happened after the reference data's dates: fee changes, index changes, recent news (seed Q16) | `search_live_fund_data` | ✅ Built in Task 4 |

**How they interact in one request.**
1. The agent always starts from the structured data for numbers.
2. It calls RAG when the user asks *why* or *what* (for example "what does VXUS track?" or "what are QQQ's main risks?"), filtered to the funds involved.
3. It calls live search only when the question is about the present or recent changes, or when a value's as-of date is too old for the question.
4. If a live result conflicts with the dataset, the agent reports both values with their dates and sources, and never silently overwrites the dataset.
5. If live search fails, the agent falls back to the indexed documents and states their date.

Example: for "Should I put $5,000 into VXUS or VTI?", the scenario numbers come from `simulate_investment`, each fund's description comes from RAG, and live search is not needed.

## 3.2 Data Inventory and Actual Coverage

Each fund's data comes from official provider files: automated downloads where allowed, and **manual browser downloads** where providers block automated access. The manual files are content-checked and checksummed by the build script.

| Fund | Holdings (as of) | Sectors | Geography | Expense ratio | Performance | RAG documents |
|---|---|---|---|---|---|---|
| FXAIX | Full: 504 equities + 3 cash/T-bill (2026-10-30) | Fidelity GICS segments (09-30) | Domestic/intl (09-30); listing categories (10-30) | 0.015% gross | NAV only (mutual fund) | Quarterly review, summary prospectus |
| VOO | Full: 503 equities + 6 other/cash (2026-11-30) | GICS (09-30) | Country, derived (11-30) | 0.03% | NAV + market | Fact sheet, summary prospectus |
| VTI | Full: 3,456 equities + 40 other/cash (2026-11-30) | ICB (09-30) | Country, derived (11-30) | 0.03% | NAV + market | Fact sheet, summary prospectus |
| QQQ | Full: 101 equities + 5 cash/futures (2026-12-17) | Invesco ICB-style (11-30) | Invesco country (11-30) | 0.18% | NAV + market | Fact sheet, prospectus |
| VXUS | Full: 8,846 equities + 76 other/bonds/cash (2026-11-30) | ICB (09-30) | Country, derived (11-30) | 0.05% | NAV + market | Fact sheet, summary prospectus |
| VGT | Full: 324 equities + 3 cash (2026-11-30) | GICS sub-industry (09-30) | Country, derived (11-30) | 0.09% | NAV + market | Fact sheet, summary prospectus |
| SCHD | Full: 98 equities + 4 cash/futures (2026-12-17) | GICS (09-30) | ISO country, derived (12-17) | 0.06% | NAV + market | Fact sheet, summary prospectus |
| BND | **None** (bond fund; bond breakdowns only) | Issuer type, credit quality, maturity (09-30) | **None** | 0.03% | NAV + market | Fact sheet, summary prospectus |

Expense ratios and performance are as of 2026-09-30. Each expense ratio was cross-checked against its prospectus fee table, and all eight agree.

## 3.3 Ingestion Results (implemented)

| Measure | Result |
|---|---|
| Holdings records | **13,969** security-level rows across 7 funds (was 258: top-10 lists for 5 funds) |
| Source register | 35 sources: 15 automated, 12 manual downloads, 5 earlier failed attempts marked as superseded, 3 blocked or unparsed |
| RAG documents | **16 included**, 2 excluded (the multi-fund SCHD performance table and the FXAIX holdings listing, both used only as structured data) |
| Extraction checks | 13. FXAIX: parsed rows equal the PDF's printed category totals (within $1 per row from rounding) and its top-ten total exactly. SCHD: quarter-end returns are identical to the fact sheet for the **same period** (2026-09-30). |
| Validation (`scripts/validate_data.py`) | **222 pass, 17 warnings, 0 failures**. This is 220 plus 2 checks added for the distributable split: the committed holdings file has no identifier columns, and its rows match the local full file. The warnings are documented gaps: 12 manual-download provenance gaps, unsynchronized dates, differing sector schemes, an unverified Vanguard sub-industry scheme, differing country conventions and BND's missing holdings. |
| Reproducibility (`scripts/test_ingestion.py`) | **9/9 pass**: two builds are byte-identical; `data/` equals a fresh build; with all manual files removed (in a temporary copy, originals untouched) the build still succeeds, marks them missing and falls back to top-10 or null values, never zero. |

Pipeline: `python scripts/reference_data.py build`, then `python scripts/test_ingestion.py`, then `python scripts/validate_data.py`.

**What a reviewer gets from a fresh clone, with no provider files needed:**
- The normalized, application-ready tables in `data/`: portfolio, metadata, 13,969 holdings rows (licensed identifiers removed), sectors, geography, sources and manifest.
- The 8 profile cards in `data/knowledge/`.
- The validation and test results.

With these, the application and the evaluation suite can run locally (`validate_data.py` needs only the standard library). To rebuild everything from source:
1. Run `pip install -r requirements-data.txt` and `python scripts/reference_data.py fetch`. This downloads the 11 automatically retrievable documents and raw files.
2. Place the manual downloads listed in [`data/manual_downloads/README.md`](../data/manual_downloads/README.md).
3. Run `build`.

Without the manual files, the build still succeeds and falls back to top-10 holdings and null values (tested). [`data/sample/`](../data/sample/) has a small synthetic dataset for schema demonstrations.

## 3.4 Calculation Definitions (accuracy notes)

- **Weight column.** Calculations use `weight_pct`, the provider's reported weight. Vanguard reports positions under 0.01% as "<0.01%". There `weight_pct` is null, and the calculation falls back to `mv_share_of_listed_pct`: market value ÷ the market value of all positions listed in the same file. That denominator is not total net assets, but for positions of 1% or more the two agree within 2% (relative).
- **Rounding.** Reported weights are rounded (Vanguard to 0.01 pp, FXAIX to 0.001 pp), so fund totals do not add to exactly 100% (VXUS's reported equity weights sum to 81.58%, because 7,453 rows are "<0.01%"). Results are shown to two decimals and are accurate to roughly ±0.1 pp, not exactly.
- **Weighted overlap vs. company-count overlap.** *Weighted overlap* between funds A and B = Σ over shared issuers of min(weight in A, weight in B): the share of the portfolios that is literally the same. *Company-count overlap* = the number of shared issuers. They can differ sharply: VTI and VGT share 317 issuers but have 32.7% weighted overlap.
- **Issuer aggregation.** Share classes (for example Alphabet A + C) are summed by `issuer_key` for company exposure; securities stay separate rows.
- **Not a synchronized snapshot.** Full holdings remove the "unknown beyond the top 10" gap, but each fund's file has its own date (2026-10-30 to 2026-12-17). Look-through results describe each fund **as of its own file date** and must be presented that way, not as exact current exposure.
- **The earlier 39.15% concentration figure.** It came from top-10 lists (2026-09-30) plus full QQQ and SCHD lists. For those same inputs it was a valid lower bound: every unlisted weight is ≥ 0, so adding holdings can only raise each company's exposure. It is **not** a lower bound for today's 37.17%, which uses later files with different weights (for example NVIDIA in VTI: 7.1% on 2026-09-30, 4.93% on 2026-11-30). The difference reflects the change in dates, not an error in either calculation.

## 3.5 Seed Readiness, Before and After

The seed set has 23 items (Q1–Q22 plus stretch S1). Q21 is a refusal question; its optional "existing NVIDIA exposure" statement needs data, so it is counted under data readiness.

| Readiness | Before full holdings | After | Items (after) |
|---|---|---|---|
| Ready | 7 | 7 | Q1–4, Q7, Q13, Q22 |
| Ready, holdings dates must be stated | — | 7 | Q5, Q6, Q10, Q11, Q12, Q21, S1 |
| Ready at runtime (needs live search) | 1 | 1 | Q16 |
| Partial | 8 | 1 | Q8 (country conventions differ by provider) |
| Behavior only (refusal, clarification, validation) | 7 | 7 | Q9, Q14, Q15, Q17–20 |
| **Total** | **23** | **23** | |

The Task 1 questions, portfolio and expected outputs are unchanged, and all Task 1 numeric expectations still hold (26.8%, 55.5%, ≈5.1%, ≈9.3%).

**Representative findings** (mixed holdings dates; see `data/validation_report.md`):
- **Overlap (Q5):** FXAIX/VTI weighted overlap 88.3%, FXAIX/QQQ 50.6%, QQQ/VGT 48.3%. VXUS overlaps 1.3% or less with every other fund.
- **Top 10 companies (Q6):** 37.17% of the portfolio. The largest are Apple $8,493, NVIDIA $7,103, Microsoft $6,157 and Alphabet $4,351.
- **+$5,000 SCHD (Q10, Q12):** 96 of SCHD's 98 stocks are already held through current funds; the top-10 share falls to 35.50%.
- **VOO vs. VTI (Q11):** VOO adds one issuer not in FXAIX; VTI adds 2,934 issuers worth 10.59% of VTI. Both cost 0.03%.
- **NVIDIA (S1):** $7,103 indirect + $4,500 direct = $11,603, or 10.45% of $111,000. VXUS holds none.
- **International (Q8):** VXUS is 5.07% of the portfolio; non-US look-through is about 5.41%, indicative only.

## 3.6 Known Data Limitations

1. **Dates differ.** Holdings: FXAIX 2026-10-30; Vanguard 2026-11-30; QQQ and SCHD 2026-12-17. Fees, returns and most breakdowns: 2026-09-30. Every answer states the dates it uses.
2. **BND holdings are missing.** Only bond breakdowns are available. BND is excluded from equity overlap and must be labeled that way.
3. **Rounded and partial weights** (see 3.4). VXUS's small positions rely on market-value shares.
4. **Classifications differ.**
   - Sectors use GICS, ICB and Invesco's labels, so there are no portfolio-wide sector totals until a mapping exists (Task 4).
   - The VTI and VXUS files' sub-industry scheme is unverified.
   - Country codes follow each provider's convention (for example, Vanguard codes Linde and Aon as US, while Fidelity lists them as developed markets).
5. **Provenance gaps.** For the 12 manual downloads, the exact file URLs were not recorded; only the origin site (from download metadata) and the file date are known. These gaps are flagged in `sources.csv`, not filled in.
6. **Identifier matching.**
   - Tickers are the cross-provider key for US-listed funds. They were verified against SEDOL (Vanguard and FXAIX) and CUSIP (FXAIX and QQQ), and all shared tickers match.
   - VXUS uses SEDOL. It joins a US-fund company only when the ticker or the full legal name also matches. This prevents false matches such as Pfizer Ltd (India) vs. Pfizer Inc, but name-based matching can still miss renamed or differently named issuers.
7. **Manual refresh.** Files from four providers (Vanguard, Fidelity, Invesco, Schwab) need a manual download to refresh; the build warns and falls back when a file is missing.

## 3.7 Chunking and Indexing Strategy (design; built in Task 4)

The corpus is short, structured regulatory documents: fact sheets of about 2 pages and prospectuses of 4–21 pages. Their meaning sits in named sections ("Investment objective", "Fees and expenses", "Principal risks", "Performance"). Numbers come from the structured tables, so RAG must return **the right section of the right fund's document**, with its date.

| Design choice | Decision | Why it fits this data |
|---|---|---|
| Splitting | **Section-aware recursive splitting.** First split on the document's headings. A section that fits stays whole, so a fee table or risk list is never cut in half. Longer sections are split recursively (paragraph, then line, then sentence). | Keeps each chunk about one topic of one fund, which makes citations precise. |
| Chunk size | **500 tokens**, with **75-token overlap** only inside long sections | Most sections fit in one chunk. The overlap keeps context across splits in long prospectus risk sections. Tuned in Task 6 if evaluations show a need. |
| Embeddings | **OpenAI `text-embedding-3-small`** | Low cost, and strong enough for a small English corpus. Fits the Task 1 cost target. |
| Vector database | **Qdrant, local (embedded) mode** (approved in Task 2) | No server to run, and payload filtering by ticker. The index is generated, rebuildable from `data/knowledge/` plus any local `data/documents/`, and never committed. |
| Retrieval baseline | **Dense semantic search, Top-K = 5 per targeted fund** | A simple, measurable baseline for Task 5. |
| Chunk metadata | `chunk_id`, `ticker`, `provider`, `doc_type`, `section`, `effective_date`, `page`, `source_url` (plus `doc_id` linking to `documents/manifest.csv`). Profile cards use `doc_type = fund_profile_card` and have no page number. | Enables ticker filters, as-of dates in answers, and page-level citations. |
| Multi-fund questions | **Ticker-aware retrieval:** detected tickers become a payload filter. For comparisons, retrieval runs **separately per fund** (Top-5 each) and the results are merged. | Prevents one fund's documents from crowding out another's ("compare VOO and VTI" gets both). |
| Deferred to Task 6 | Hybrid keyword + dense search, reranking, query rewriting and chunk-size tuning | Added only if Task 5 evaluations show retrieval errors. |

## 3.8 Data Governance

1. **Privacy and access.** The portfolio is fictional (Task 1). Account IDs are placeholders, and no real names, account numbers, SSNs or credentials appear in any dataset; the validator scans for these patterns. Real customer data would need authentication, per-user data isolation, encryption at rest, retention limits, and logs and traces with personal data removed.
   - **Who can see what.** **Today, in the public demo (no authentication):** anyone with the URL sees the same fictional portfolio. Thread and user IDs are kept in the browser and act as bearer tokens: anyone who has one can read that conversation, or read and delete those preferences. As operator, the owner can read every conversation in Neon and LangSmith; messages also go to OpenAI, and search queries to Tavily. This is acceptable only because the data is fictional. (Added 2026-12-21; the public demo and its access are described in [7.2](07-production-readiness.md#72-production-readiness-checklist).)
   - **Intended in production:** each investor sees only their own holdings, conversations and preferences, checked on the server against a signed-in identity rather than IDs sent by the browser. Operators and support see traces only with personal data removed, under role-based access. Developers and evaluations use fictional or anonymized data only. Provider-derived fund data is shown only as its licence allows.
2. **Provenance.** Every value carries a `source_id`, effective date, retrieval date and file checksum. Documents carry their publication date. Gaps (unrecorded download URLs) are flagged, never filled in, and answers cite source and date.
3. **Data quality.** Validation runs after every build (220 checks), with reproducible builds (9/9). Nulls are never treated as zero, reported values are kept separate from derived ones, and known limitations are labeled in answers.
4. **Licensing and access.**
   - **Committed** for reviewer reproducibility: normalized, attributed, dated datasets and the generated profile cards. The holdings file has licensed CUSIP, ISIN, SEDOL and FIGI identifiers removed; SEDOL-based keys are replaced with an opaque hash. **Excluded from Git**: provider PDFs, raw downloads, extracted provider text, the full identifier version (`data/local/`), credentials and vector indexes.
   - **Redistribution permission is unresolved** for the provider-derived facts and holdings weights. The repository is shared for evaluation with attribution, and the limitation is documented. If a provider objects, `fetch` + `build` (with manual downloads) recreate the data, and [`data/sample/`](../data/sample/) is a clearly labeled synthetic fallback.
   - **Proposed deployment** (subject to each provider's data-use terms): build and validate offline, load the derived tables into a private Neon database, and keep the RAG files and index in private storage, with credentials in Render environment variables.
   - **Private storage does not by itself make redistribution permitted.** Showing derived figures to public users still needs a terms review, or a licensed data feed.
5. **Security.** No secrets are in the repository, and the data scripts send only a generic User-Agent. Planned for Task 4:
   - API keys read from environment variables.
   - Read-only tools.
   - Retrieved web and document text treated as data, not as instructions, to resist prompt injection.
   - A public demo that exposes only the fictional portfolio.
   - Before real users: authentication, rate limiting and secret rotation.

## Task 3 Status: ✅ Data strategy complete, ⏳ index and live search deferred to Task 4

| Requirement (CHALLENGE.md) | Section | Status |
|---|---|---|
| 1. Data sources, the role of each, how they interact, and when the agent uses each | 3.1, 3.2 | ✅ Documented; structured data and documents ingested |
| 2. Chunking and indexing strategy, and why it fits this data | 3.7 | ✅ Designed; ⏳ **implementation in Task 4** |
| 3. Data governance (3–5 bullets) | 3.8 | ✅ |
| Eval-set questions written down (hint) | Task 1 §1.5; readiness in 3.5 | ✅ |
| Supporting evidence: ingestion, validation, reproducibility | 3.3, 3.4, 3.6 | ✅ |
| Reviewer reproducibility: distributable data and RAG knowledge in the repository | 3.3, 3.8 | ✅ |

**Deferred to Task 4:** chunking code and the Qdrant index; the Tavily `search_live_fund_data` tool; loading the tables into SQLite and Neon; the GICS/ICB/Invesco sector mapping; final model selection; deployment and private data access (subject to permissions).
