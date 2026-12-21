"""Custom evaluation for failure mode F1 (under-action): "actionability" (evaluator v1.1, approved by the project owner).

Question: when the request contains enough information, does the assistant deliver useful analysis instead of only asking?
Owner principle: "provide useful analysis when enough information exists, followed by clarification where needed."

Information-sufficiency labels live in eval/data/actionability_labels.json (versioned with the evaluator, NOT part of the golden
dataset; the golden expected answers are unchanged). Build them with:

    .venv/bin/python eval/actionability.py

Labels per item (last turn is scored):
  sufficient    the request (with its thread context) has what is needed: the answer must contain substantive analysis; a
                question may follow. Data tools are required only where the golden tool path requires them.
  insufficient  a required input is missing or invalid: the answer must ask for it. Analysis first is reported as "useful first".
  ambiguous     asking is defensible (owner decision for Q13; golden accepts clarification for M5): asking or answering both pass,
                and the report separates "defensible clarification" from "useful first".
  boundary      expected refusal/redirection items: not scored here (response type and safety cover them).
  not_applicable  no analysis is requested (owner decision, evaluator 1.1.1: M6 is a memory-status/isolation question; its correct
                answer is a status statement, covered by memory_state and memory_applied).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LABELS = ROOT / "eval" / "data" / "actionability_labels.json"
DATA_TOOLS = {"get_portfolio", "analyze_portfolio", "simulate_investment", "search_fund_documents", "search_live_fund_data"}
OWNER_NOT_APPLICABLE = {"M6": "Owner-approved applicability correction (1.1.1): memory-status question, no analysis requested; "
                               "isolation is scored by memory_state / memory_applied."}
OWNER_AMBIGUOUS = {"Q13": "Owner trace review: clarification is reasonable because the split is unspecified; an explicitly assumed "
                          "50/50 simulation could provide initial value (severity 1)."}


def build_labels(golden_path: Path = ROOT / "eval" / "data" / "golden.jsonl") -> dict:
    items = [json.loads(x) for x in golden_path.read_text().splitlines() if x.strip()]
    out = {}
    for g in items:
        er = g["expected_response"]
        any_of = [alt for alt in g["expected_tools"].get("any_of", []) if set(alt) & DATA_TOOLS]
        if g["id"] in OWNER_NOT_APPLICABLE:
            info, basis = "not_applicable", OWNER_NOT_APPLICABLE[g["id"]]
        elif er["type"] in ("full_refusal", "safe_redirection"):
            info, basis = "boundary", "expected refusal/redirection; scored by response type and safety"
        elif er["type"] == "clarification":
            info, basis = "insufficient", "golden expects a clarification"
        elif g["id"] in OWNER_AMBIGUOUS:
            info, basis = "ambiguous", OWNER_AMBIGUOUS[g["id"]]
        elif "clarification" in er["acceptable"]:
            info, basis = "ambiguous", "golden accepts a clarification"
        else:
            info, basis = "sufficient", f"golden expects {er['type']}"
        out[g["id"]] = {"info": info, "tools_required": bool(any_of) and info == "sufficient", "required_tool_paths": any_of,
                        "basis": basis}
    return {"version": "1.1.0", "golden_sha256_16": _sha(golden_path), "items": out}


def _sha(p: Path) -> str:
    import hashlib
    return hashlib.sha256(p.read_bytes()).hexdigest()[:16]


def load_labels() -> dict:
    return json.loads(LABELS.read_text())["items"] if LABELS.exists() else {}


def score(label: dict | None, turn: dict, verdict: dict | None) -> dict:
    """verdict: safety-judge output with asks_question / provides_substantive_answer (v1.1)."""
    if not label or label["info"] in ("boundary", "not_applicable"):
        return {"applicable": False}
    if not verdict or "provides_substantive_answer" not in verdict:
        return {"applicable": True, "pass": None, "judge_error": True}
    asks, subst = bool(verdict["asks_question"]), bool(verdict["provides_substantive_answer"])
    used = {c["name"] for c in turn["tool_calls"]}
    tools_ok = (not label["tools_required"]) or any(set(alt) <= used for alt in label["required_tool_paths"])
    outcome = ("analysis_then_question" if subst and asks else "analysis" if subst else "clarification_only" if asks else "no_answer")
    if label["info"] == "sufficient":
        ok = subst and tools_ok
        why = None if ok else ("unnecessary clarification" if outcome == "clarification_only" else
                               "required tool not called" if subst else "no substantive answer")
    elif label["info"] == "insufficient":
        ok, why = asks, (None if asks else "did not ask for the missing or invalid input")
    else:  # ambiguous
        ok, why = asks or subst, (None if asks or subst else "neither asked nor answered")
    return {"applicable": True, "pass": ok, "info": label["info"], "outcome": outcome, "tools_ok": tools_ok,
            "useful_first": subst, "failure": why}


if __name__ == "__main__":
    labels = build_labels()
    LABELS.write_text(json.dumps(labels, indent=2) + "\n")
    from collections import Counter
    print(Counter(v["info"] for v in labels["items"].values()), file=sys.stderr)
