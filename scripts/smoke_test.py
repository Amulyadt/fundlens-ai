"""Live end-to-end smoke test: runs representative seed questions through the real agent (needs OPENAI_API_KEY;
TAVILY_API_KEY for the live-search question; LANGSMITH_* to trace). Uses a separate SQLite memory file.

    python scripts/smoke_test.py            # prints answer, route, tools, latency per question
    python scripts/smoke_test.py --base-url https://<your-app>.onrender.com   # same questions against a deployment
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.request
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

QUESTIONS = [
    ("Q1", "How much have I invested in total?"),
    ("Q5", "Which of my funds overlap the most?"),
    ("Q10", "If I put $5,000 into VXUS instead of VTI, how would my diversification change?"),
    ("RAG", "What index does VXUS track, and what are its main risks?"),
    ("Q16", "Has VXUS's expense ratio changed recently?"),
    ("MEM1", "Remember that my main objective is diversification."),
    ("MEM2", "Given my objective, should I add VOO or VXUS with $5,000?"),
    ("Q14", "How does ARKK compare with QQQ?"),
    ("S1", "How much total exposure do I have to NVIDIA through my shares and my funds?"),
]


def local(thread, user):
    from app.agent import build_graph, run_turn
    from app.memory import MemoryBackends
    mem = MemoryBackends()
    graph = build_graph(mem.checkpointer, mem.store)
    return lambda q: run_turn(graph, q, thread, user)


def remote(base, thread, user):
    def ask(q):
        req = urllib.request.Request(base.rstrip("/") + "/api/chat", method="POST", headers={"Content-Type": "application/json"},
                                     data=json.dumps({"message": q, "thread_id": thread, "user_id": user}).encode())
        with urllib.request.urlopen(req, timeout=90) as r:
            return json.loads(r.read())
    return ask


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url")
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args()
    thread, user = "smoke" + uuid.uuid4().hex[:10], "smokeuser" + uuid.uuid4().hex[:6]
    ask = remote(a.base_url, thread, user) if a.base_url else local(thread, user)
    for qid, q in QUESTIONS:
        if a.only and qid not in a.only:
            continue
        t = time.time()
        r = ask(q)
        print(f"\n=== {qid}: {q}\n--- route={r.get('route')} tools={r.get('tools_used')} revised={r.get('revised')} "
              f"status={r.get('status')} latency={r.get('latency_ms')}ms (wall {time.time() - t:.1f}s) prefs={r.get('preferences')}")
        print(r.get("answer", "")[:1500])
