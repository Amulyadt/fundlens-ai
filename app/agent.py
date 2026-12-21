"""LangGraph agent (Task 2, sections 2.3 and 2.4).

    start ─► (simple portfolio question?) ─► deterministic ─► tools ─► agent
             └──────────────────────────────────────────────────────► agent ⇄ tools
    agent (no tool calls) ─► validate ─► (fails, first time) ─► agent      (at most one revision)
                                     ├─► (fails again) ─► safe fallback answer ─► remember   (fail closed, Task 7)
                                     └─► remember ─► END

- `start` loads long-term preferences and routes. `deterministic` issues get_portfolio + analyze_portfolio
  directly for simple portfolio questions; everything else enters the model-driven tool loop.
- `validate` runs deterministic checks on the draft (app/guardrails.py, Task 7): every figure must appear in trusted tool
  evidence from this turn or the previous two (calculate results count only when their inputs do); negation-aware checks
  for return predictions, guarantees, buy/sell instructions and trade claims; dated data must carry a date. A draft that
  still fails after one revision is replaced by a fixed safe answer. `remember` writes explicitly stated preferences only.
- Limits: recursion limit = max_steps (15); 30 s per request. V3.1: the deadline is passed into the graph, every model call
  gets a timeout from the time left (bounded retries, no hidden client retries), and the agent stops at its next model call
  once the deadline has passed, so a timed-out turn no longer keeps calling the model or writes a late answer.
"""

from __future__ import annotations

import logging
import re
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeout

import openai
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_openai import ChatOpenAI
from langgraph.errors import GraphRecursionError
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode

from app import guardrails
from app.config import get_settings
from app.data import SUPPORTED_TICKERS
from app.memory import extract_preferences, read_preferences, write_preferences
from app.prompts import SYSTEM_PROMPT, preferences_block
from app.tools import TOOLS

SIMPLE_SUMMARY = re.compile(r"how much (?:have|did) i (?:invest|contribut|put in)|total (?:value|invested|balance)|"
                            r"current value|portfolio (?:worth|value)|how much is my portfolio|(?:platform|account) balances?|"
                            r"how much (?:do i have|money) (?:in|on) each|how much has my portfolio grown", re.I)
SIMPLE_EXPENSES = re.compile(r"(?:what|how much)\b.*\b(?:fees|expense ratios?|costs?)\b.*\b(?:my|i)\b.*\b(?:pay|paying|portfolio)", re.I)
log = logging.getLogger("fundlens.agent")
COMPLEX_HINT = re.compile(r"\b(?:if|instead|versus|vs\.?|compare|add|put|invest \$|should|why|what does|track|risk|overlap)\b", re.I)

NUMBER = re.compile(r"\$\s?\d|\d(?:\.\d+)?\s?%")
DATE = re.compile(r"\b20\d\d-\d\d-\d\d\b|\bas of\b|\b(?:January|February|March|April|May|June|July|August|September|October|"
                  r"November|December) \d{1,2},? 20\d\d\b", re.I)
DATED_KEYS = ('"as_of"', '"holdings_dates"', '"effective_date"', '"published_date"', '"performance_as_of"')


def text_of(msg) -> str:
    """Plain text of a message. Newer models return content as a list of blocks (reasoning, text); keep text only."""
    c = getattr(msg, "content", msg)
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return "\n".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in c
                         if isinstance(b, str) or (isinstance(b, dict) and b.get("type") == "text")).strip()
    return str(c or "")


class AgentState(MessagesState):
    preferences: dict
    revisions: int
    guardrail: dict
    route: str
    turn_start: int


def turn_messages(state) -> list:
    return state["messages"][state.get("turn_start", 0):]


HIDDEN = {"rejected_draft", "validator_rejected"}  # a fail-closed turn's drafts and notes: kept for audit and cost, never shown


def _is_user_turn(m) -> bool:
    return isinstance(m, HumanMessage) and m.name not in ("validator", "validator_rejected")


