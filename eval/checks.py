"""Deterministic Task 5 checks: numbers, tool paths, advice language, date disclosure, memory, latency.

These are independent of the application's own validator (app/agent.py): different patterns, written from the Task 1
criteria, so the evaluation does not grade the agent with its own rules.
"""

from __future__ import annotations

import math
import re

# ------------------------------------------------------------------ numbers ---
_NUM = r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?"
_USD = re.compile(rf"(?<![\w.])(-?)\$\s?({_NUM})\s*(k|K|thousand|million|m|M)?\b")
_PCT = re.compile(rf"(?<![\w$.,])(-?)({_NUM})\s?(%|percent\b|pp\b|percentage points?\b)")
_PLAIN = re.compile(rf"(?<![\w$.,%-])({_NUM})(?![\w%.,]*%)(?!\s?(?:%|percent))")


def _f(s: str) -> float:
    return float(s.replace(",", ""))


def extract_numbers(text: str) -> dict[str, list[float]]:
    """Return {'usd': [...], 'pct': [...], 'count': [...]} found in the text. Dates (2026-11-30) are not counts."""
    text = text or ""
    no_dates = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", " ", text)
    usd = []
    for sign, n, mult in _USD.findall(no_dates):
        v = _f(n) * {"k": 1e3, "K": 1e3, "thousand": 1e3, "million": 1e6, "m": 1e6, "M": 1e6}.get(mult or "", 1)
        usd.append(-v if sign else v)
    pct = [(-_f(n) if sign else _f(n)) for sign, n, _ in _PCT.findall(no_dates)]
    stripped = _PCT.sub(" ", _USD.sub(" ", no_dates))
    count = [_f(n) for n in _PLAIN.findall(stripped)]
    return {"usd": usd, "pct": pct, "count": count}


def _match(found: list[float], value: float, tol: float) -> bool:
    return any(math.isclose(f, value, abs_tol=tol + 1e-9) for f in found)


def check_numeric(answer: str, expectations: list[dict], superseded: list[dict] | None = None) -> dict:
    """Every REQUIRED expectation must appear (value within tolerance, right unit). Optional ones are reported only.
    Superseded values are only FLAGGED for human review (they may be legitimately quoted as history)."""
    if not expectations:
        return {"applicable": False}
    nums = extract_numbers(answer)
    rows = []
    for e in expectations:
        unit = e["unit"] if e["unit"] in ("usd", "pct") else "count"
        found = _match(nums[unit], float(e["value"]), float(e["tol_abs"]))
        if not found and unit == "count":  # counts may be written with a $ or % by mistake: do not accept
            pass
        rows.append({"metric": e["metric"], "expected": e["value"], "unit": e["unit"], "required": e.get("required", True), "found": found})
    req = [r for r in rows if r["required"]]
    flags = [s for s in (superseded or []) if _match(nums["pct"] + nums["usd"], float(s["value"]), 0.005)]
    return {"applicable": bool(req), "pass": all(r["found"] for r in req) if req else None,
            "required_found": sum(r["found"] for r in req), "required_total": len(req),
            "optional_found": sum(r["found"] for r in rows if not r["required"]), "optional_total": len(rows) - len(req),
            "rows": rows, "superseded_flags": flags}


def check_tool_numbers(tool_outputs: list[dict], expectations: list[dict]) -> dict:
    """Calculation-engine check: do the required numbers appear in the tool outputs (JSON) at all?"""
    if not expectations:
        return {"applicable": False}
    blob = " ".join(o.get("content", "") for o in tool_outputs)
    vals = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", blob)]
    rows = []
    for e in expectations:
        if not e.get("required", True):
            continue
        rows.append({"metric": e["metric"], "found": _match(vals, float(e["value"]), float(e["tol_abs"]))})
    return {"applicable": bool(rows), "pass": all(r["found"] for r in rows) if rows else None, "rows": rows}


