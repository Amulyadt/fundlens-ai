"""Test setup: isolated SQLite files, dummy keys (no network calls are made in tests)."""

import os
import tempfile
from pathlib import Path

_tmp = Path(tempfile.mkdtemp(prefix="fundlens-test-"))
os.environ.setdefault("OPENAI_API_KEY", "test-key-not-used")
os.environ["SQLITE_PATH"] = str(_tmp / "fundlens.sqlite")
os.environ["DATABASE_URL"] = ""
os.environ["TAVILY_API_KEY"] = ""
os.environ["QDRANT_PATH"] = str(_tmp / "qdrant")
os.environ["LANGSMITH_TRACING"] = "false"
