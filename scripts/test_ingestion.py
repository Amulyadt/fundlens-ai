"""Reproducibility tests for scripts/reference_data.py build (needs the same Python env as the build).

    python scripts/test_ingestion.py

Runs everything in temporary copies of the repository's scripts/ and data/ folders, so the real
data/ files and the original manual downloads are never moved, deleted or rewritten:

1. repeat:  build twice in one temp copy -> every output CSV is byte-identical (idempotent, deterministic)
2. equal:   the temp build output equals the CSVs currently in data/ (data/ is what the script produces)
3. missing: build in a temp copy WITHOUT data/manual_downloads/<fund>/ files -> the build still succeeds,
            the manual sources are marked manual_download_missing, Vanguard/FXAIX fall back to their
            fact-sheet / quarterly-review top 10 (coverage top_10_only), and SCHD/QQQ manual values are null.

Writes data/ingestion_test_results.csv (read by validate_data.py).
"""

import csv
import hashlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ["fund_metadata.csv", "fund_holdings.csv", "fund_sectors.csv", "fund_geography.csv", "sources.csv",
           "extraction_checks.csv", "documents/manifest.csv", "local/fund_holdings_full.csv"]
OUTPUTS += [f"knowledge/{t}.md" for t in ["FXAIX", "VOO", "VTI", "QQQ", "VXUS", "VGT", "SCHD", "BND"]]


def copy_repo(dest, with_manual):
    shutil.copytree(ROOT / "scripts", dest / "scripts")
    ignore = shutil.ignore_patterns("*.pdf", "*.csv", "*.txt") if not with_manual else None
    for item in (ROOT / "data").iterdir():
        if item.name == "manual_downloads":
            shutil.copytree(item, dest / "data/manual_downloads", ignore=ignore)  # README.md kept either way
        elif item.is_dir():
            shutil.copytree(item, dest / "data" / item.name)
        else:
            shutil.copy2(item, dest / "data" / item.name)


def build(dest):
    r = subprocess.run([sys.executable, str(dest / "scripts/reference_data.py"), "build"], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def digests(base):
    return {f: hashlib.sha256((base / "data" / f).read_bytes()).hexdigest() for f in OUTPUTS}


def rows(base, name):
    with open(base / "data" / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


results = []


def record(test, ok, detail):
    results.append(dict(test=test, status="PASS" if ok else "FAIL", detail=detail))
    print(f"{'PASS' if ok else 'FAIL'} {test}: {detail}")


with tempfile.TemporaryDirectory() as tmp:
    a = Path(tmp) / "full"
    (a / "data").mkdir(parents=True)
    copy_repo(a, with_manual=True)
    code1, _ = build(a)
    h1 = digests(a)
    code2, _ = build(a)
    h2 = digests(a)
    record("repeat: two builds give byte-identical outputs", code1 == code2 == 0 and h1 == h2,
           f"exit codes {code1}/{code2}; differing files: {[f for f in OUTPUTS if h1[f] != h2[f]] or 'none'}")
    current = {f: hashlib.sha256((ROOT / "data" / f).read_bytes()).hexdigest() for f in OUTPUTS}
    record("equal: data/ CSVs equal a fresh build", current == h1,
           f"differing files: {[f for f in OUTPUTS if current[f] != h1[f]] or 'none'}")

    b = Path(tmp) / "missing"
    (b / "data").mkdir(parents=True)
    copy_repo(b, with_manual=False)
    # Also remove copies of manual PDFs that earlier builds placed in data/documents, so nothing manual remains.
    manual_docs = [r["local_path"] for r in rows(a, "documents/manifest.csv") if r["acquisition_method"] == "manual_download"]
    for p in manual_docs:
        (b / p).unlink(missing_ok=True)
        (b / p).with_suffix(".txt").unlink(missing_ok=True)
    code, out = build(b)
    record("missing: build succeeds without manual downloads", code == 0, f"exit code {code}; "
           f"{out.count('manual input missing')} 'manual input missing' warnings")
    if code == 0:
        src = {r["source_id"]: r for r in rows(b, "sources.csv")}
        manual = [s for s in src.values() if s["acquisition_method"] == "manual_download"]
        record("missing: manual sources marked manual_download_missing",
               bool(manual) and all(s["access_status"] == "manual_download_missing" and not s["sha256"] for s in manual),
               f"{len(manual)} manual sources")
        meta = {r["fund_ticker"]: r for r in rows(b, "fund_metadata.csv")}
        fallback = {t: meta[t]["holdings_coverage"] for t in ["VOO", "VTI", "VGT", "VXUS", "FXAIX"]}
        record("missing: Vanguard and FXAIX fall back to top-10 holdings", set(fallback.values()) == {"top_10_only"}, str(fallback))
        record("missing: SCHD has no holdings or expense ratio (null, not zero)",
               meta["SCHD"]["holdings_coverage"] == "none" and meta["SCHD"]["expense_ratio_pct"] == "",
               f"coverage {meta['SCHD']['holdings_coverage']}; ER '{meta['SCHD']['expense_ratio_pct']}'")
        record("missing: QQQ keeps automated data, loses fact-sheet performance",
               meta["QQQ"]["holdings_coverage"] == "full" and meta["QQQ"]["nav_return_1y_pct"] == "",
               f"coverage {meta['QQQ']['holdings_coverage']}; 1y NAV '{meta['QQQ']['nav_return_1y_pct']}'; "
               f"ER source {meta['QQQ']['expense_ratio_source_id']}")
        docs = rows(b, "documents/manifest.csv")
        record("missing: manual documents absent from the RAG manifest",
               not any(d["acquisition_method"] == "manual_download" and d.get("rag_status") == "include" for d in docs),
               f"{sum(d.get('rag_status') == 'include' for d in docs)} RAG documents remain")
    record("originals untouched: manual downloads still present",
           all((ROOT / r["local_path"]).exists() for r in rows(ROOT, "sources.csv") if r["acquisition_method"] == "manual_download"),
           "checked every manual source local_path in data/sources.csv")

with open(ROOT / "data/ingestion_test_results.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["test", "status", "detail"])
    w.writeheader()
    w.writerows(results)
sys.exit(1 if any(r["status"] == "FAIL" for r in results) else 0)