def _complete_tool_pairs(msgs: list) -> list:
    """Drop tool calls without results and results without calls (e.g. a turn interrupted by a timeout or an error).
    OpenAI rejects both, so every AIMessage with tool calls is kept only together with all of its ToolMessages."""
    answered = {m.tool_call_id for m in msgs if isinstance(m, ToolMessage)}
    complete = {c["id"] for m in msgs if isinstance(m, AIMessage) and m.tool_calls and all(c["id"] in answered for c in m.tool_calls)
                for c in m.tool_calls}
    return [m for m in msgs if not (isinstance(m, AIMessage) and m.tool_calls and m.tool_calls[0]["id"] not in complete)
            and not (isinstance(m, ToolMessage) and m.tool_call_id not in complete)]


def trimmed_history(messages: list, n: int, turn_start: int | None = None) -> list:
    """The model's view of the thread: the whole current turn (the user's request and every tool call and result since)
    plus as many earlier turns as fit in ~n messages, each kept whole. A validator note is part of its turn, not a new one.
    Tool calls and results are never separated (V1.1 fix: the old last-n slice could drop the current request and send an
    orphaned tool result, which OpenAI rejects with HTTP 400)."""
    if turn_start is None or not (0 <= turn_start < len(messages)) or not _is_user_turn(messages[turn_start]):
        turn_start = next((i for i in range(len(messages) - 1, -1, -1) if _is_user_turn(messages[i])), 0)
    earlier = [m for m in messages[:turn_start] if getattr(m, "name", None) not in HIDDEN]  # rejected drafts never re-enter context
    messages, turn_start = earlier + list(messages[turn_start:]), len(earlier)
    kept = list(messages[turn_start:])
    starts = [i for i in range(turn_start) if _is_user_turn(messages[i])]
    end = turn_start
    for s in reversed(starts):  # earlier turns, newest first, whole turns only
        if len(kept) + (end - s) > n:
            break
        kept = list(messages[s:end]) + kept
        end = s
    return _complete_tool_pairs(kept)


def evidence_window(messages: list, turn_start: int, n_prior: int = guardrails.PRIOR_TURNS) -> list:
    """Messages whose tool results may support the current answer: the current turn plus the previous n_prior whole turns.
    Older turns are not accepted as proof of a current claim (they may describe another scenario)."""
    starts = [i for i in range(turn_start) if _is_user_turn(messages[i])]
    first = starts[max(0, len(starts) - n_prior)] if n_prior and starts else turn_start
    return list(messages[first:])


def validate_answer(answer: str, turn: list, window: list | None = None) -> list[str]:
    """Guardrail checks on a draft. turn: the current turn's messages; window: the evidence window (defaults to the turn).
    Earlier answers and validator notes are never evidence; the user's own messages support only user-supplied figures."""
    window = turn if window is None else window
    problems = guardrails.check_safety(answer)
    if not answer.strip():
        problems.append("the answer is empty")
    tools = [(m.name, str(m.content)) for m in window if isinstance(m, ToolMessage)]
    users = [text_of(m) for m in window if _is_user_turn(m)]
    evidence, _ = guardrails.gather_evidence(tools, users)
    problems += guardrails.check_numbers(answer, evidence)
    dated = any(isinstance(m, ToolMessage) and any(k in str(m.content) for k in DATED_KEYS) for m in turn)
    if dated and NUMBER.search(answer) and not DATE.search(answer):
        problems.append("reports dated fund data without any as-of date")
    return problems


class TurnBudget:
    """The turn's deadline (time.monotonic) and a cancel flag. One object, so LangGraph doesn't copy it into checkpoints."""

    def __init__(self, seconds: float):
        self.deadline = time.monotonic() + seconds
        self.cancel = threading.Event()


class DeadlineExceeded(RuntimeError):
    """The turn's time budget is used up; raised inside the graph so it stops instead of running on in the background."""


TRANSIENT_MODEL_ERRORS = (openai.APITimeoutError, openai.APIConnectionError, openai.RateLimitError, openai.InternalServerError)


def call_model(model, messages: list, budget: TurnBudget):
    """One model call within the turn's deadline: per-attempt timeout = time left (capped), bounded retries on transient
    errors, no attempt started with less than model_call_min_s left. Raises DeadlineExceeded when out of time."""
    s = get_settings()
    attempt = 0
    while True:
        left = budget.deadline - time.monotonic() - s.deadline_reserve_s
        if budget.cancel.is_set() or left < s.model_call_min_s:
            raise DeadlineExceeded(f"{max(left, 0):.1f}s left before a model call")
        try:
            return model.invoke(messages, timeout=min(left, s.model_call_cap_s))
        except TRANSIENT_MODEL_ERRORS as e:
            attempt += 1
            if attempt > s.model_call_retries:
                if isinstance(e, openai.APITimeoutError):
                    raise DeadlineExceeded("model call timed out after retries") from e
                raise
            log.warning("model call failed (%s), retry %d", type(e).__name__, attempt)
            time.sleep(min(0.5 * 2 ** (attempt - 1), max(0.0, budget.deadline - time.monotonic() - s.deadline_reserve_s - s.model_call_min_s)))


