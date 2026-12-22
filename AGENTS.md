# AGENTS.md: working on FundLens AI

Guidance for coding agents (and humans) changing this repository. Read this before editing.

## What this is

FundLens AI is an agentic RAG assistant that explains one user's (fictional) index-fund portfolio: totals, look-through company exposure, overlap, costs and what-if scenarios. It never gives buy/sell advice or predicts returns. Specification and design: `README.md` Tasks 1–3. Data reference: `data/DATA_DICTIONARY.md`.

## Architecture (V4, final: Task 7 guardrails on the Task 6 V2 harness, with V3.1 deadlines and the `rank_bm25` scorer)

```
app/static/ (HTML/CSS/JS) ──► app/main.py (FastAPI: /api/chat, /api/health, /api/threads, /api/preferences)
                                   │
                                   ▼
                     app/agent.py (LangGraph StateGraph; run_turn never raises: timeouts, step limits, errors → safe answer)
   start ─► deterministic | agent ⇄ tools ─► validate ─► remember ─► END
                                   validate = app/guardrails.py: figures grounded in tool evidence (this turn + 2 previous),
                                   negation-aware safety rules; fails → one revision; fails again → fixed safe answer (fail closed)
                                   │      (model sees the whole current turn + whole earlier turns: trimmed_history)
            app/tools.py: get_portfolio, analyze_portfolio, simulate_investment   ──► app/analytics.py (pure Python math)
                          calculate (difference / bp, percent change, ratio, sum) ──► app/analytics.derive
                          search_fund_documents                                     ──► app/rag/ (hybrid: Qdrant dense + BM25, RRF)
                          search_live_fund_data                                     ──► Tavily (external)
                                   │
            app/data.py: CSVs in data/ ──► ref_* tables (SQLite / Neon Postgres) ──► in-memory ReferenceData
            app/memory.py: LangGraph checkpointer (threads) + store (user preferences), SQLite or Postgres
```

- **Numbers come from tools, never from the model's own arithmetic.** Portfolio figures and what-ifs come from `app/analytics.py`; dated fund figures may be quoted from retrieved documents with their date; any derived number (difference, basis points, percent change, ratio, sum) comes from `calculate` (`analytics.derive`). `calculate` records the inputs' provenance but cannot verify they were read correctly. Keep analytics deterministic and side-effect free.
- **Deadline (V3.1):** `run_turn` passes a `TurnBudget` into the graph; every model call goes through `call_model` (timeout = time left, one bounded retry on transient errors, none started with < 2 s left; client retries off). Don't call `model.invoke` directly in a node. Tests: `tests/test_deadline.py`.
- **Guardrails (`app/guardrails.py`, Task 7):** every figure in an answer must match a tool result from the current turn or the previous two (rounding to the displayed precision, %/bp conversion, units from JSON keys). The user's own figures count only as user input. `calculate` results count only if their inputs are grounded elsewhere. Earlier answers and validator notes are never evidence. Safety rules are clause-level regexes with negation handling; they are not comprehensive. A fail-closed turn keeps its rejected drafts in the checkpoint (renamed `rejected_draft`/`validator_rejected`) for audit and cost, but they are never shown or sent to the model again. Any new rule needs valid and invalid tests in `tests/test_guardrails.py` and a replay (`eval/replay_guardrails.py`).
- **Retrieval:** `RAG_RETRIEVAL_MODE` = `hybrid` (default since Task 6 V1), `dense` (reproduces the Task 5 baseline) or `bm25`. `RAG_BM25_IMPL` = `rank_bm25` (BM25Okapi, default since V4) or `custom` (the V1–V3.2 scorer, kept for reproducibility). BM25 is built in memory from the chunks stored in Qdrant, so no rebuild is needed when switching.
- **Data pipeline** (offline, separate from the app): `scripts/reference_data.py` → `data/*.csv` and `data/knowledge/*.md`; `scripts/validate_data.py`; `scripts/test_ingestion.py`.
- **Persistence:** `DATABASE_URL` set (Postgres) → PostgresSaver/PostgresStore and Postgres reference tables. Otherwise SQLite in `data/runtime/`.
- **Vector index:** Qdrant embedded mode at `data/index/qdrant`, built by `scripts/build_index.py`. Embedded mode allows **one process**: stop the server before rebuilding, and run uvicorn with a single worker.

## Commands

```bash
uv venv --python 3.13 .venv && uv pip install --python .venv/bin/python -r requirements.txt   # or: python -m venv .venv && pip install -r requirements.txt
cp .env.example .env                      # add OPENAI_API_KEY (+ TAVILY_API_KEY, LANGSMITH_API_KEY)
.venv/bin/python scripts/build_index.py   # embeds data/knowledge (authorized corpus; provider PDFs only with RAG_INCLUDE_PROVIDER_DOCUMENTS=true)
.venv/bin/uvicorn app.main:app --reload   # http://127.0.0.1:8000
.venv/bin/python -m pytest                # offline tests, no API keys needed
python3 scripts/validate_data.py          # data validation (stdlib only)
```

Data rebuild (only if you have the provider files; see `data/manual_downloads/README.md`): `pip install -r requirements-data.txt && python scripts/reference_data.py build && python scripts/test_ingestion.py && python scripts/validate_data.py`.

## Conventions

- Python 3.13 (the tested version, also used on Render), type hints, `from __future__ import annotations`. Line length 140. Small modules, no framework magic.
- Tools: LangChain `@tool` with a Pydantic `args_schema`; return compact JSON via `dump()`; invalid input → `InputError` (returned to the model as data, never retried); transient failures → `with_retries` (3 attempts, exponential backoff).
- Percent units everywhere (`8.07` = 8.07%). Unknown = `None`, never 0. Always carry `as_of` / `effective_date` and `source_id` in tool outputs.
- Holdings dates differ by fund. Never present combined figures as a synchronized snapshot.
- Long-term memory stores only explicit preferences (`objective`, `detail_level`, `excluded_funds`). Never store portfolio values, prices, holdings, identifiers or credentials.
- Tests: `tests/` uses a scripted fake chat model (`tests/test_agent.py`), so no network. New analytics must have a test against known values in `data/validation_report.md`.

## Do not

- Commit secrets (`.env`), provider PDFs, raw or manual downloads, `data/local/` (licensed identifiers), `data/runtime/` or `data/index/`. Check `git status` before committing.
- Edit `data/*.csv` by hand: regenerate them with the scripts.
- Change Task 1 seed questions, the portfolio or the success criteria without the project owner's approval.
- Add trade execution, account changes or individual-stock recommendations.
- Disable TLS verification, or send personal data or the owner's email address to external services.
