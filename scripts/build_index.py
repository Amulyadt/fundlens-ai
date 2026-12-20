"""Build the Qdrant vector index for fund documents (needs OPENAI_API_KEY).

    python scripts/build_index.py

Indexes data/knowledge/*.md (always) plus any provider PDFs present locally (see app/rag/index.py).
Output: data/index/qdrant (git-ignored). Safe to rerun: the collection is recreated each time.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.rag.index import build_index  # noqa: E402

if __name__ == "__main__":
    print(build_index())
