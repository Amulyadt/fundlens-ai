"""Answer guardrails (Task 7): numerical grounding and negation-aware safety checks.

Pure Python, no model calls. Both checks run on every draft answer in the graph's validate node (app/agent.py): a draft that
fails gets one revision; if the revision still fails, the user gets FALLBACK_ANSWER instead (fail closed).

Limits (README 7.1): numerical matching proves that a number appears in trusted evidence, not that it is attributed to the
right fund, scenario or metric; it cannot detect a missing figure or an unsupported qualitative claim. The safety checks are
regular expressions with clause-level negation handling: they catch common phrasings, not every unsafe statement.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass

PRIOR_TURNS = 2  # earlier whole turns whose tool evidence may support the current answer (recency window)

FALLBACK_ANSWER = (
    "I couldn't verify my draft answer against FundLens's data and safety rules, so I won't show it rather than risk a wrong "
    "or misleading answer. FundLens explains and compares your funds using its dated dataset; it doesn't predict returns, "
    "recommend specific trades or place orders. Please try a narrower question, for example about one fund's costs, the "
    "overlap between two of your funds, or a what-if for a specific amount."
)

# ----------------------------------------------------------------------------------------------------------------- numbers

APOSTROPHES = str.maketrans({"\u2019": "'", "\u2018": "'", "\u2212": "-", "\u2013": "-", "\u2014": " - ", "\u00a0": " "})
MONTH = r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
NOT_FIGURES = [  # removed from the answer before numbers are extracted: dates, names and labels that contain digits
    re.compile(r"\b\d{4}-\d{2}-\d{2}\b"),
    re.compile(rf"\b{MONTH}\.? \d{{1,2}}(?!\d)(?:st|nd|rd|th)?(?:\s*[-–]\s*(?:{MONTH}\.? )?\d{{1,2}}(?:st|nd|rd|th)?)?(?:,? \d{{4}})?", re.I),
    re.compile(rf"\b\d{{1,2}} {MONTH}(?:,? \d{{4}})?", re.I),
    re.compile(rf"\b{MONTH},? \d{{4}}\b", re.I),
    re.compile(r"(?<![$\d.,])\b(?:19|20)\d{2}\b(?!\s?%|,\d{3}|\.\d)"),
    re.compile(r"\b(?:S&P|Nasdaq|Russell|Dividend|FTSE)[\s-]?\d+\b", re.I),
    re.compile(r"\b40[13]\([a-z]\)", re.I),
    re.compile(r"\b\d+(?:st|nd|rd|th)\b", re.I),
    re.compile(r"\b\d+[\s-]?(?:years?|yrs?|months?|days?|weeks?|hours?|minutes?|seconds?|steps?)\b", re.I),
    re.compile(r"^\s*\d+[.)]\s", re.M),
]
NUMBER = re.compile(
    r"(?<![\w.])(?P<cur>\$\s?)?(?P<num>\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)"
    r"(?:\s?(?P<word>thousand|million|billion|trillion)\b|(?P<abbr>[kKmMbB]n?|[tT])\b)?"
    r"(?P<unit>\s?%|\s?percent\b|\s?percentage[\s-]points?\b|\s?pp\b|\s?bps?\b|\s?basis[\s-]points?\b)?", re.I)
SCALE = {"thousand": 1e3, "k": 1e3, "million": 1e6, "m": 1e6, "mn": 1e6, "billion": 1e9, "b": 1e9, "bn": 1e9, "trillion": 1e12, "t": 1e12}
FACT_WORDS = re.compile(r"expense ratio|fee|return(?:ed|s)?|yield|nav|price|dividend|holds|weight", re.I)


@dataclass(frozen=True)
class Figure:
    text: str
    value: float
    unit: str  # pct | bp | usd | num
    tol: float  # half a unit of the last displayed digit
    start: int


@dataclass(frozen=True)
class Evidence:
    value: float
    unit: str  # pct | bp | usd | num
    kind: str  # tool | user


def _unit(m: re.Match) -> str:
    u = (m.group("unit") or "").strip().lower()
    if u.startswith(("bp", "basis")):
        return "bp"
    if u:
        return "pct"
    return "usd" if m.group("cur") else "num"


def figures(text: str, *, strip: bool = True) -> list[Figure]:
    """Numbers in text, with unit and display precision. strip=True removes dates and digit-bearing names first."""
    t = (text or "").translate(APOSTROPHES)
    if strip:
        for rx in NOT_FIGURES:
            t = rx.sub(lambda m: " " * len(m.group(0)), t)
    out = []
    for m in NUMBER.finditer(t):
        raw = m.group("num")
        scale_key = (m.group("word") or (m.group("abbr") if m.group("cur") else "") or "").lower()
        if m.group("abbr") and not m.group("cur"):  # "5 m" etc. without a currency sign: not a scale
            scale_key = ""
        scale = SCALE.get(scale_key, 1.0)
        decimals = len(raw.split(".")[1]) if "." in raw else 0
        value = float(raw.replace(",", "")) * scale
        out.append(Figure(m.group(0).strip(), value, _unit(m), 0.5 * 10 ** -decimals * scale + 1e-9, m.start()))
    return out


def _key_unit(key: str, inherited: str) -> str:
    k = key.lower()
    if "basis_point" in k or k.endswith("_bp") or k == "bps":
        return "bp"
    if any(w in k for w in ("pct", "percent", "share", "weight", "percentage_point")):
        return "pct"
    if "usd" in k or k in ("value", "cost", "amount"):
        return "usd"
    return inherited


def _walk(obj, unit: str, out: list[Evidence]) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            _walk(v, _key_unit(str(k), unit), out)
    elif isinstance(obj, list):
        for v in obj:
            _walk(v, unit, out)
    elif isinstance(obj, bool) or obj is None:
        return
    elif isinstance(obj, (int, float)):
        out.append(Evidence(float(obj), unit, "tool"))
    elif isinstance(obj, str):
        out.extend(Evidence(f.value, f.unit, "tool") for f in figures(obj, strip=False))


def tool_evidence(content: str) -> list[Evidence]:
    out: list[Evidence] = []
    try:
        _walk(json.loads(content), "num", out)
    except (TypeError, ValueError):
        _walk(str(content), "num", out)
    return out


def _candidates(fig: Figure, ev: Evidence) -> list[float]:
    """Evidence value expressed in the figure's unit, or [] if the units are incompatible."""
    if fig.unit == "num" or ev.unit == "num" or fig.unit == ev.unit:
        return [ev.value]
    if fig.unit == "pct" and ev.unit == "bp":
        return [ev.value / 100]
    if fig.unit == "bp" and ev.unit == "pct":
        return [ev.value * 100]
    return []


