"""Runtime settings, read from environment variables (and a local .env file, never committed)."""

from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[1]
# Export .env into the process environment too, so LangSmith (LANGSMITH_*) and OpenAI clients see it.
# Real environment variables (e.g. on Render) take precedence.
load_dotenv(ROOT / ".env", override=False)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / ".env", env_file_encoding="utf-8", extra="ignore")

    # Models (OpenAI). Chat model is configurable; see README Task 4 for the choice and rationale.
    openai_api_key: str = ""
    openai_chat_model: str = "gpt-6.1-terra"
    openai_embedding_model: str = "text-embedding-3-small"
    llm_temperature: float | None = None  # sent only when set; some newer models accept only the default

    # External tool
    tavily_api_key: str = ""

    # Persistence: SQLite locally; set DATABASE_URL (Neon Postgres) when deployed.
    database_url: str = ""
    sqlite_path: Path = ROOT / "data/runtime/fundlens.sqlite"

    # Data and index locations
    data_dir: Path = ROOT / "data"
    qdrant_path: Path = ROOT / "data/index/qdrant"
    qdrant_collection: str = "fund_documents"

    # Retrieval and control-flow limits (Task 2 / Task 3 design)
    # Corpus: the authorized, distributable profile cards (data/knowledge) are the default for local, deployed and
    # evaluation runs alike. Provider PDFs are added only for local development experiments, never in deployment or evals.
    rag_include_provider_documents: bool = False
    rag_top_k: int = 5
    # Task 6 V1 (approved): "hybrid" = dense + BM25 with reciprocal rank fusion. "dense" reproduces the V0 baseline; "bm25" is
    # keyword only (comparison). README Task 6.1.
    # The corpus, chunks and ticker filters are the same in every mode.
    rag_retrieval_mode: str = "hybrid"
    rag_candidate_k: int = 20  # hybrid: candidates taken from each retriever before fusion
    rag_rrf_k: int = 60  # reciprocal rank fusion constant (Cormack et al., 2009)
    # Keyword scorer: "rank_bm25" (rank_bm25.BM25Okapi, course Week 4; candidate final default since V4) or "custom"
    # (app.rag.index.BM25, used by V1-V3.2; kept to reproduce those runs: RAG_BM25_IMPL=custom)
    rag_bm25_impl: str = "rank_bm25"
    chunk_tokens: int = 500
    chunk_overlap_tokens: int = 75
    max_steps: int = 15
    request_timeout_s: float = 30.0
    # V3.1 (fix A): every model call gets a timeout from the turn's remaining budget, so a stalled call can be retried in time
    # and nothing runs past the deadline. Retries are done by the agent, not hidden inside the client.
    model_call_retries: int = 1  # extra attempts after a transient failure (timeout, connection, 429, 5xx)
    model_call_min_s: float = 2.0  # don't start a model call with less time than this left
    model_call_cap_s: float = 25.0  # no single model call waits longer than this
    deadline_reserve_s: float = 1.0  # kept back for validation and returning the answer
    tool_attempts: int = 3
    history_messages: int = 12

    @property
    def use_postgres(self) -> bool:
        return self.database_url.startswith(("postgres://", "postgresql://"))


@lru_cache
def get_settings() -> Settings:
    return Settings()
