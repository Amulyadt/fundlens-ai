"""Build and query the Qdrant (embedded local mode) index of fund documents.

Corpus (the same everywhere by default, so local runs, the deployment and evaluations agree):
- data/knowledge/<TICKER>.md: the authorized, distributable fund profile cards (committed).
- Only if RAG_INCLUDE_PROVIDER_DOCUMENTS=true (local development experiments only): provider PDFs listed in
  data/documents/manifest.csv with rag_status=include, when present locally (git-ignored).
The index is derived data under data/index/ (git-ignored) and is rebuilt with `python scripts/build_index.py`.
"""

from __future__ import annotations

import csv
import logging
import math
import re
import threading
import uuid
from collections import Counter
from functools import lru_cache

from langchain_openai import OpenAIEmbeddings
from qdrant_client import QdrantClient, models

from app.config import ROOT, get_settings
from app.rag.chunking import Chunk, chunk_document

logging.getLogger("pypdf").setLevel(logging.ERROR)  # font-encoding notices are noise
NAMESPACE = uuid.UUID("6f1c0d2e-58a1-4e57-9c39-7d6c1f0b9a11")


def embeddings() -> OpenAIEmbeddings:
    s = get_settings()
    return OpenAIEmbeddings(model=s.openai_embedding_model, api_key=s.openai_api_key or None)


def load_corpus() -> list[dict]:
    s = get_settings()
    docs = []
    for p in sorted((s.data_dir / "knowledge").glob("*.md")):
        text = p.read_text(encoding="utf-8")
        meta = dict(line.split(": ", 1) for line in text.split("---")[1].strip().splitlines() if ": " in line)
        docs.append({"doc_id": f"CARD-{p.stem}", "ticker": p.stem, "provider": meta.get("provider", ""),
                     "doc_type": "fund_profile_card", "effective_date": meta.get("effective_date", ""),
                     "source_url": f"data/knowledge/{p.name}", "title": f"FundLens profile card: {p.stem}", "text": text})
    if not s.rag_include_provider_documents:
        return docs
    providers = {r["fund_ticker"]: r["provider"] for r in csv.DictReader((s.data_dir / "fund_metadata.csv").read_text(encoding="utf-8").splitlines())}
    manifest = s.data_dir / "documents/manifest.csv"
    for r in csv.DictReader(manifest.read_text(encoding="utf-8").splitlines()):
        path = ROOT / r["local_path"] if r.get("local_path") else None
        if r.get("rag_status") != "include" or not path or not path.exists() or path.suffix.lower() != ".pdf":
            continue
        import pypdf
        pages = [(pg.extract_text() or "") for pg in pypdf.PdfReader(str(path)).pages]
        docs.append({"doc_id": r["doc_id"], "ticker": r["fund_ticker"], "provider": providers.get(r["fund_ticker"], ""), "doc_type": r["doc_type"],
                     "effective_date": r["data_effective_date"] or r["publication_date"], "source_url": r["url"],
                     "title": r["title"], "pages": pages})
    return docs


def client() -> QdrantClient:
    s = get_settings()
    s.qdrant_path.mkdir(parents=True, exist_ok=True)
    return QdrantClient(path=str(s.qdrant_path))


def build_index() -> dict:
    s = get_settings()
    docs = load_corpus()
    chunks: list[Chunk] = []
    for d in docs:
        chunks.extend(chunk_document(d, s.chunk_tokens, s.chunk_overlap_tokens))
    vectors = embeddings().embed_documents([c.text for c in chunks])
    qc = client()
    if qc.collection_exists(s.qdrant_collection):
        qc.delete_collection(s.qdrant_collection)
    qc.create_collection(s.qdrant_collection, vectors_config=models.VectorParams(size=len(vectors[0]), distance=models.Distance.COSINE))
    qc.upsert(s.qdrant_collection, points=[
        models.PointStruct(id=str(uuid.uuid5(NAMESPACE, c.metadata["chunk_id"])), vector=v, payload={**c.metadata, "text": c.text})
        for c, v in zip(chunks, vectors)])
    qc.close()
    by_type = {}
    for d in docs:
        by_type[d["doc_type"]] = by_type.get(d["doc_type"], 0) + 1
    return {"documents": len(docs), "documents_by_type": by_type, "chunks": len(chunks)}