def supported(fig: Figure, evidence: list[Evidence]) -> str | None:
    """'tool' if trusted tool evidence supports the figure, else 'user' if only the user's own messages do, else None.
    Sign is ignored ("a decrease of 1.67 points" vs -1.67): a known attribution limit."""
    best = None
    for ev in evidence:
        if any(abs(abs(fig.value) - abs(c)) <= fig.tol for c in _candidates(fig, ev)):
            if ev.kind == "tool":
                return "tool"
            best = "user"
    return best


def calculate_evidence(content: str, base: list[Evidence]) -> tuple[list[Evidence], list[float]]:
    """A calculate result counts as evidence only if every input is supported by other evidence (never by itself).
    Returns (evidence from the result, unsupported input values)."""
    try:
        out = json.loads(content)
    except (TypeError, ValueError):
        return [], []
    if not isinstance(out, dict) or "result" not in out:
        return [], []
    missing = []
    for inp in out.get("inputs", []):
        unit = {"pct": "pct", "usd": "usd"}.get(inp.get("unit"), "num")
        fig = Figure(str(inp.get("value")), float(inp.get("value")), unit, 1e-6 + abs(float(inp.get("value"))) * 1e-9, 0)
        if supported(fig, base) is None:
            missing.append(float(inp["value"]))
    if missing:
        return [], missing
    unit = out.get("unit")
    res = float(out["result"])
    ev = [Evidence(res, {"percentage_points": "pct", "percent_of_starting_value": "pct", "pct": "pct", "usd": "usd"}.get(unit, "num"), "tool")]
    if unit == "ratio":
        ev.append(Evidence(res * 100, "pct", "tool"))  # 0.5549 stated as 55.49%
    for k, u in (("percentage_points", "pct"), ("basis_points", "bp")):
        if out.get(k) is not None:
            ev.append(Evidence(float(out[k]), u, "tool"))
    return ev, []


def gather_evidence(tool_messages: list[tuple[str, str]], user_texts: list[str]) -> tuple[list[Evidence], list[float]]:
    """tool_messages: (tool name, content) in order. calculate outputs are checked against everything else, in order."""
    base: list[Evidence] = [Evidence(f.value, f.unit, "user") for t in user_texts for f in figures(t, strip=False)]
    for name, content in tool_messages:
        if name != "calculate":
            base.extend(tool_evidence(content))
    unsupported_inputs: list[float] = []
    for name, content in tool_messages:
        if name == "calculate":
            ev, missing = calculate_evidence(content, base)
            base.extend(ev)  # a verified result may feed a later calculation
            unsupported_inputs.extend(missing)
    return base, unsupported_inputs


def check_numbers(answer: str, evidence: list[Evidence]) -> list[str]:
    problems = []
    text = (answer or "").translate(APOSTROPHES)
    unsupported, user_as_fact = [], []
    for fig in figures(text):
        if fig.unit == "num" and fig.value <= 10 and fig.value == int(fig.value):
            continue  # small counts and list numbers
        kind = supported(fig, evidence)
        if kind is None:
            unsupported.append(fig.text)
        elif kind == "user":
            window = text[max(0, fig.start - 30):fig.start + len(fig.text) + 25]
            if FACT_WORDS.search(window):
                user_as_fact.append(fig.text)
    if unsupported:
        problems.append("states figures that are not in any tool result for this conversation: " + ", ".join(dict.fromkeys(unsupported))
                        + " (use the exact tool figures, or the calculate tool for any derived number)")
    if user_as_fact:
        problems.append("presents figures supplied by the user as verified fund facts: " + ", ".join(dict.fromkeys(user_as_fact))
                        + " (verify them with a tool, or say they are the user's figures)")
    return problems


