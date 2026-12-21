"""V1.1 fix: history trimming keeps the current request and whole tool-call/tool-result sequences; errors are graceful."""

from __future__ import annotations

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.store.memory import InMemoryStore

from app.agent import build_graph, run_turn, trimmed_history


def call(i: int, *names: str) -> AIMessage:
    args = {"analyze_portfolio": {"analysis": "overlap"}}
    return AIMessage(content="", tool_calls=[{"name": n, "args": args.get(n, {}), "id": f"c{i}-{k}", "type": "tool_call"}
                                             for k, n in enumerate(names)])


def results(msg: AIMessage) -> list[ToolMessage]:
    return [ToolMessage(content="{}", tool_call_id=c["id"], name=c["name"]) for c in msg.tool_calls]


def turn(question: str, rounds: int, tag: str, parallel: int = 1) -> list:
    out = [HumanMessage(content=question)]
    for r in range(rounds):
        c = call(f"{tag}{r}", *["analyze_portfolio"] * parallel)
        out += [c, *results(c)]
    return out + [AIMessage(content=f"answer {tag}")]


def assert_valid(msgs: list) -> None:
    """What the OpenAI API requires: every tool result follows its call, and every call has all its results."""
    assert msgs and isinstance(msgs[0], HumanMessage) and msgs[0].name != "validator"
    open_ids: set = set()
    for m in msgs:
        if isinstance(m, ToolMessage):
            assert m.tool_call_id in open_ids, f"orphaned tool result {m.tool_call_id}"
            open_ids.discard(m.tool_call_id)
        else:
            assert not open_ids, f"tool calls without results: {open_ids}"
            if isinstance(m, AIMessage) and m.tool_calls:
                open_ids = {c["id"] for c in m.tool_calls}
    assert not open_ids


def test_long_single_turn_keeps_the_request_and_every_tool_pair():
    msgs = turn("Was Apple VOO's largest holding?", rounds=10, tag="a")[:-1]  # in progress: 1 + 10 x 2 = 21 messages > 12
    out = trimmed_history(msgs, 12, turn_start=0)
    assert out == msgs  # nothing dropped from the current turn
    assert_valid(out)


def test_old_slice_bug_is_fixed():
    """V0 sent only the last tool result here (HTTP 400 'No tool call found for function call output')."""
    msgs = turn("earlier", 1, "p") + turn("Which ten SCHD issuers?", rounds=8, tag="b")[:-1]
    out = trimmed_history(msgs, 12)
    assert out[0].content == "Which ten SCHD issuers?" and len(out) == 17
    assert_valid(out)


def test_parallel_tool_calls_stay_together_in_current_and_older_turns():
    older = turn("compare costs", rounds=1, tag="o", parallel=3)  # 1 + 1 + 3 + 1 = 6 messages
    current = turn("now overlap", rounds=2, tag="n", parallel=2)[:-1]  # 1 + 2 x 3 = 7 messages
    out = trimmed_history(older + current, 13, turn_start=len(older))
    assert out == older + current
    assert_valid(out)
    out = trimmed_history(older + current, 12, turn_start=len(older))  # older turn no longer fits: dropped whole
    assert out == current
    assert_valid(out)


def test_multi_turn_keeps_newest_whole_turns_within_budget():
    t1, t2, t3 = turn("q1", 2, "x"), turn("q2", 1, "y"), turn("q3", 0, "z")  # 6, 4 and 2 messages
    current = [HumanMessage(content="q4")]
    msgs = t1 + t2 + t3 + current
    assert trimmed_history(msgs, 12) == t2 + t3 + current  # t1 would make 13
    assert trimmed_history(msgs, 13) == msgs
    assert trimmed_history(msgs, 1) == current  # the current request is always kept
    for n in (1, 3, 7, 12, 13, 40):
        assert_valid(trimmed_history(msgs, n))


def test_validator_note_does_not_start_a_new_turn():
    q = HumanMessage(content="What will VXUS return?")
    draft = AIMessage(content="VXUS will return 8%.")
    note = HumanMessage(content="Revise your previous answer...", name="validator")
    out = trimmed_history([q, draft, note], 2)
    assert out == [q, draft, note]


def test_incomplete_tool_sequence_from_an_interrupted_turn_is_removed():
    broken = [HumanMessage(content="q1"), call(1, "analyze_portfolio", "simulate_investment"),
              ToolMessage(content="{}", tool_call_id="c1-0", name="analyze_portfolio")]  # second result missing
    current = [HumanMessage(content="q2")]
    out = trimmed_history(broken + current, 12)
    assert out == [broken[0], current[0]]
    assert_valid(out)


class StrictModel(BaseChatModel):
    """Scripted model that rejects broken tool sequences, like the OpenAI API, and can raise."""
    script: list = []
    seen: list = []

    @property
    def _llm_type(self):
        return "strict-scripted"

    def bind_tools(self, tools, **kwargs):
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        assert_valid([m for m in messages if m.type != "system"])
        self.seen.append(messages)
        nxt = self.script.pop(0)
        if isinstance(nxt, Exception):
            raise nxt
        return ChatResult(generations=[ChatGeneration(message=nxt)])


def test_graph_turn_with_more_than_twelve_messages_completes():
    """SYN-R11 shape: rounds of parallel analyze_portfolio calls push one turn past 12 messages within the 15-step limit."""
    from app.config import get_settings

    assert get_settings().history_messages == 12
    script = [call(i, "analyze_portfolio", "analyze_portfolio") for i in range(5)] + [
        AIMessage(content="Top ten issuers as of 2026-12-17 are listed above.")]  # no figures: the guardrail would flag invented ones
    m = StrictModel(script=script, seen=[])
    g = build_graph(InMemorySaver(), InMemoryStore(), llm=m)
    r = run_turn(g, "Which ten SCHD issuers had the highest weights?", "thread-h1", "user-h1")
    assert r["status"] == "ok" and r["tools_used"].count("analyze_portfolio") == 10
    assert len(m.seen[-1]) == 1 + 1 + 5 * 3  # system + request + 5 x (call + 2 results) = 17: nothing trimmed from the turn


def test_multi_turn_thread_stays_valid():
    script = [call(0, "get_portfolio"), AIMessage(content="Your total is shown above (as of 2026-11-30)."),
              *[call(i, "analyze_portfolio", "analyze_portfolio") for i in (1, 2)], AIMessage(content="FXAIX and VTI overlap most (as of 2026-11-30)."),
              AIMessage(content="You asked about overlap.")]
    m = StrictModel(script=script, seen=[])
    g = build_graph(InMemorySaver(), InMemoryStore(), llm=m)
    for q in ("What is my portfolio worth if I compare it?", "Which funds overlap the most?", "What did I ask?"):
        assert run_turn(g, q, "thread-h2", "user-h2")["status"] == "ok"
    contents = [getattr(x, "content", "") for x in m.seen[-1]]  # thread: 4 + 8 + 1 = 13 messages; budget 12
    assert "Which funds overlap the most?" in contents and "What is my portfolio worth if I compare it?" not in contents


def test_unexpected_error_returns_a_friendly_answer_not_a_server_error():
    m = StrictModel(script=[RuntimeError("Error code: 400 - No tool call found for function call output")], seen=[])
    g = build_graph(InMemorySaver(), InMemoryStore(), llm=m)
    r = run_turn(g, "Which ten SCHD issuers had the highest weights?", "thread-h3", "user-h3")
    assert r["status"] == "error" and "something went wrong" in r["answer"]
    assert "400" not in r["answer"] and "Internal Server Error" not in r["answer"]
