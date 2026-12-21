"""Task 6 V1: retriever-level comparison of dense, BM25 and hybrid (RRF) retrieval on the golden RAG items.

Each RAG question is sent, with its labelled tickers, straight to app.rag.index (no agent), the same way as the frozen
evaluator's retriever-level check (run_eval.component_retrieval). Scored with the frozen evaluator v1.1.1: recall@5 from
eval.checks and DeepEval contextual precision, recall and relevancy from eval.judges, with the same inputs as the baseline.

    .venv/bin/python eval/retrieval_compare.py --run-id v1-retrieval-1
    .venv/bin/python eval/retrieval_compare.py --run-id v1-retrieval-1 --no-judges     # ranks, recall@5 and latency only

Identical (question, ranked chunk list) pairs are judged once and the scores are shared across modes (`shared_from`), so
modes that return the same list get the same score and the judge's temperature-1 variance cannot create a false difference.
Outputs: eval/results/<run-id>/{retrieval_compare.json, retrieval_compare.md}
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

MODES = ("dense", "bm25", "hybrid")
METRICS = ("contextual_precision", "contextual_recall", "contextual_relevancy")
BASELINE = ROOT / "eval/results/baseline-1-v1.1.1/cases.jsonl"
RAW = ROOT / "eval/results/baseline-1/raw_responses.jsonl"


def load(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def p95(xs: list[float]) -> float:
    xs = sorted(xs)
    return xs[min(len(xs) - 1, round(0.95 * (len(xs) - 1)))]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--no-judges", action="store_true")
    ap.add_argument("--latency-reps", type=int, default=5)
    a = ap.parse_args()
    isolate_environment(a.run_id)

    from app.rag import index
    from eval import checks
    from eval.run_eval import evaluator_fingerprint

    fp = evaluator_fingerprint()
    golden = [g for g in load(ROOT / "eval/data/golden.jsonl") if g.get("relevant_chunk_ids")]
    base = {c["id"]: c["scores"].get("retrieval_component", {}) for c in load(BASELINE)}
    answers = {r["id"]: r["turns"][-1]["answer"] for r in load(RAW)}
    emb = index.embeddings()

    # 1. Rankings (one query embedding per question, shared by dense and hybrid)
    rows, n_embed = [], 0
    for g in golden:
        q, tickers = g["turns"][-1]["user_message"], g.get("tickers") or None
        vec = emb.embed_query(q)
        n_embed += 1
        for mode in MODES:
            hits = [h | {"ticker_filter": t} for t in (tickers or [None]) for h in index.rank(q, t, 5, mode, vec)]
            ids = [h["payload"]["chunk_id"] for h in hits]
            rows.append({"id": g["id"], "mode": mode, "query": q, "tickers": tickers, "relevant_ids": g["relevant_chunk_ids"],
                         "retrieved": [{"pos": i, "chunk_id": h["payload"]["chunk_id"], "section": h["payload"]["section"],
                                        "chars": len(h["payload"]["text"]), "score": round(h["score"], 4),
                                        "dense_rank": h.get("dense_rank"), "bm25_rank": h.get("bm25_rank")} for i, h in enumerate(hits, 1)],
                         "retrieved_ids": ids, "recall_at_5": checks.recall_at_k(ids, g["relevant_chunk_ids"]),
                         "hit_rank": next((i for i, x in enumerate(ids, 1) if x in set(g["relevant_chunk_ids"])), None),
                         "chunks": [f"[{h['payload']['title']} / {h['payload']['section']} / {h['payload']['effective_date']}] "
                                    f"{h['payload']['text']}" for h in hits]})
    dense_same_as_v0 = {r["id"]: r["retrieved_ids"] == base.get(r["id"], {}).get("retrieved_ids") for r in rows if r["mode"] == "dense"}

    # 2. Retrieval latency through the public search() path (embedding included where the mode needs it)
    lat = {m: {"total_ms": [], "local_ms": []} for m in MODES}
    for _ in range(a.latency_reps):
        for g in golden:
            q, tickers = g["turns"][-1]["user_message"], g.get("tickers") or None
            for mode in MODES:
                t0 = time.perf_counter()
                index.search(q, tickers, 5, mode)
                lat[mode]["total_ms"].append((time.perf_counter() - t0) * 1000)
                n_embed += mode != "bm25"
            vec = emb.embed_query(q)
            n_embed += 1
            for mode in MODES:
                t0 = time.perf_counter()
                for t in (tickers or [None]):
                    index.rank(q, t, 5, mode, vec)
                lat[mode]["local_ms"].append((time.perf_counter() - t0) * 1000)
    latency = {m: {k: {"median": round(statistics.median(v), 2), "p95": round(p95(v), 2), "n": len(v)} for k, v in d.items()}
               for m, d in lat.items()}

    # 3. Judged contextual metrics (frozen evaluator), deduplicated by identical ranked lists
    cost = 0.0
    if not a.no_judges:
        from eval import judges as J
        from eval.config import judge_model
        from eval.run_eval import expected_spec

        jm = judge_model()
        seen: dict[tuple, dict] = {}
        by_id = {g["id"]: g for g in golden}
        for r in rows:
            key = (r["id"], tuple(r["retrieved_ids"]))
            if key in seen:
                r["scores"] = {k: {**v, "shared_from": seen[key]["mode"]} for k, v in seen[key]["scores"].items()}
                continue
            g = by_id[r["id"]]
            r["scores"] = {k: J.run_deepeval(k, question=r["query"], answer=answers.get(r["id"], ""),
                                             expected=g.get("reference_answer") or expected_spec(g), retrieval_context=r["chunks"])
                           for k in METRICS}
            seen[key] = r
        cost = jm.cost_usd
    emb_cost = n_embed * 30 * APP_PRICES["text-embedding-3-small"]["input"] / 1e6

    def mean(mode, k):
        v = [r["scores"][k]["score"] for r in rows if r["mode"] == mode and r.get("scores") and r["scores"][k]["score"] is not None]
        return round(sum(v) / len(v), 4) if v else None

    summary = {m: {"recall_at_5": round(statistics.mean(r["recall_at_5"] for r in rows if r["mode"] == m), 4),
                   "hit_at_1": sum(r["hit_rank"] == 1 for r in rows if r["mode"] == m),
                   "mean_chunks_returned": round(statistics.mean(len(r["retrieved_ids"]) for r in rows if r["mode"] == m), 2),
                   **{k: mean(m, k) for k in METRICS}, "latency_ms": latency[m]} for m in MODES}
    out = {"run_id": a.run_id, "evaluator": {"version": fp.get("frozen_version"), "matches_frozen": fp.get("matches_frozen")},
           "items": [g["id"] for g in golden], "top_k": 5, "dense_identical_to_v0_baseline": dense_same_as_v0,
           "summary": summary, "cost_usd": {"judge": round(cost, 4), "embeddings": round(emb_cost, 6), "total": round(cost + emb_cost, 4)},
           "rows": [{k: v for k, v in r.items() if k != "chunks"} for r in rows]}
    d = ROOT / "eval/results" / a.run_id
    d.mkdir(parents=True, exist_ok=True)
    (d / "retrieval_compare.json").write_text(json.dumps(out, indent=1))
    write_md(d / "retrieval_compare.md", out)
    print(json.dumps({"summary": summary, "cost_usd": out["cost_usd"], "dense_identical_to_v0": all(dense_same_as_v0.values()),
                      "evaluator": out["evaluator"]}, indent=1))


def write_md(path: Path, out: dict) -> None:
    s = out["summary"]
    f = lambda v: "n/a" if v is None else f"{v:.2f}"  # noqa: E731
    L = [f"# Retriever-level comparison: {out['run_id']}", "",
         f"Items: {len(out['items'])} golden RAG questions, top-5 per fund filter. Evaluator {out['evaluator']['version']} "
         f"(matches frozen: {out['evaluator']['matches_frozen']}). Dense identical to the V0 baseline on "
         f"{sum(out['dense_identical_to_v0_baseline'].values())}/{len(out['items'])} items. Cost ${out['cost_usd']['total']:.4f}.", "",
         "| Mode | Recall@5 | Hit@1 | Ctx precision | Ctx recall | Ctx relevancy | Latency median / P95 (ms, incl. embedding) | Local search median (ms) |",
         "|---|---|---|---|---|---|---|---|"]
    for m in MODES:
        x = s[m]
        L.append(f"| {m} | {x['recall_at_5']:.2f} | {x['hit_at_1']}/{len(out['items'])} | {f(x['contextual_precision'])} | "
                 f"{f(x['contextual_recall'])} | {f(x['contextual_relevancy'])} | {x['latency_ms']['total_ms']['median']:.0f} / "
                 f"{x['latency_ms']['total_ms']['p95']:.0f} | {x['latency_ms']['local_ms']['median']:.2f} |")
    L += ["", "## Per question", "", "| Item | Mode | Hit rank | Recall@5 | P / R / Rel | Ranked chunk ids (dense rank, BM25 rank) |", "|---|---|---|---|---|---|"]
    for r in out["rows"]:
        sc = r.get("scores") or {}
        prr = " / ".join(f(sc.get(k, {}).get("score")) for k in METRICS) if sc else "n/a"
        ranked = ", ".join(f"{x['chunk_id'].split('-', 1)[1]}({x['dense_rank'] or '-'},{x['bm25_rank'] or '-'})" for x in r["retrieved"])
        L.append(f"| {r['id']} | {r['mode']} | {r['hit_rank'] or '—'} | {r['recall_at_5']:.2f} | {prr} | {ranked} |")
    path.write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
