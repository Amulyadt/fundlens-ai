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
import threading
import uuid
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


def search(query: str, tickers: list[str] | None, top_k: int | None = None) -> list[dict]:
    """Dense retrieval. With tickers: a separate top-k search per fund (ticker payload filter), then merged."""
    s = get_settings()
    k = top_k or s.rag_top_k
    vec = embeddings().embed_query(query)
    qc = _search_client()
    results = []
    for t in (tickers or [None]):
        flt = models.Filter(must=[models.FieldCondition(key="ticker", match=models.MatchValue(value=t))]) if t else None
        res = qc.query_points(s.qdrant_collection, query=vec, query_filter=flt, limit=k, with_payload=True)
        for p in res.points:
            results.append({"score": round(p.score, 4), **{key: p.payload.get(key) for key in
                            ("chunk_id", "ticker", "doc_type", "title", "section", "page", "effective_date", "source_url", "text")}})
    return results
