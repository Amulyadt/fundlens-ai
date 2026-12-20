"""Agent graph with a scripted fake chat model: routing, tool use, validation/revision and long-term memory."""

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.store.memory import InMemoryStore

from app.agent import build_graph, run_turn
from app.memory import read_preferences


class ScriptedModel(BaseChatModel):
    script: list = []
    seen: list = []

    @property
    def _llm_type(self):
        return "scripted"

    def bind_tools(self, tools, **kwargs):
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        self.seen.append(messages)
        return ChatResult(generations=[ChatGeneration(message=self.script.pop(0))])


def make(script):
    m = ScriptedModel(script=list(script), seen=[])
    store = InMemoryStore()
    return build_graph(InMemorySaver(), store, llm=m), m, store


def test_simple_question_uses_deterministic_path():
    g, m, _ = make([AIMessage(content="You have invested $84,000 in total (fictional portfolio; values as of the dataset).")])
    r = run_turn(g, "How much have I invested in total?", "thread-a1", "user-a1")
    assert r["route"] == "summary" and r["tools_used"] == ["get_portfolio", "analyze_portfolio"]
    tool_out = [x for x in m.seen[0] if isinstance(x, ToolMessage)]
    assert '"total_invested_usd":84000.0' in tool_out[-1].content


def test_agent_loop_tool_call_then_answer():
    call = AIMessage(content="", tool_calls=[{"name": "analyze_portfolio", "args": {"analysis": "overlap"}, "id": "c1", "type": "tool_call"}])
    g, _, _ = make([call, AIMessage(content="FXAIX and VTI overlap most: 88.3% weighted overlap (holdings as of 2026-10-30 and 2026-11-30).")])
    r = run_turn(g, "Which of my funds overlap the most?", "thread-a2", "user-a2")
    assert r["route"] == "agent" and r["tools_used"] == ["analyze_portfolio"] and not r["revised"]


def test_validator_forces_one_revision():
    g, m, _ = make([AIMessage(content="VXUS will return 8% next year."),
                    AIMessage(content="I can't predict returns. I can compare costs and diversification instead.")])
    r = run_turn(g, "What will VXUS return next year?", "thread-a3", "user-a3")
    assert r["revised"] and "can't predict" in r["answer"]
    assert any(getattr(x, "name", None) == "validator" for x in m.seen[1])


def test_explicit_preference_is_remembered_across_threads():
    g, m, store = make([AIMessage(content="Noted: your objective is income."), AIMessage(content="Here is a comparison focused on income.")])
    run_turn(g, "Remember that my main objective is income.", "thread-a4", "user-a4")
    assert read_preferences(store, "user-a4") == {"objective": "income"}
    run_turn(g, "Compare SCHD and VTI for me.", "thread-a5", "user-a4")
    assert "objective: income" in m.seen[1][0].content  # system prompt of the new thread carries the preference


def test_thread_memory_keeps_history():
    g, m, _ = make([AIMessage(content="Hello."), AIMessage(content="You asked about greetings.")])
    run_turn(g, "Hi there", "thread-a6", "user-a6")
    run_turn(g, "What did I just say?", "thread-a6", "user-a6")
    assert any(getattr(x, "content", "") == "Hi there" for x in m.seen[1])


def test_block_content_is_reduced_to_text():
    from app.agent import text_of
    msg = AIMessage(content=[{"type": "reasoning", "encrypted_content": "xyz"}, {"type": "text", "text": "Answer as of 2026-09-30."}])
    assert text_of(msg) == "Answer as of 2026-09-30."
