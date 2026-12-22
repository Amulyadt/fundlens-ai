"""Short-term (checkpointer) and long-term (store) memory backends, plus explicit-preference extraction.

- Short-term: LangGraph checkpointer, one thread per conversation (SqliteSaver locally, PostgresSaver with DATABASE_URL).
- Long-term: LangGraph store, namespace ("users", <user_id>, "preferences"). Only preferences the user states
  explicitly are written, and only these keys. Portfolio values, prices, holdings and identifiers are never stored.
"""

from __future__ import annotations

import re
import sqlite3
from contextlib import ExitStack

from app.config import get_settings

PREF_KEYS = ("objective", "detail_level", "excluded_funds")
OBJECTIVES = {"diversification": "diversification", "diversify": "diversification", "growth": "growth", "income": "income",
              "dividend": "income", "lower cost": "lower cost", "low cost": "lower cost", "cheaper": "lower cost"}
EXPLICIT = re.compile(r"\b(remember|from now on|going forward|my (?:main |primary )?(?:objective|goal|priority) is|i prefer|"
                      r"always|please exclude|don'?t (?:include|consider|suggest))\b", re.I)


def extract_preferences(text: str, supported: list[str]) -> dict:
    """Deterministic extraction of explicitly stated preferences from one user message ({} if none)."""
    if not EXPLICIT.search(text):
        return {}
    t = text.lower()
    out = {}
    m = re.search(r"(?:objective|goal|priority|focus)\s+(?:is|=|:)?\s*(?:on\s+)?([a-z ]{3,30})", t)
    if m:
        for k, v in OBJECTIVES.items():
            if k in m.group(1):
                out["objective"] = v
                break
    if re.search(r"\b(brief|short|concise)\b.*\b(answers?|responses?|explanations?)\b|\bkeep it (?:brief|short)\b", t):
        out["detail_level"] = "brief"
    elif re.search(r"\b(detailed|in-depth|more detail)\b", t):
        out["detail_level"] = "detailed"
    m = re.search(r"(?:exclude|don'?t (?:include|consider|suggest))\s+([A-Za-z ,and]+)", text, re.I)
    if m:
        funds = [w.upper() for w in re.findall(r"[A-Za-z]{3,5}", m.group(1)) if w.upper() in supported]
        if funds:
            out["excluded_funds"] = sorted(set(funds))
    return out


POOL_MAX_SIZE = 8      # matches the agent's ThreadPoolExecutor(max_workers=8)
POOL_MAX_IDLE_S = 240  # drop idle connections before Neon's ~5-minute suspend closes them


def open_postgres_pool(url: str):
    """Connection pool for the checkpointer and store, with the connection settings LangGraph's from_conn_string uses."""
    from psycopg.rows import dict_row
    from psycopg_pool import ConnectionPool
    return ConnectionPool(url, min_size=1, max_size=POOL_MAX_SIZE, max_idle=POOL_MAX_IDLE_S, open=True,
                          check=ConnectionPool.check_connection,
                          kwargs={"autocommit": True, "prepare_threshold": 0, "row_factory": dict_row})


class MemoryBackends:
    """Opens the checkpointer and store for the configured backend. Call close() on shutdown."""

    def __init__(self):
        s = get_settings()
        self._stack = ExitStack()
        if s.use_postgres:
            from langgraph.checkpoint.postgres import PostgresSaver
            from langgraph.store.postgres import PostgresStore
            url = s.database_url.replace("postgres://", "postgresql://", 1)
            # A pool, not one long-lived connection: Neon closes idle connections (compute suspend), and a single
            # connection then fails every later turn with "the connection is closed". check_connection tests each
            # connection on checkout and replaces a dead one.
            pool = open_postgres_pool(url)
            self._stack.callback(pool.close)
            self.checkpointer = PostgresSaver(pool)
            self.store = PostgresStore(pool)
            self.backend = "postgres"
        else:
            from langgraph.checkpoint.sqlite import SqliteSaver
            from langgraph.store.sqlite import SqliteStore
            s.sqlite_path.parent.mkdir(parents=True, exist_ok=True)
            path = str(s.sqlite_path.with_name("memory.sqlite"))
            self.checkpointer = SqliteSaver(sqlite3.connect(path, check_same_thread=False))
            self.store = SqliteStore(sqlite3.connect(path, check_same_thread=False, isolation_level=None))
            self.backend = "sqlite"
        self.checkpointer.setup()
        self.store.setup()

    def close(self):
        self._stack.close()


def namespace(user_id: str) -> tuple:
    return ("users", user_id, "preferences")


def read_preferences(store, user_id: str) -> dict:
    return {item.key: item.value.get("value") for item in store.search(namespace(user_id))}


def write_preferences(store, user_id: str, prefs: dict) -> None:
    for k, v in prefs.items():
        if k in PREF_KEYS:
            store.put(namespace(user_id), k, {"value": v})


def clear_preferences(store, user_id: str) -> None:
    for k in PREF_KEYS:
        store.delete(namespace(user_id), k)