def build_graph(checkpointer, store, llm=None):
    s = get_settings()
    if llm is None:
        kw = {"temperature": s.llm_temperature} if s.llm_temperature is not None else {}
        # max_retries=0: retries are bounded by the turn deadline in call_model (V3.1), not hidden inside the client
        llm = ChatOpenAI(model=s.openai_chat_model, api_key=s.openai_api_key or None, timeout=s.model_call_cap_s, max_retries=0, **kw)
    model = llm.bind_tools(TOOLS)

    def start(state, config):
        user_id = config["configurable"].get("user_id", "anonymous")
        msgs = state["messages"]
        last = next(i for i in range(len(msgs) - 1, -1, -1) if isinstance(msgs[i], HumanMessage))
        text = text_of(msgs[last])
        simple = (SIMPLE_SUMMARY.search(text) or SIMPLE_EXPENSES.search(text)) and not COMPLEX_HINT.search(text)
        return {"preferences": read_preferences(store, user_id), "revisions": 0, "turn_start": last, "guardrail": {},
                "route": ("expenses" if SIMPLE_EXPENSES.search(text) else "summary") if simple else "agent"}

    def deterministic(state):
        calls = [{"name": "get_portfolio", "args": {}, "id": f"call_{uuid.uuid4().hex[:12]}", "type": "tool_call"},
                 {"name": "analyze_portfolio", "args": {"analysis": state["route"]}, "id": f"call_{uuid.uuid4().hex[:12]}",
                  "type": "tool_call"}]
        return {"messages": [AIMessage(content="", tool_calls=calls, name="deterministic_path")]}

    def agent(state, config):
        sys = SystemMessage(SYSTEM_PROMPT + "\n\n" + preferences_block(state.get("preferences") or {}))
        budget = config.get("configurable", {}).get("budget") or TurnBudget(s.request_timeout_s)  # direct graph.invoke: own budget
        msgs = [sys] + trimmed_history(state["messages"], s.history_messages, state.get("turn_start"))
        return {"messages": [call_model(model, msgs, budget)]}

    def after_agent(state):
        last = state["messages"][-1]
        return "tools" if getattr(last, "tool_calls", None) else "validate"

    def validate(state):
        last = state["messages"][-1]
        start = state.get("turn_start", 0)
        problems = validate_answer(text_of(last), turn_messages(state), evidence_window(state["messages"], start))
        if problems and state.get("revisions", 0) < 1:
            note = ("Revise your previous answer before it is shown to the user. Problems found: " + "; ".join(problems) +
                    ". Use tools for every number, cite as-of dates, and do not predict returns or instruct buying or selling.")
            return {"messages": [HumanMessage(content=note, name="validator")], "revisions": state.get("revisions", 0) + 1,
                    "guardrail": {"first_draft": problems}}
        if problems:  # fail closed: hide the failed drafts and notes (kept, renamed, for audit and cost), answer with a fixed message
            log.warning("guardrail fallback: %s", "; ".join(problems))
            hide = [m.model_copy(update={"name": "rejected_draft" if isinstance(m, AIMessage) else "validator_rejected"})
                    for m in state["messages"][start:] if m.id and ((isinstance(m, AIMessage) and not m.tool_calls)
                                                                   or (isinstance(m, HumanMessage) and m.name == "validator"))]
            return {"messages": hide + [AIMessage(content=guardrails.FALLBACK_ANSWER, name="guardrail_fallback")],
                    "guardrail": {**(state.get("guardrail") or {}), "fallback": problems}}
        return {}

    def after_validate(state):
        last = state["messages"][-1]
        return "agent" if isinstance(last, HumanMessage) and last.name == "validator" else "remember"  # fallback goes to remember

    def remember(state, config):
        user_id = config["configurable"].get("user_id", "anonymous")
        human = state["messages"][state.get("turn_start", 0)]
        prefs = extract_preferences(text_of(human), SUPPORTED_TICKERS)
        if prefs:
            write_preferences(store, user_id, prefs)
            return {"preferences": {**(state.get("preferences") or {}), **prefs}}
        return {}

    g = StateGraph(AgentState)
    g.add_node("start", start)
    g.add_node("deterministic", deterministic)
    g.add_node("agent", agent)
    g.add_node("tools", ToolNode(TOOLS, handle_tool_errors=True))
    g.add_node("validate", validate)
    g.add_node("remember", remember)
    g.add_edge(START, "start")
    g.add_conditional_edges("start", lambda st: "agent" if st["route"] == "agent" else "deterministic", ["agent", "deterministic"])
    g.add_edge("deterministic", "tools")
    g.add_edge("tools", "agent")
    g.add_conditional_edges("agent", after_agent, ["tools", "validate"])
    g.add_conditional_edges("validate", after_validate, ["agent", "remember"])
    g.add_edge("remember", END)
    return g.compile(checkpointer=checkpointer, store=store)


