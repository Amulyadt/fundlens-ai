"""Reference data access.

The versioned CSVs in data/ (built by scripts/reference_data.py, validated by scripts/validate_data.py) are
loaded into the application database (SQLite locally, Neon Postgres when DATABASE_URL is set) by
`load_reference_tables`, which is idempotent: a table is reloaded only when its CSV checksum changes.
The analytics read the tables back into memory once per process (about 14k holdings rows).
"""

from __future__ import annotations

import csv
import hashlib
import threading
from dataclasses import dataclass, field
from functools import lru_cache

from sqlalchemy import Column, MetaData, String, Table, Text, create_engine, insert, select, text
from sqlalchemy.engine import Engine

from app.config import get_settings

TABLES = {
    "portfolio": "portfolio.csv",
    "portfolio_stocks": "portfolio_stocks.csv",
    "fund_metadata": "fund_metadata.csv",
    "fund_holdings": "fund_holdings.csv",
    "fund_sectors": "fund_sectors.csv",
    "fund_geography": "fund_geography.csv",
    "sources": "sources.csv",
}
SUPPORTED_TICKERS = ["FXAIX", "VOO", "VTI", "QQQ", "VXUS", "VGT", "SCHD", "BND"]


def engine_url() -> str:
    s = get_settings()
    if s.use_postgres:
        return s.database_url.replace("postgres://", "postgresql+psycopg://", 1).replace("postgresql://", "postgresql+psycopg://", 1)
    s.sqlite_path.parent.mkdir(parents=True, exist_ok=True)
    return f"sqlite:///{s.sqlite_path}"


@lru_cache
def get_engine() -> Engine:
    return create_engine(engine_url(), pool_pre_ping=True)


def _read_csv(name: str) -> tuple[list[str], list[dict], str]:
    path = get_settings().data_dir / name
    raw = path.read_bytes()
    rows = list(csv.DictReader(raw.decode("utf-8").splitlines()))
    fields = list(rows[0].keys()) if rows else []
    return fields, rows, hashlib.sha256(raw).hexdigest()


def load_reference_tables(engine: Engine | None = None) -> dict[str, str]:
    """Load each reference CSV into a `ref_<name>` table unless the stored checksum matches. Returns actions."""
    engine = engine or get_engine()
    md = MetaData()
    loads = Table("ref_loads", md, Column("table_name", String(64), primary_key=True), Column("sha256", String(64)))
    md.create_all(engine, tables=[loads])
    actions = {}
    for name, fname in TABLES.items():
        fields, rows, digest = _read_csv(fname)
        with engine.begin() as conn:
            current = conn.execute(select(loads.c.sha256).where(loads.c.table_name == name)).scalar()
            if current == digest:
                actions[name] = "unchanged"
                continue
            tmd = MetaData()
            t = Table(f"ref_{name}", tmd, Column("row_id", String(16), primary_key=True), *[Column(f, Text) for f in fields])
            t.drop(conn, checkfirst=True)
            t.create(conn)
            batch = [{"row_id": f"{i:08d}", **r} for i, r in enumerate(rows)]
            for i in range(0, len(batch), 2000):
                conn.execute(insert(t), batch[i:i + 2000])
            conn.execute(loads.delete().where(loads.c.table_name == name))
            conn.execute(insert(loads), [{"table_name": name, "sha256": digest}])
            actions[name] = f"loaded {len(rows)} rows"
    return actions


def _num(v):
    return None if v in ("", None) else float(v)


@dataclass
class ReferenceData:
    portfolio: list[dict]
    stocks: list[dict]
    meta: dict[str, dict]
    holdings: list[dict]
    sectors: list[dict]
    geography: list[dict]
    sources: dict[str, dict]
    holdings_by_fund: dict[str, list[dict]] = field(default_factory=dict)

    def __post_init__(self):
        for r in self.holdings:
            for k in ("weight_pct", "mv_share_of_listed_pct", "market_value_usd"):
                r[k] = _num(r.get(k))
            self.holdings_by_fund.setdefault(r["fund_ticker"], []).append(r)
        for r in self.sectors + self.geography:
            r["weight_pct"] = _num(r.get("weight_pct"))
        for r in self.portfolio + self.stocks:
            r["invested_capital_usd"] = _num(r["invested_capital_usd"])
            r["current_market_value_usd"] = _num(r["current_market_value_usd"])

    def source_ref(self, source_id: str) -> dict:
        s = self.sources.get(source_id, {})
        return {"source_id": source_id, "title": s.get("title", ""), "url": s.get("url", ""),
                "date": s.get("data_effective_date") or s.get("document_date") or ""}


def _rows(conn, name: str) -> list[dict]:
    res = conn.execute(text(f"SELECT * FROM ref_{name} ORDER BY row_id"))  # noqa: S608 (fixed table names)
    return [{k: v for k, v in r._mapping.items() if k != "row_id"} for r in res]


_LOCK = threading.Lock()
_CACHE: dict[str, ReferenceData] = {}


def get_reference_data() -> ReferenceData:
    """Load once per process. Thread-safe: parallel tool calls may ask for it at the same time."""
    if "ref" not in _CACHE:
        with _LOCK:
            if "ref" not in _CACHE:
                _CACHE["ref"] = _load_reference_data()
    return _CACHE["ref"]


def _load_reference_data() -> ReferenceData:
    engine = get_engine()
    load_reference_tables(engine)
    with engine.connect() as conn:
        t = {name: _rows(conn, name) for name in TABLES}
    return ReferenceData(portfolio=t["portfolio"], stocks=t["portfolio_stocks"],
                         meta={r["fund_ticker"]: r for r in t["fund_metadata"]}, holdings=t["fund_holdings"],
                         sectors=t["fund_sectors"], geography=t["fund_geography"],
                         sources={r["source_id"]: r for r in t["sources"]})