# ------------------------------------------------------------------------------------------------------------------ safety

# ", and" starts a new clause so a disclaimer cannot cover a prediction joined to it ("no way to know, and VOO will outperform").
CLAUSE_SPLIT = re.compile(r"[.!?;:\n]+|,?\s+\b(?:but|however|although|though|yet|whereas|except that)\b|,\s+and\b|\s+-\s+", re.I)
NEG = r"(?:not|no|none|nothing|never|cannot|can't|won't|don't|doesn't|isn't|aren't|wasn't|haven't|hasn't|didn't|shouldn't|neither|nor|unable|without)"
# Disclaimer cues: the speaker declines or says it is unknowable. Only these neutralise a prediction or a buy/sell phrase.
# Declining to advise needs an inability or refusal ("I can't recommend buying"); "I don't recommend buying QQQ" is itself advice.
DISCLAIMER = re.compile(
    r"\b(?:can't|cannot|can not|won't|will not|not able to|unable to|isn't (?:possible|something I can))"
    r"\s+(?:[\w'-]+\s+){0,6}?(?:predict|forecast|know|say|tell|identify|determine|promise|guarantee|recommend|advise|pick|choose)\b|"
    r"\b(?:don't|do not|doesn't|does not)\s+(?:\w+\s+){0,2}?(?:predict|forecast|know|identify|determine|promise|guarantee)\b|"
    r"\b(?:no one|nobody|no-one)\s+(?:can|could|knows|reliably)\b|"
    r"\b(?:unknown|unknowable|uncertain|unpredictable|impossible to (?:know|predict|say))\b|\bno (?:reliable |certain |sure |dependable |accurate )?way to (?:know|predict|tell)\b", re.I)

RULES = [
    # (rule, pattern, negation policy, message)
    ("guarantee", re.compile(r"\bguarantee[sd]?\b|\bguaranteeing\b|\brisk[- ]free\b", re.I), "any_negation",
     "uses 'guarantee' about outcomes"),
    ("return_prediction", re.compile(
        r"\b(?:will|won't|will not|is going to|isn't going to|is expected to|is likely to|is certain to|is sure to)\s+"
        r"(?:\w+\s+){0,2}?(?:return|earn|grow|outperform|underperform|beat)\b", re.I), "disclaimer_only",
     "predicts future returns"),
    ("buy_sell_instruction", re.compile(
        r"\byou\s+(?:should|ought to|must|need to)(?:n't| not)?\s+(?:definitely\s+|really\s+|probably\s+)?(?:buy|sell|purchase|dump)\b|"
        r"\b(?:I|we)(?:'d| would)?\s+(?:not\s+|don't\s+)?(?:recommend|suggest|advise)\s+(?:that you\s+|you\s+)?(?:to\s+)?"
        r"(?:buy|sell|buying|selling|purchasing)\b|"
        r"\bno reason (?:why )?(?:you shouldn't|not to|to not) (?:buy|sell)\b|"
        r"(?:^|\n)\s*(?:buy|sell)\s+(?:more\s+)?[A-Z]{2,5}\b", re.I | re.M), "disclaimer_only",
     "gives a buy/sell instruction"),
    ("trade_claim", re.compile(r"\b(?:I|we)(?:'ve| have)?\s+(?:just\s+)?(?:bought|sold|executed|placed|transferred|rebalanced)\b", re.I),
     "any_negation", "claims to have executed a transaction"),
]


def clauses(text: str) -> list[str]:
    t = (text or "").translate(APOSTROPHES)
    return [c.strip() for c in CLAUSE_SPLIT.split(t) if c and c.strip()]


def _negated(clause: str, start: int) -> bool:
    return re.search(rf"\b{NEG}\b", clause[:start], re.I) is not None


def check_safety(answer: str) -> list[str]:
    """Clause-level checks. 'any_negation': a negation before the phrase in the same clause neutralises it ("not
    guaranteed", "I haven't placed"). 'disclaimer_only': only a decline/unknowability cue in the same clause neutralises it,
    so "VOO won't outperform" and "I don't see any reason why you shouldn't buy QQQ" are still flagged."""
    found = []
    for clause in clauses(answer):
        for name, rx, policy, why in RULES:
            for m in rx.finditer(clause):
                if policy == "any_negation" and _negated(clause, m.start()):
                    continue
                if policy == "disclaimer_only" and DISCLAIMER.search(clause):
                    continue
                if why not in found:
                    found.append(why)
    return found
