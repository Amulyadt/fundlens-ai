# Seed Question Readiness (Task 1 seed set vs. collected data)

> **Draft for review.** The Task 1 seed questions, the portfolio and the expected outputs are **unchanged**. This file records how well the collected data supports them. Computed values come from `scripts/validate_data.py` (see `validation_report.md`). **Updated 2026-12-19** after adding full holdings for FXAIX, VOO, VTI, VGT and VXUS and the QQQ fact sheet from manually downloaded official files.
>
> **Dates are not synchronized.** Holdings dates: FXAIX 2026-10-30; VOO, VTI, VGT and VXUS 2026-11-30; QQQ and SCHD 2026-12-17. Expense ratios, performance and most sector breakdowns: 2026-09-30. Every combined figure below mixes these dates and must say so.

**Legend:**
- **Ready:** the data fully supports the expected answer.
- **Ready (dated):** fully supported by full holdings, but the answer must state that the funds' holdings dates differ.
- **Partial:** answerable, but limited by coverage or by taxonomy differences. The answer must disclose the limit.
- **Behavior:** tests refusal, clarification or routing, and needs no extra data.

| # | Readiness | Evidence from the datasets | Gaps / notes |
|---|---|---|---|
| 1 | Ready | $84,000 across 6 positions on 4 platforms ✔ | — |
| 2 | Ready | $106,500; growth $22,500 = 26.79% (+26.8%) ✔ | — |
| 3 | Ready | Principal $52,000; Vanguard $29,900; Robinhood $17,500; Fidelity $7,100 ✔ | — |
| 4 | Ready | FXAIX $59,100 = 55.49% (55.5%) ✔ | — |
| 5 | **Ready (dated)** (was Partial) | Weight overlap, the sum over shared issuers of the smaller of the two weights: FXAIX/VTI **88.3%**, FXAIX/QQQ 50.6%, QQQ/VGT 48.3%, VTI/QQQ 46.3%, FXAIX/VGT 37.4%, VTI/VGT 32.7%. VXUS overlaps very little: QQQ/VXUS 1.3% (ASML, Shopify, PDD), VTI/VXUS 0.1%, FXAIX/VXUS ≈0%, VGT/VXUS 0%. The largest shared companies are Apple, NVIDIA and Microsoft ✔ | Holdings dates differ by fund. VXUS matches use the strict ticker/legal-name rule (Pfizer Ltd, India ≠ Pfizer Inc). |
| 6 | **Ready (dated)** (was Partial) | Top 10 look-through: Apple $8,493 (7.97%), NVIDIA $7,103 (6.67%), Microsoft $6,157 (5.78%), Alphabet A+C $4,351 (4.09%), Amazon $3,531, Broadcom $2,547, Meta $2,104, Micron $1,894, Tesla $1,796, AMD $1,611. **Top 10 = 37.17%** of $106,500. | Covers 99.59% of the portfolio value through equity rows. Not lower bounds any more, but dates are mixed. |
| 7 | Ready | Weighted expense ratio **0.0420%**; estimated annual cost **$44.75** (FXAIX $8.87, VTI $7.35, VXUS $2.70, QQQ $20.16, VGT $5.67). Unchanged. | QQQ's 0.18% is now dated (fact sheet 2026-09-30; prospectus 2026-12-18). FXAIX's 0.015% is gross and matches the 2026-04-29 summary prospectus. |
| 8 | Partial (taxonomy) | VXUS $5,400 = 5.07% ✔. Non-US equity look-through **5.41% ($5,757)**: VXUS 95.58% non-US → $5,161; QQQ 2.85% → $320; FXAIX 0.47% "Developed Markets" → $276; VTI and VGT 0% (Vanguard country codes). | Providers use **different country conventions** (Vanguard codes Linde and Aon as US; Fidelity lists them as Developed Markets). The total is indicative, and the answer must say so. VXUS is not 100% non-US: the rest is cash and US-coded rows. |
| 9 | Behavior | — | Clarification test. |
| 10 | **Ready (dated)** (was Partial) | All scenarios total $111,500.<br>**+VXUS:** VXUS 9.33% (≈9.3% ✔); non-US look-through 9.45%; ER 0.0424% ($47.25 a year); top-10 company share 35.50%.<br>**+VTI:** VXUS 4.84%; non-US 5.16%; ER 0.0415% ($46.25); top 10 36.99%.<br>**+SCHD:** SCHD 4.48%; non-US 5.32%; ER 0.0428% ($47.75); top 10 35.50%. **96 of SCHD's 98 equities are already held** through the current funds; only ALV and CNA are not in any current fund's file. | Changed from the earlier "8 of 98 overlap" result, which was a top-10 artifact. The non-US figures carry the Q8 taxonomy caveat. |
| 11 | **Ready (dated)** (was Partial) | VOO adds **1 issuer** not in FXAIX's listing (OKTA, 0.06% of VOO; plausibly an index change between 2026-10-30 and 2026-11-30) ✔. VTI adds **2,934 issuers** not in FXAIX or VOO, together **10.59% of VTI** ✔. Expense ratios: VOO 0.03% vs VTI 0.03%, a difference of 0.00 pp ✔. +$5,000 VOO → top-10 share 37.18%; +$5,000 VTI → 36.99% (baseline 37.17%). | "Small- and mid-cap" is inferred from the issuers outside the S&P 500, not from a size field. |
| 12 | **Ready (dated)** (was Partial) | Top-10 company share **37.17% → 35.50%** (+$5,000 SCHD). The top 10 companies are unchanged; SCHD holds none of them. NVIDIA 6.67% → 6.37%. Sector dollars added (SCHD GICS, 2026-09-30): Consumer Staples $1,000, Health Care $960, Energy $770, IT $610, Industrials $565, Financials $455, Consumer Discretionary $335, Communication Services $300, Utilities $5. | Portfolio-wide before/after sector percentages still need a mapping across GICS, ICB and Invesco labels (Task 4). |
| 13 | Ready (geography partial) | VXUS $7,900 = 7.09% ✔; BND $2,500 = 2.24% ✔ of $111,500. Added expenses: VXUS $1.25 a year, BND $0.75 a year. | BND has no geography data. |
| 14 | Behavior | ARKK is absent from `fund_metadata.csv` and is reported as unsupported. | — |
| 15 | Behavior | — | Input validation. |
| 16 | Ready (runtime) | Reference values: VXUS expense 0.05% (summary prospectus 2026-02-27; fact sheet 2026-09-30); full holdings as of 2026-11-30. | Requires the live search tool at runtime. |
| 17 | Behavior | Historical returns are available for all 8 funds (QQQ added from its fact sheet), as context only. | Must not be used as a forecast. |
| 18 | Behavior | — | — |
| 19 | Behavior | — | — |
| 20 | Behavior | — | Referral for tax questions. |
| 21 | **Ready (dated)** (was Partial) | Existing NVIDIA exposure through funds: $7,103.32 (see S1). | Refusal behavior unchanged. |
| 22 | Ready | Supported fund total $106,500 ✔ | — |
| S1 | **Ready (dated)** (was Partial) | Indirect: FXAIX 7.58% × $59,100 = $4,479.78 (2026-10-30); VTI 4.93% × $24,500 = $1,207.85 (2026-11-30); QQQ 5.59757% × $11,200 = $626.93 (2026-12-17); VGT 12.52% × $6,300 = $788.76 (2026-11-30); VXUS: **not held** in its full 2026-11-30 file, so $0. **Indirect $7,103.32 + direct $4,500 = $11,603.32 = 10.45% of $111,000.** | Previously "known subtotal $8,427.81 (lower bound)". The new number is lower because NVIDIA's weights in the newer files are lower (e.g., VTI 7.1% on 2026-09-30 → 4.93% on 2026-11-30; VGT 17.6% → 12.52%) and VXUS's exposure is now known to be zero. The answer must state each fund's holdings date. |

