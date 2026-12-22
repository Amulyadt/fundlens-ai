"""Postgres memory uses a checked connection pool, not one long-lived connection (offline: no database needed).

Regression for the deployed error "psycopg.OperationalError: the connection is closed": Neon closes idle
connections, and a single from_conn_string connection then failed every later chat turn.
"""

from __future__ import annotations

import psycopg_pool
from langgraph.checkpoint import postgres as cp
from langgraph.store import postgres as sp

import app.memory as memory
from app.config import get_settings


class FakePool:
    instances: list[FakePool] = []

    def __init__(self, conninfo, **kw):
        self.conninfo, self.kw, self.closed = conninfo, kw, False
        FakePool.instances.append(self)

    check_connection = psycopg_pool.ConnectionPool.check_connection

    def close(self):
        self.closed = True


class FakeBackend:
    def __init__(self, conn):
        self.conn, self.set_up = conn, False

    def setup(self):
        self.set_up = True


def test_pool_settings(monkeypatch):
    monkeypatch.setattr(psycopg_pool, "ConnectionPool", FakePool)
    pool = memory.open_postgres_pool("postgresql://u@h/db")
    assert pool.conninfo == "postgresql://u@h/db"
    assert pool.kw["check"] is psycopg_pool.ConnectionPool.check_connection  # dead connections replaced on checkout
    assert pool.kw["kwargs"]["autocommit"] is True and pool.kw["kwargs"]["prepare_threshold"] == 0
    assert pool.kw["max_size"] >= 1 and pool.kw["max_idle"] < 300


def test_backends_share_one_pool_and_close_it(monkeypatch):
    FakePool.instances.clear()
    monkeypatch.setattr(psycopg_pool, "ConnectionPool", FakePool)
    monkeypatch.setattr(cp, "PostgresSaver", FakeBackend)
    monkeypatch.setattr(sp, "PostgresStore", FakeBackend)
    monkeypatch.setattr(get_settings(), "database_url", "postgres://u@h/db")
    b = memory.MemoryBackends()
    (pool,) = FakePool.instances
    assert pool.conninfo == "postgresql://u@h/db"  # postgres:// normalized
    assert b.backend == "postgres" and b.checkpointer.conn is pool and b.store.conn is pool
    assert b.checkpointer.set_up and b.store.set_up
    b.close()
    assert pool.closed
