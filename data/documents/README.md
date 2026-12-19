# Fund documents for RAG

One folder per fund ticker. `manifest.csv` lists every document with its title, source URL, publication date, data effective date, retrieval date, page count and SHA-256 checksum. It also lists documents that were identified but could not be collected.

The PDFs and their extracted `.txt` files are **not committed**: they are copyrighted provider materials and redistribution has not been confirmed. To recreate them:

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-data.txt
python scripts/reference_data.py fetch    # downloads retrievable sources
python scripts/reference_data.py build    # rebuilds CSVs and writes extracted .txt next to each PDF
```

`fetch` downloads the providers' current versions. If a provider has published a newer document, compare its checksum with `manifest.csv` and update the dated file names in `scripts/reference_data.py`.

`fetch` cannot download the SCHD, FXAIX summary prospectus and holdings listing, or QQQ fact sheet and prospectus files, because those providers block automated requests. `build` copies the manually downloaded PDFs from `data/manual_downloads/<TICKER>/` into `<TICKER>/` (see `data/manual_downloads/README.md`). The manifest has 16 documents with `rag_status=include` and 2 excluded documents (the multi-fund SCHD performance summary and the FXAIX holdings listing), both used as structured data only.