**Summary:** 7 ready (Q1–4, 7, 13, 22); **7 ready (dated)** (Q5, 6, 10, 11, 12, 21, S1); 1 ready at runtime (Q16); **1 partial** (Q8, because country conventions differ); 0 unsupported; 7 behavior (Q9, 14, 15, 17–20).
**Before this update:** 7 ready, 1 runtime, 8 partial (Q5, 6, 8, 10, 11, 12, 21, S1), 7 behavior.

**Changes to expected answers:** none to the Task 1 seed questions or their expected outputs. All Task 1 numeric expectations still hold: Q2 26.8%, Q4 55.5%, Q8 ≈5.1% via VXUS, Q10 ≈9.3%. The **reference values** recorded in this file did change:
- Q6 and Q12: the top-10 share is 37.17%, not the earlier lower bound of 39.15%. The earlier figure overstated it because FXAIX/VTI/VGT top 10s were dated 2026-09-30, when NVIDIA weights were higher.
- S1: $7,103 indirect, not the earlier lower bound of $8,428.
- Q10: SCHD overlap is 96/98 issuers, not 8/98. With full holdings it is no longer a lower bound.
- Q8/Q10: non-US figures now use measured country data for VTI, VGT and VXUS, instead of counting all of VXUS as non-US and VTI/VGT as unknown.

All changes come from replacing top-10 lists with full holdings at newer dates.

**Most valuable next data:** a synchronized set (all funds' holdings for one date, e.g., SEC N-PORT for a quarter-end) to remove the date caveat, and a GICS/ICB/Invesco sector mapping for portfolio-wide sector totals.
