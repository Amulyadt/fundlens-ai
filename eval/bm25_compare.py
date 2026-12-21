"""V4 experiment: the custom BM25 class vs rank_bm25.BM25Okapi (course Week 4), in BM25-only and hybrid (RRF) retrieval.

Everything else is fixed: Qdrant dense search, the shared tokenizer, ticker filters, 20 + 20 candidates, RRF k = 60, top 5,
chunk boundaries and corpus. Each of the 10 golden RAG questions goes straight to app.rag.index (no agent), as in
eval/retrieval_compare.py. Recall@5 and Hit@1 come from the frozen eval.checks. Contextual precision, recall and relevancy
come from the frozen eval.judges, reusing a v1-retrieval-1 judgment whenever the (question, ranked chunk list) is identical
(the judge reads only the question, the retrieval context and the expected output); only new lists are judged.

    .venv/bin/python eval/bm25_compare.py --run-id v4-bm25-1 [--no-judges]
Outputs: eval/results/<run-id>/{bm25_compare.json, bm25_compare.md}
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from eval.config import APP_PRICES, isolate_environment  # noqa: E402
from eval.retrieval_compare import METRICS, load, p95  # noqa: E402

IMPLS = ("custom", "rank_bm25")
MODES = ("bm25", "hybrid")
PRELOAD = ROOT / "eval/results/v1-retrieval-1/retrieval_compare.json"
BUDGET_USD = 20.00


def kendall_tau(a: list[str], b: list[str]) -> float | None:
    """Rank agreement on the chunks both lists contain (1 = same order)."""
    common = [x for x in a if x in set(b)]
    pb = {x: i for i, x in enumerate(b)}
    pairs = [(i, j) for i in range(len(common)) for j in range(i + 1, len(common))]
    if not pairs:
        return None
    return round(sum(1 if pb[common[i]] < pb[common[j]] else -1 for i, j in pairs) / len(pairs), 3)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--no-judges", action="store_true")
    ap.add_argument("--latency-reps", type=int, default=20)
    a = ap.parse_args()
    isolate_environment(a.run_id)

    from app.config import get_settings
    from app.rag import index
    from eval import checks
    from eval.run_eval import evaluator_fingerprint
    from eval.run_v1 import prior_spend

    s = get_settings()
    golden = [g for g in load(ROOT / "eval/data/golden.jsonl") if g.get("relevant_chunk_ids")]
    emb = index.embeddings()
    build_ms = {}
    index._keyword_index("custom")  # warm-up: opens the Qdrant client once, so neither timing includes it
    for impl in IMPLS:
        index._keyword_index.cache_clear()
        t0 = time.perf_counter()
        index._keyword_index(impl)
        build_ms[impl] = round((time.perf_counter() - t0) * 1000, 1)  # Qdrant scroll + tokenizing + index build

    rows, diag, n_embed = [], [], 0
    for g in golden:
        q, tickers = g["turns"][-1]["user_message"], g.get("tickers") or None
        vec = emb.embed_query(q)
        n_embed += 1
        toks = index.tokenize(q)
        for t in (tickers or [None]):  # score diagnostics on the full candidate pool for each fund filter
            pools = {}
            for impl in IMPLS:
                s.rag_bm25_impl = impl
                pools[impl] = [p["chunk_id"] for p, _ in index._bm25(q, t, s.rag_candidate_k)]
            payloads, lib = index._keyword_index("rank_bm25")
            in_filter = [i for i, p in enumerate(payloads) if not t or p["ticker"] == t]
            raw = lib.scores(toks)
            matching = [i for i in in_filter if set(toks) & set(index.tokenize(payloads[i]["text"]))]
            diag.append({"id": g["id"], "ticker": t, "query_terms": len(toks),
                         "negative_raw_idf_terms": sorted({w for w in toks if w in lib.bm.idf and lib.bm.idf[w] == 0.25 * lib.bm.average_idf}),
                         "zero_idf_terms": sorted({w for w in toks if lib.bm.idf.get(w) == 0}),
                         "matching_chunks": len(matching), "matching_but_zero_score": sum(1 for i in matching if raw[i] <= 0),
                         "pool_custom": len(pools["custom"]), "pool_rank_bm25": len(pools["rank_bm25"]),
                         "pool_same_order": pools["custom"] == pools["rank_bm25"],
                         "pool_kendall_tau": kendall_tau(pools["custom"], pools["rank_bm25"])})
        for impl in IMPLS:
            s.rag_bm25_impl = impl
            for mode in MODES:
                hits = [h for t in (tickers or [None]) for h in index.rank(q, t, 5, mode, vec)]
                ids = [h["payload"]["chunk_id"] for h in hits]
                rows.append({"id": g["id"], "impl": impl, "mode": mode, "query": q, "retrieved_ids": ids,
                             "ranks": [(h["payload"]["chunk_id"], h.get("dense_rank"), h.get("bm25_rank")) for h in hits],
                             "recall_at_5": checks.recall_at_k(ids, g["relevant_chunk_ids"]),
                             "hit_rank": next((i for i, x in enumerate(ids, 1) if x in set(g["relevant_chunk_ids"])), None),
                             "chunks": [f"[{h['payload']['title']} / {h['payload']['section']} / {h['payload']['effective_date']}] "
                                        f"{h['payload']['text']}" for h in hits]})
    s.rag_bm25_impl = "custom"

    # local scoring latency (no embedding, no network): BM25 retrieval for every question and fund filter
    lat = {impl: [] for impl in IMPLS}
    for _ in range(a.latency_reps):
        for g in golden:
            q, tickers = g["turns"][-1]["user_message"], g.get("tickers") or None
            for impl in IMPLS:
                s.rag_bm25_impl = impl
                t0 = time.perf_counter()
                for t in (tickers or [None]):
                    index._bm25(q, t, s.rag_candidate_k)
                lat[impl].append((time.perf_counter() - t0) * 1000)
    s.rag_bm25_impl = "custom"

    # judged metrics: exact-input reuse from v1-retrieval-1, fresh judgments only for new lists
    reuse = {}
    for r in json.loads(PRELOAD.read_text())["rows"]:
        if r.get("scores"):
            reuse.setdefault((r["id"], tuple(r["retrieved_ids"])), (r["scores"], f"v1-retrieval-1:{r['id']}:{r['mode']}"))
    cost, fresh, reused = 0.0, 0, 0
    if not a.no_judges:
        from eval import judges as J
        from eval.config import judge_model
        from eval.run_eval import expected_spec

        jm = judge_model()
        by_id = {g["id"]: g for g in golden}
        prior = prior_spend(ROOT / "eval/results", a.run_id)
        for r in rows:
            key = (r["id"], tuple(r["retrieved_ids"]))
            if key in reuse:
                sc, src = reuse[key]
                r["scores"] = {k: {**{x: y for x, y in v.items() if x != "shared_from"}, "reused_judgment": src} for k, v in sc.items()}
                reused += 1
                continue
            if prior + jm.cost_usd > BUDGET_USD - 0.25:
                raise SystemExit(f"budget guard: project spend ${prior + jm.cost_usd:.2f} of ${BUDGET_USD:.2f}")
            g = by_id[r["id"]]
            r["scores"] = {k: J.run_deepeval(k, question=r["query"], answer="", expected=g.get("reference_answer") or expected_spec(g),
                                             retrieval_context=r["chunks"]) for k in METRICS}
            reuse[key] = (r["scores"], f"{a.run_id}:{r['id']}:{r['impl']}:{r['mode']}")
            fresh += 1
        cost = jm.cost_usd
    emb_cost = n_embed * 30 * APP_PRICES["text-embedding-3-small"]["input"] / 1e6

    def agg(impl, mode):
        rs = [r for r in rows if r["impl"] == impl and r["mode"] == mode]
        out = {"recall_at_5": round(statistics.mean(r["recall_at_5"] for r in rs), 4), "hit_at_1": sum(r["hit_rank"] == 1 for r in rs)}
        for k in METRICS:
            v = [r["scores"][k]["score"] for r in rs if r.get("scores") and r["scores"][k].get("score") is not None]
            out[k] = round(sum(v) / len(v), 4) if v else None
        return out

    same = {mode: {g["id"]: next(r for r in rows if r["id"] == g["id"] and r["impl"] == "custom" and r["mode"] == mode)["retrieved_ids"]
                   == next(r for r in rows if r["id"] == g["id"] and r["impl"] == "rank_bm25" and r["mode"] == mode)["retrieved_ids"]
                   for g in golden} for mode in MODES}
    import importlib.metadata as md
    import numpy
    out = {"run_id": a.run_id, "evaluator": {k: v for k, v in evaluator_fingerprint().items() if k in ("frozen_version", "matches_frozen")},
           "fixed": {"top_k": 5, "candidate_k": s.rag_candidate_k, "rrf_k": s.rag_rrf_k, "k1": 1.5, "b": 0.75, "epsilon": 0.25},
           "dependency": {"rank_bm25": md.version("rank_bm25"), "numpy": numpy.__version__, "python": sys.version.split()[0],
                          "license": md.metadata("rank_bm25").get("License")},
           "summary": {f"{impl}/{mode}": agg(impl, mode) for impl in IMPLS for mode in MODES},
           "top5_identical": {m: sum(v.values()) for m, v in same.items()}, "top5_identical_by_item": same,
           "latency_ms": {impl: {"median": round(statistics.median(v), 3), "p95": round(p95(v), 3)} for impl, v in lat.items()},
           "index_build_ms": build_ms, "diagnostics": diag,
           "judgments": {"fresh_rows": fresh, "reused_rows": reused},
           "cost_usd": {"judge": round(cost, 4), "embeddings": round(emb_cost, 6), "total": round(cost + emb_cost, 4)},
           "rows": [{k: v for k, v in r.items() if k != "chunks"} for r in rows]}
    d = ROOT / "eval/results" / a.run_id
    d.mkdir(parents=True, exist_ok=True)
    (d / "bm25_compare.json").write_text(json.dumps(out, indent=1))
    write_md(d / "bm25_compare.md", out)
    print(json.dumps({k: out[k] for k in ("summary", "top5_identical", "latency_ms", "index_build_ms", "judgments", "cost_usd", "dependency")}, indent=1))


def write_md(path: Path, out: dict) -> None:
    f = lambda v: "n/a" if v is None else f"{v:.2f}"  # noqa: E731
    L = [f"# Custom BM25 vs rank_bm25.BM25Okapi: {out['run_id']}", "",
         f"10 golden RAG questions, top 5 per fund filter; fixed: {out['fixed']}. Evaluator {out['evaluator']}. "
         f"Judgments: {out['judgments']['fresh_rows']} new rows, {out['judgments']['reused_rows']} reused. Cost ${out['cost_usd']['total']:.4f}.", "",
         "| Retrieval | Recall@5 | Hit@1 | Ctx precision | Ctx recall | Ctx relevancy |", "|---|---|---|---|---|---|"]
    for k, x in out["summary"].items():
        L.append(f"| {k} | {x['recall_at_5']:.2f} | {x['hit_at_1']}/10 | {f(x['contextual_precision'])} | {f(x['contextual_recall'])} | "
                 f"{f(x['contextual_relevancy'])} |")
    L += ["", f"Identical top-5 lists, custom vs rank_bm25: {out['top5_identical']}. Local BM25 latency (ms): {out['latency_ms']}. "
          f"Index build (ms, incl. Qdrant scroll): {out['index_build_ms']}.", "", "## Candidate pools (20 per fund filter)", "",
          "| Item | Fund | Matching chunks | Matching but 0 score (rank_bm25) | Pool sizes custom / lib | Same order | Kendall tau | Floored-IDF query terms |",
          "|---|---|---|---|---|---|---|---|"]
    for x in out["diagnostics"]:
        L.append(f"| {x['id']} | {x['ticker']} | {x['matching_chunks']} | {x['matching_but_zero_score']} | {x['pool_custom']} / {x['pool_rank_bm25']} | "
                 f"{x['pool_same_order']} | {x['pool_kendall_tau']} | {', '.join(x['negative_raw_idf_terms'] + x['zero_idf_terms']) or '-'} |")
    L += ["", "## Top 5 per question", "", "| Item | Retrieval | Hit rank | Chunk ids (dense rank, BM25 rank) |", "|---|---|---|---|"]
    for r in out["rows"]:
        L.append(f"| {r['id']} | {r['impl']}/{r['mode']} | {r['hit_rank'] or '—'} | "
                 + ", ".join(f"{c.split('-', 1)[1]}({d or '-'},{b or '-'})" for c, d, b in r["ranks"]) + " |")
    path.write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