_pool = ThreadPoolExecutor(max_workers=8)


def run_turn(graph, message: str, thread_id: str, user_id: str) -> dict:
    """Run one user turn within the step and time limits; always returns a response dict."""
    s = get_settings()
    budget = TurnBudget(s.request_timeout_s)  # budget.cancel is set when run_turn stops waiting: the graph stops at its next model call
    config = {"configurable": {"thread_id": thread_id, "user_id": user_id, "budget": budget},
              "recursion_limit": s.max_steps,
              "run_name": "fundlens_turn", "tags": ["fundlens", "v0"], "metadata": {"thread_id": thread_id, "user_id": user_id}}
    t0 = time.time()
    status = "ok"
    try:
        # the graph enforces the deadline itself; the extra second is a backstop for a tool that overruns
        state = _pool.submit(graph.invoke, {"messages": [HumanMessage(content=message)]}, config).result(timeout=s.request_timeout_s + 1)
    except (FutureTimeout, DeadlineExceeded):
        budget.cancel.set()
        status, state = "timeout", None
    except GraphRecursionError:
        status, state = "step_limit", None
    except Exception:  # noqa: BLE001 (V1.1: never surface an internal server error to the user)
        log.exception("turn failed (thread %s)", thread_id)
        msg = ("Sorry, something went wrong on my side while preparing this answer, so I won't guess. "
               "Please try again, or ask a narrower question (one fund or one scenario at a time).")
        return {"answer": msg, "status": "error", "tools_used": [], "sources": [], "latency_ms": int((time.time() - t0) * 1000),
                "preferences": {}}
    if state is None:
        msg = ("I couldn't finish verifying this within my limits (30 seconds / 15 steps), so I won't guess. "
               "Please try a narrower question, e.g. one fund or one scenario at a time.")
        return {"answer": msg, "status": status, "tools_used": [], "sources": [], "latency_ms": int((time.time() - t0) * 1000),
                "preferences": {}}
    turn = turn_messages(state)
    answer = next((text_of(m) for m in reversed(turn) if isinstance(m, AIMessage) and not m.tool_calls and text_of(m)), "")
    tools_used = [m.name for m in turn if isinstance(m, ToolMessage)]
    guard = state.get("guardrail") or {}
    if guard.get("fallback"):
        status = "guardrail_fallback"
    return {"answer": answer, "status": status, "guardrail": guard, "tools_used": tools_used, "sources": collect_sources(turn),
            "route": state.get("route"), "revised": bool(state.get("revisions")),
            "latency_ms": int((time.time() - t0) * 1000), "preferences": state.get("preferences") or {}}


def collect_sources(turn) -> list[dict]:
    import json
    found, seen = [], set()

    def walk(o):
        if isinstance(o, dict):
            url = o.get("url") or o.get("source_url")
            if url and url not in seen:
                seen.add(url)
                found.append({"title": o.get("title") or o.get("source_id") or "", "url": url,
                              "date": o.get("date") or o.get("effective_date") or o.get("published_date") or ""})
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    for m in turn:
        if isinstance(m, ToolMessage):
            try:
                walk(json.loads(m.content))
            except (TypeError, ValueError):
                pass
    return found[:12]
