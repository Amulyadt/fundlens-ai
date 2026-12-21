"""FastAPI app: JSON API for the agent plus the static HTML/CSS/JS frontend.

    uvicorn app.main:app --reload
"""

from __future__ import annotations

import re
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from langchain_core.messages import AIMessage, HumanMessage
from pydantic import BaseModel, Field

from app.config import ROOT, get_settings
from app.data import get_reference_data

STATIC = ROOT / "app/static"
ID = re.compile(r"^[A-Za-z0-9_-]{6,64}$")
state: dict = {}


@asynccontextmanager
async def lifespan(_app: FastAPI):
    from app.agent import build_graph
    from app.memory import MemoryBackends
    get_reference_data()  # loads CSVs into the database (idempotent) and warms the cache
    state["memory"] = MemoryBackends()
    # Without an OpenAI key the server still starts (health, page, history); /api/chat returns 503.
    state["graph"] = build_graph(state["memory"].checkpointer, state["memory"].store) if get_settings().openai_api_key else None
    yield
    state["memory"].close()
    from app.rag.index import _cached_client
    if _cached_client.cache_info().currsize:
        _cached_client().close()


app = FastAPI(title="FundLens AI", version="0.1.0", lifespan=lifespan)


class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    thread_id: str | None = None
    user_id: str | None = None


def ids(thread_id, user_id):
    t = thread_id or uuid.uuid4().hex
    u = user_id or "anonymous"
    if not ID.match(t) or not (ID.match(u) or u == "anonymous"):
        raise HTTPException(400, "thread_id and user_id must be 6-64 characters of letters, digits, '-' or '_'.")
    return t, u


@app.post("/api/chat")
async def chat(body: ChatIn):
    from app.agent import run_turn
    s = get_settings()
    if not s.openai_api_key or state.get("graph") is None:
        raise HTTPException(503, "OPENAI_API_KEY is not configured on the server.")
    thread_id, user_id = ids(body.thread_id, body.user_id)
    out = await run_in_threadpool(run_turn, state["graph"], body.message.strip(), thread_id, user_id)
    return {"thread_id": thread_id, **out}


@app.get("/api/threads/{thread_id}")
async def history(thread_id: str):
    from app.agent import text_of
    ids(thread_id, None)
    if state.get("graph") is None:
        return {"thread_id": thread_id, "messages": []}
    snap = state["graph"].get_state({"configurable": {"thread_id": thread_id}})
    msgs = (snap.values or {}).get("messages", []) if snap else []
    out = []
    for m in msgs:
        if isinstance(m, HumanMessage) and m.name not in ("validator", "validator_rejected"):
            out.append({"role": "user", "content": text_of(m)})
        elif isinstance(m, AIMessage) and not m.tool_calls and m.name != "rejected_draft" and text_of(m):
            out.append({"role": "assistant", "content": text_of(m)})
    return {"thread_id": thread_id, "messages": out}


@app.get("/api/preferences/{user_id}")
async def get_prefs(user_id: str):
    from app.memory import read_preferences
    ids(None, user_id)
    return {"user_id": user_id, "preferences": read_preferences(state["memory"].store, user_id)}


@app.delete("/api/preferences/{user_id}")
async def delete_prefs(user_id: str):
    from app.memory import clear_preferences
    ids(None, user_id)
    clear_preferences(state["memory"].store, user_id)
    return {"user_id": user_id, "preferences": {}}


@app.get("/api/health")
async def health():
    from app.rag.index import index_ready
    s = get_settings()
    ref = get_reference_data()
    return {"status": "ok", "model": s.openai_chat_model, "embedding_model": s.openai_embedding_model,
            "openai_configured": bool(s.openai_api_key), "live_search_configured": bool(s.tavily_api_key),
            "memory_backend": state["memory"].backend if "memory" in state else None,
            "document_index_ready": index_ready(), "holdings_rows": len(ref.holdings),
            "holdings_dates": {t: m.get("holdings_as_of") for t, m in ref.meta.items()}}


app.mount("/static", StaticFiles(directory=STATIC), name="static")


@app.get("/")
async def index():
    return FileResponse(STATIC / "index.html")
