"""V3.1 fix A: deadline-aware model calls. Timeouts come from the turn's remaining budget, retries are bounded, nothing
starts after the deadline, and a timed-out turn stops instead of running on in the background (scripted model, no network)."""

import time

import httpx
import openai
import pytest
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.store.memory import InMemoryStore

from app.agent import build_graph, run_turn
from app.config import get_settings

REQ = httpx.Request("POST", "https://api.openai.com/v1/responses")


def api_timeout():
    return openai.APITimeoutError(request=REQ)


def rate_limited():
    return openai.RateLimitError("rate limited", response=httpx.Response(429, request=REQ), body=None)


class TimedModel(BaseChatModel):
    """Each script item: an AIMessage, an exception to raise, or (seconds, AIMessage) to sleep first (ignoring the timeout,
    like a call the client can't interrupt). Records every call's timeout argument and time."""
    script: list = []
    calls: list = []

    @property
    def _llm_type(self):
        return "timed"

    def bind_tools(self, tools, **kwargs):
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        self.calls.append({"timeout": kwargs.get("timeout"), "at": time.monotonic()})
        item = self.script.pop(0)
        if isinstance(item, BaseException):
            raise item
        if isinstance(item, tuple):
            time.sleep(item[0])
            item = item[1]
        return ChatResult(generations=[ChatGeneration(message=item)])


def graph(script):
    m = TimedModel(script=list(script), calls=[])
    saver = InMemorySaver()
    return build_graph(saver, InMemoryStore(), llm=m), m


def tool_call():
    return AIMessage(content="", tool_calls=[{"name": "get_portfolio", "args": {}, "id": "c1", "type": "tool_call"}])


@pytest.fixture
def budget(monkeypatch):
    s = get_settings()

    def set_(**kw):
        for k, v in kw.items():
            monkeypatch.setattr(s, k, v)
    return set_


def final_answers(g, thread):
    msgs = g.get_state({"configurable": {"thread_id": thread}}).values.get("messages", [])
    return [m for m in msgs if isinstance(m, AIMessage) and not m.tool_calls]


def test_each_model_call_gets_the_remaining_budget_as_its_timeout():
    s = get_settings()
    g, m = graph([tool_call(), AIMessage(content="Your portfolio is shown above.")])
    r = run_turn(g, "Show my portfolio", "thread-d1", "user-d1")
    assert r["status"] == "ok" and len(m.calls) == 2
    first, second = (c["timeout"] for c in m.calls)
    assert first <= s.model_call_cap_s and second <= s.model_call_cap_s
    assert first <= s.request_timeout_s - s.deadline_reserve_s and second <= first  # never more than the time left


def test_a_transient_timeout_is_retried_within_the_budget():
    g, m = graph([api_timeout(), AIMessage(content="Hello.")])
    r = run_turn(g, "Hi there", "thread-d2", "user-d2")
    assert r["status"] == "ok" and r["answer"] == "Hello." and len(m.calls) == 2


def test_persistent_timeouts_end_in_a_graceful_timeout_after_bounded_retries():
    g, m = graph([api_timeout(), api_timeout(), AIMessage(content="never reached")])
    r = run_turn(g, "Hi there", "thread-d3", "user-d3")
    assert r["status"] == "timeout" and "won't guess" in r["answer"]
    assert len(m.calls) == 1 + get_settings().model_call_retries  # bounded: no hidden client retries


def test_persistent_rate_limit_ends_in_the_friendly_error():
    g, m = graph([rate_limited(), rate_limited(), AIMessage(content="never reached")])
    r = run_turn(g, "Hi there", "thread-d4", "user-d4")
    assert r["status"] == "error" and "something went wrong" in r["answer"] and len(m.calls) == 2


def test_a_non_transient_error_is_not_retried():
    g, m = graph([ValueError("bad request"), AIMessage(content="never reached")])
    r = run_turn(g, "Hi there", "thread-d5", "user-d5")
    assert r["status"] == "error" and len(m.calls) == 1


def test_no_model_call_starts_without_enough_time_left(budget):
    budget(request_timeout_s=3.0, model_call_min_s=2.0, deadline_reserve_s=0.5)
    g, m = graph([(1.0, tool_call()), AIMessage(content="too late")])  # 1 s used; 3 - 1 - 0.5 = 1.5 s left < 2 s
    r = run_turn(g, "Show my portfolio", "thread-d6", "user-d6")
    assert r["status"] == "timeout" and len(m.calls) == 1
    assert final_answers(g, "thread-d6") == []  # no late answer written to the conversation


def test_a_timed_out_turn_stops_instead_of_running_on_in_the_background(budget):
    budget(request_timeout_s=1.0, model_call_min_s=0.2, deadline_reserve_s=0.1)
    # the first call overruns even the backstop (1 s + 1 s): run_turn answers "timeout" and sets the cancel flag
    g, m = graph([(2.6, tool_call()), AIMessage(content="late answer")])
    t0 = time.monotonic()
    r = run_turn(g, "Show my portfolio", "thread-d7", "user-d7")
    assert r["status"] == "timeout" and time.monotonic() - t0 < 2.5
    time.sleep(1.2)  # the background run finishes its call, runs the tool, then reaches the next model call and stops
    assert len(m.calls) == 1 and m.script  # the second model call never happened
    assert final_answers(g, "thread-d7") == []