_LOCK = threading.Lock()


@lru_cache
def _cached_client() -> QdrantClient:
    return client()


def _search_client() -> QdrantClient:
    """One embedded-Qdrant client per process (the local mode allows a single client); creation is locked."""
    with _LOCK:
        return _cached_client()


def index_ready() -> bool:
    s = get_settings()
    try:
        return _search_client().collection_exists(s.qdrant_collection)
    except Exception:  # noqa: BLE001 (locked or missing index -> not ready)
        return False


MODES = ("dense", "bm25", "hybrid")
FIELDS = ("chunk_id", "ticker", "doc_type", "title", "section", "page", "effective_date", "source_url", "text")
TOKEN_RE = re.compile(r"[a-z0-9]+(?:[.-][a-z0-9]+)*")  # keeps 8.15, 2026-09-30 and ticker symbols whole


def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


class BM25:
    """Okapi BM25 (k1=1.5, b=0.75) over the indexed chunks. Small enough to keep in memory and rebuild per process."""

    def __init__(self, docs: list[list[str]], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b, self.docs = k1, b, [Counter(d) for d in docs]
        self.lens = [len(d) for d in docs]
        self.avg = sum(self.lens) / max(len(docs), 1)
        df = Counter(t for d in self.docs for t in d)
        n = len(docs)
        self.idf = {t: math.log((n - f + 0.5) / (f + 0.5) + 1) for t, f in df.items()}

    def scores(self, query: list[str]) -> list[float]:
        out = []
        for tf, ln in zip(self.docs, self.lens):
            norm = self.k1 * (1 - self.b + self.b * ln / self.avg)
            out.append(sum(self.idf[t] * tf[t] * (self.k1 + 1) / (tf[t] + norm) for t in query if t in tf))
        return out


class LibraryBM25:
    """V4 experiment: rank_bm25.BM25Okapi (k1=1.5, b=0.75, epsilon=0.25) behind the same .scores() interface.
    Differences from BM25 above: idf = log((N - n + 0.5) / (n + 0.5)) without the +1, so a term in more than half of the
    chunks has a negative idf, which the library replaces by epsilon x the average idf; a term in exactly half scores 0.
    Scores can therefore be 0 for a chunk that matches only such terms; _bm25 keeps only scores > 0 for both classes."""

    def __init__(self, docs: list[list[str]], k1: float = 1.5, b: float = 0.75):
        from rank_bm25 import BM25Okapi

        self.bm = BM25Okapi(docs, k1=k1, b=b, epsilon=0.25)

    def scores(self, query: list[str]) -> list[float]:
        return [float(x) for x in self.bm.get_scores(query)]


BM25_IMPLS = {"custom": BM25, "rank_bm25": LibraryBM25}


def rrf(rankings: list[list[str]], k: int = 60) -> list[tuple[str, float]]:
    """Reciprocal rank fusion: score(d) = sum over rankings of 1 / (k + rank). Ties keep the first ranking's order."""
    fused: dict[str, float] = {}
    for ranking in rankings:
        for rank, cid in enumerate(ranking, 1):
            fused[cid] = fused.get(cid, 0.0) + 1.0 / (k + rank)
    order: dict[str, int] = {}
    for cid in (c for r in rankings for c in r):
        order.setdefault(cid, len(order))  # first appearance, dense ranking first
    return sorted(fused.items(), key=lambda kv: (-kv[1], order[kv[0]]))


@lru_cache
def _keyword_index(impl: str | None = None) -> tuple[list[dict], BM25 | LibraryBM25]:
    """BM25 over exactly the chunks stored in Qdrant (same corpus and boundaries as dense search). impl: RAG_BM25_IMPL."""
    impl = impl or get_settings().rag_bm25_impl
    if impl not in BM25_IMPLS:
        raise ValueError(f"unknown BM25 implementation {impl!r}; expected one of {tuple(BM25_IMPLS)}")
    qc, payloads, offset = _search_client(), [], None
    while True:
        pts, offset = qc.scroll(get_settings().qdrant_collection, limit=256, offset=offset, with_payload=True)
        payloads += [p.payload for p in pts]
        if offset is None:
            break
    payloads.sort(key=lambda p: p["chunk_id"])
    return payloads, BM25_IMPLS[impl]([tokenize(p["text"]) for p in payloads])


def _dense(vec: list[float], ticker: str | None, limit: int) -> list[tuple[dict, float]]:
    s = get_settings()
    flt = models.Filter(must=[models.FieldCondition(key="ticker", match=models.MatchValue(value=ticker))]) if ticker else None
    res = _search_client().query_points(s.qdrant_collection, query=vec, query_filter=flt, limit=limit, with_payload=True)
    return [(p.payload, p.score) for p in res.points]


def _bm25(query: str, ticker: str | None, limit: int) -> list[tuple[dict, float]]:
    payloads, bm = _keyword_index(get_settings().rag_bm25_impl)
    hits = [(p, sc) for p, sc in zip(payloads, bm.scores(tokenize(query))) if sc > 0 and (not ticker or p["ticker"] == ticker)]
    return sorted(hits, key=lambda h: -h[1])[:limit]


def rank(query: str, ticker: str | None, k: int, mode: str, vec: list[float] | None = None) -> list[dict]:
    """Top-k chunks for one fund filter (or none) in the given mode, with each retriever's rank (for evaluation)."""
    s = get_settings()
    if mode not in MODES:
        raise ValueError(f"unknown retrieval mode {mode!r}; expected one of {MODES}")
    if mode == "dense":
        return [{"payload": p, "score": sc, "dense_rank": i} for i, (p, sc) in enumerate(_dense(vec, ticker, k), 1)]
    if mode == "bm25":
        return [{"payload": p, "score": sc, "bm25_rank": i} for i, (p, sc) in enumerate(_bm25(query, ticker, k), 1)]
    dense, kw = _dense(vec, ticker, s.rag_candidate_k), _bm25(query, ticker, s.rag_candidate_k)
    by_id = {p["chunk_id"]: p for p, _ in dense + kw}
    d_rank = {p["chunk_id"]: i for i, (p, _) in enumerate(dense, 1)}
    b_rank = {p["chunk_id"]: i for i, (p, _) in enumerate(kw, 1)}
    fused = rrf([[p["chunk_id"] for p, _ in dense], [p["chunk_id"] for p, _ in kw]], s.rag_rrf_k)[:k]
    return [{"payload": by_id[c], "score": sc, "dense_rank": d_rank.get(c), "bm25_rank": b_rank.get(c)} for c, sc in fused]


def search(query: str, tickers: list[str] | None, top_k: int | None = None, mode: str | None = None) -> list[dict]:
    """Retrieval in RAG_RETRIEVAL_MODE (hybrid by default since Task 6 V1; dense reproduces V0). With tickers: a separate
    top-k search per fund (ticker payload filter), then merged. Same output shape in every mode; `score` is cosine, BM25 or RRF."""
    s = get_settings()
    k, mode = top_k or s.rag_top_k, mode or s.rag_retrieval_mode
    vec = embeddings().embed_query(query) if mode != "bm25" else None
    results = []
    for t in (tickers or [None]):
        for h in rank(query, t, k, mode, vec):
            results.append({"score": round(h["score"], 4), **{key: h["payload"].get(key) for key in FIELDS}})
    return results