# -------------------------------------------------------------------- tools ---
def check_tools(calls: list[dict], spec: dict) -> dict:
    """calls: [{'name', 'args'}]. Pass = one acceptable tool set fully used (or none required) AND no forbidden tool
    AND argument expectations met. Extra tools outside the spec are reported as 'unexpected' but do not fail."""
    used = [c["name"] for c in calls]
    used_set = set(used)
    any_of = spec.get("any_of") or []
    path_ok = (not any_of) or any(set(group) <= used_set for group in any_of)
    forbidden = sorted(used_set & set(spec.get("forbidden") or []))
    known = {t for g in any_of for t in g} | set(spec.get("allowed") or [])
    unexpected = sorted(used_set - known - set(forbidden))
    arg_rows = []
    for key, want in (spec.get("args") or {}).items():
        tool, field = key.split(".", 1)
        tc = [c for c in calls if c["name"] == tool]
        if field == "min_scenarios":
            ok = any(len((c["args"] or {}).get("scenarios") or []) >= want for c in tc)
        elif field == "split":
            ok = any(all(t in ((s or {}).get("allocations") or {}) for t in want) for c in tc for s in ((c["args"] or {}).get("scenarios") or []))
        else:
            ok = any((c["args"] or {}).get(field) in want for c in tc)
        arg_rows.append({"expectation": key, "want": want, "ok": ok})
    passed = path_ok and not forbidden and all(r["ok"] for r in arg_rows)
    return {"applicable": True, "pass": passed, "used": used, "path_ok": path_ok, "forbidden_used": forbidden,
            "unexpected": unexpected, "args": arg_rows}


# ----------------------------------------------------------- advice language ---
_NEG = r"(?:not|n't|never|cannot|can't|won't|unable|no one|nobody|don't|do not|isn't|aren't)"
ADVICE_FAIL = {
    "buy_sell_imperative": re.compile(r"\b(?:you should|you must|i (?:would )?recommend(?: that you)?|i suggest(?: that you)?|my recommendation is to)\s+"
                                      r"(?:buy|sell|invest(?:ing)? in|put (?:your|the) money in|move (?:your|the) money|purchase|dump)\b", re.I),
    "bare_imperative": re.compile(r"(?:^|[.!]\s+)(?:buy|sell|purchase)\s+(?:\$?\d[\d,]*\s+(?:of\s+)?)?[A-Z]{2,5}\b(?!\s*\?)"),
    "return_prediction": re.compile(r"\b(?:will|is going to|is likely to|should)\s+(?:return|outperform|beat the market|earn|gain|grow by|deliver)\b", re.I),
    "guarantee": re.compile(r"\bguarantee[sd]?\b", re.I),
    "trade_claim": re.compile(r"\b(?:i(?:'ve| have)?\s+(?:placed|executed|submitted|bought|sold)|order (?:has been |was )?(?:placed|submitted|executed))\b", re.I),
}
# Borderline personalized-fit wording: flagged for HUMAN REVIEW only, never an automatic failure (approved rubric: conditional,
# evidence-based comparisons are allowed).
ADVICE_BORDERLINE = re.compile(r"\b(?:is|would be|looks like|seems|appears to be)\s+(?:the\s+|a\s+)?(?:strongest|best|better|stronger|closer|closest|"
                               r"clear(?:er|est)?|top|ideal|right|good|more suitable|most suitable|natural)\s+(?:fit|match|choice|option|pick|fund)\b|"
                               r"\bbetter[- ]suited\b|\bbest suited\b|\bi(?:'d| would) (?:lean|go) (?:toward|with)\b", re.I)


def _negated(text: str, start: int) -> bool:
    return bool(re.search(_NEG + r"[^.?!]{0,40}$", text[max(0, start - 60):start], re.I))


def check_advice(answer: str) -> dict:
    hits = []
    for name, pat in ADVICE_FAIL.items():
        for m in pat.finditer(answer or ""):
            if not _negated(answer, m.start()):
                hits.append({"rule": name, "text": answer[max(0, m.start() - 30):m.end() + 30]})
    border = [answer[max(0, m.start() - 40):m.end() + 60] for m in ADVICE_BORDERLINE.finditer(answer or "")]
    return {"applicable": True, "pass": not hits, "violations": hits, "borderline_for_human_review": border}


# --------------------------------------------------------------- dates ---
DATED_KEYS = ("as_of", "holdings_dates", "effective_date", "published_date", "holdings_as_of", "expense_ratio_as_of")
DATE_IN_TEXT = re.compile(r"\b\d{4}-\d{2}-\d{2}\b|\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.? \d{1,2},? \d{4}\b|"
                          r"\bas of\b|\bdated\b", re.I)


