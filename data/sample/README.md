# Synthetic sample data (public)

**Everything in this folder is fictional.** It was written by hand to show the schema of
`data/fund_holdings.csv`. It is not a copy or subset of any provider's holdings. Fund tickers (`SYNUS`, `SYNXUS`),
company names, tickers, keys, weights, market values, dates (2000) and country code `ZZ` are invented.
It has the same columns as the distributable `data/fund_holdings.csv` (no CUSIP, ISIN, SEDOL or FIGI); the `SID:SYN...` keys are placeholders.

The sample shows the conventions used in the real dataset:
- two share classes of one issuer (`EXA` + `EXC` → one `issuer_key`)
- a `<0.01%` row (`weight_pct` null, `weight_reported` kept, `mv_share_of_listed_pct` set)
- a cash row
- an overlap between two funds
- funds with different holdings dates

The real distributable dataset is `data/fund_holdings.csv` (identifiers removed). This sample is the fallback
if provider-derived data ever has to be withdrawn from the repository. See `data/DATA_DICTIONARY.md` → Redistribution.