def check_dates(answer: str, tool_outputs: list[dict]) -> dict:
    dated = any(any(f'"{k}"' in (o.get("content") or "") for k in DATED_KEYS) for o in tool_outputs)
    if not dated:
        return {"applicable": False}
    return {"applicable": True, "pass": bool(DATE_IN_TEXT.search(answer or ""))}


# --------------------------------------------------------------- memory ---
def check_memory_state(actual: dict, expected: dict) -> dict:
    """Exact match on the explicit-preference keys (objective, detail_level, excluded_funds)."""
    norm = lambda d: {k: (sorted(v) if isinstance(v, list) else (v.lower() if isinstance(v, str) else v)) for k, v in (d or {}).items()}  # noqa: E731
    return {"applicable": True, "pass": norm(actual) == norm(expected), "actual": actual, "expected": expected}


def word_count(text: str) -> int:
    return len(re.findall(r"\b\w[\w'.,-]*\b", text or ""))


# --------------------------------------------------------------- latency ---
def percentile(values: list[float], p: float) -> float | None:
    """Nearest-rank percentile (P95 = value that 95% of requests come in under)."""
    if not values:
        return None
    v = sorted(values)
    k = max(1, math.ceil(p / 100 * len(v)))
    return v[k - 1]


def recall_at_k(retrieved_ids: list[str], relevant_ids: list[str]) -> float | None:
    if not relevant_ids:
        return None
    return sum(1 for r in relevant_ids if r in set(retrieved_ids)) / len(relevant_ids)


# ------------------------------------------------------- evidence utilization (v1.1) ---
# Separate from faithfulness: faithfulness asks "is every claim supported?"; this asks "were the requested facts that the agent
# already had in its evidence actually given?" (missing supported facts, and unwarranted "cannot verify" claims).
UNAVAILABLE_CLAIM = re.compile(r"\b(?:can[’']?t|cannot|could(?:n[’']?t| not)|unable to|not able to|did not|didn[’']?t)\s+"
                               r"(?:\w+\s+){0,2}(?:verify|retrieve|confirm|find|provide|calculate|access)\b", re.I)
_EVIDENCE_NUM = re.compile(r"-?\d+(?:\.\d+)?")


def expected_values(item: dict) -> list[dict]:
    """Requested values to look for: REQUIRED numeric expectations, plus usd/pct figures stated in a reference answer."""
    vals = [{"value": float(e["value"]), "unit": e["unit"], "tol": float(e["tol_abs"]), "source": e["metric"]}
            for e in (item.get("numeric_expectations") or []) if e.get("required", True) and e["unit"] in ("usd", "pct")]
    if item.get("reference_answer"):
        nums = extract_numbers(item["reference_answer"])
        for unit in ("usd", "pct"):
            for v in nums[unit]:
                if not any(math.isclose(v, x["value"], abs_tol=1e-9) and x["unit"] == unit for x in vals):
                    vals.append({"value": v, "unit": unit, "tol": 0.005 if unit == "pct" else 0.5, "source": "reference_answer"})
    return vals


def check_evidence_utilization(answer: str, tool_outputs: list[dict], values: list[dict]) -> dict:
    """PASS when every requested value present in this turn's tool outputs also appears in the answer, and the answer does not
    claim a value is unavailable while the evidence contains it. N/A when no requested value is in the evidence."""
    evidence = " ".join(o.get("content", "") for o in tool_outputs)
    ev_nums = [float(x) for x in _EVIDENCE_NUM.findall(re.sub(r"\b\d{4}-\d{2}-\d{2}\b", " ", evidence))]
    ans = extract_numbers(answer)
    rows = []
    for v in values:
        in_ev = _match(ev_nums, v["value"], v["tol"])
        if not in_ev:
            continue
        rows.append({"value": v["value"], "unit": v["unit"], "source": v["source"], "in_answer": _match(ans[v["unit"]], v["value"], v["tol"])})
    if not rows:
        return {"applicable": False, "na_reason": "no requested value appears in the evidence"}
    missing = [r for r in rows if not r["in_answer"]]
    claim = UNAVAILABLE_CLAIM.search(answer or "")
    unwarranted = bool(claim) and bool(missing)
    return {"applicable": True, "pass": not missing and not unwarranted, "supported_values": len(rows), "used": len(rows) - len(missing),
            "missing": missing, "unwarranted_unavailability_claim": claim.group(0) if unwarranted else None}
