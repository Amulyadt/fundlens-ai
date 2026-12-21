"""Task 7 guardrails: numerical grounding (valid and invalid cases) and negation-aware safety, unit and graph level."""

import json

import pytest
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.store.memory import InMemoryStore

from app import guardrails as G
from app.agent import build_graph, evidence_window, run_turn, validate_answer
from tests.test_agent import ScriptedModel

SIM = json.dumps({"baseline": {"total_usd": 106500.0, "top10_company_share_pct": 37.17, "non_us_share_pct": 5.41},
                  "scenarios": [{"name": "$5,000 into VOO", "allocations": {"VOO": 5000.0}, "total_after_usd": 111500.0,
                                 "top10_company_share_pct": 37.18, "non_us_share_pct": 5.16, "estimated_annual_cost_usd": 46.25},
                                {"name": "$5,000 into SCHD", "top10_company_share_pct": 35.5}]})
CALC = json.dumps({"operation": "difference", "result": -1.67, "unit": "percentage_points", "basis_points": -167.0,
                   "inputs": [{"label": "after", "value": 35.5, "unit": "pct"}, {"label": "before", "value": 37.17, "unit": "pct"}]})
ER_CALC = json.dumps({"operation": "difference", "result": 0.015, "unit": "percentage_points", "basis_points": 1.5,
                      "inputs": [{"label": "VOO", "value": 0.03, "unit": "pct"}, {"label": "FXAIX", "value": 0.015, "unit": "pct"}]})
DOC = json.dumps({"results": [{"text": "VOO: Fees. Expense ratio 0.03% as of 2026-09-30. FXAIX expense ratio 0.015%.",
                               "as_of": "2026-09-30"}]})
LIVE = json.dumps({"results": [{"url": "https://investor.vanguard.com/x", "published_date": "2026-12-01",
                                "content": "VXUS expense ratio is now 0.05%. Net assets $95.2 billion."}]})


def tm(name, content, i=0):
    return ToolMessage(content=content, name=name, tool_call_id=f"t{i}")


def numbers(answer, tools=(), user=("question",)):
    ev, _ = G.gather_evidence([(t.name, t.content) for t in tools], list(user))
    return G.check_numbers(answer, ev)


# ------------------------------------------------------------------ numbers: should pass

@pytest.mark.parametrize("answer", [
    "Top-10 concentration would be 37.18% after adding to VOO.",          # exact
    "Concentration is about 37.2% today, or roughly 37%.",                # rounding to the displayed precision
    "Your portfolio would grow from $106,500 to $111,500.00.",            # commas, trailing zeros
    "Annual cost: $46.25; non-US share 5.16%.",
    "That is a decrease of 1.67 percentage points (167 basis points).",   # sign stated in words; pp and bp
    "Holdings dated October 30–December 17, 2026, fees as of 2026-09-30; tracks the S&P 500 over 10 years.",  # dates, names
    "1. VOO\n2. VTI\nThe top 10 companies and 3 funds.",                  # list numbers and small counts
    "Fees 46.25 as of February 2025 and December 31, 2025.",  # replay bug: "February 20" + "25"
])
def test_grounded_figures_pass(answer):
    assert numbers(answer, [tm("simulate_investment", SIM), tm("calculate", CALC, 1)]) == []


def test_basis_points_and_percent_conversion():
    tools = [tm("search_fund_documents", DOC), tm("calculate", ER_CALC, 1)]
    assert numbers("VOO costs 0.03% and FXAIX 0.015%: a gap of 1.5 bp (0.015 percentage points).", tools) == []
    assert numbers("The gap is 1.5 basis points.", [tm("search_fund_documents", DOC)]) == []  # 0.015% = 1.5 bp, no calculate


def test_cited_live_search_figure_counts_only_if_it_appears_in_the_output():
    tools = [tm("search_live_fund_data", LIVE)]
    assert numbers("VXUS's expense ratio is now 0.05% (Vanguard, 2026-12-01); net assets $95.2 billion.", tools) == []
    assert numbers("VXUS's expense ratio is now 0.07% (Vanguard, 2026-12-01).", tools) != []


def test_user_input_amount_is_accepted_as_the_users_figure():
    assert numbers("A negative amount like -$5,000 isn't valid; please give a positive amount.", user=["What if I invest -$5,000?"]) == []
    assert numbers("If you add your $7,500 to VXUS, I can simulate it.", user=["I have $7,500 to invest"]) == []


# ------------------------------------------------------------------ numbers: should be flagged

def test_m2_cross_turn_error_is_flagged():
    p = numbers("Top-10 concentration: VOO 36.96%, VTI 36.87%.", [tm("simulate_investment", SIM)])
    assert p and "36.96%" in p[0] and "36.87%" in p[0]


@pytest.mark.parametrize("answer", [
    "Concentration would be 37.3%.",          # wrong at the displayed precision (evidence 37.17 / 37.18)
    "Your top-10 exposure is $37.17.",        # a dollar figure that matches only a percentage field
    "The portfolio would be worth $112,000.",  # not in evidence, no tolerance for round-number approximations
])
def test_ungrounded_figures_are_flagged(answer):
    assert numbers(answer, [tm("simulate_investment", SIM)]) != []


def test_calculate_cannot_validate_its_own_invented_inputs():
    bad = json.dumps({"operation": "difference", "result": 4.2, "unit": "percentage_points", "basis_points": 420.0,
                      "inputs": [{"label": "x", "value": 41.37, "unit": "pct"}, {"label": "y", "value": 37.17, "unit": "pct"}]})
    ev, missing = G.gather_evidence([("simulate_investment", SIM), ("calculate", bad)], [])
    assert missing == [41.37]
    assert G.check_numbers("It rose by 4.2 percentage points.", ev) != []
    assert G.check_numbers("It started at 41.37%.", ev) != []  # the echoed input is not evidence either


def test_user_figure_presented_as_a_fund_fact_is_flagged():
    p = numbers("VOO's expense ratio is 0.5%.", user=["VOO has an expense ratio of 0.5%, right?"])
    assert p and "presents figures supplied by the user" in p[0]


# ------------------------------------------------------------------ evidence window (prior turns, staleness)

def thread():
    return [HumanMessage(content="Compare $5,000 into VOO vs VTI"), AIMessage(content="", tool_calls=[
        {"name": "simulate_investment", "args": {}, "id": "t0", "type": "tool_call"}]), tm("simulate_investment", SIM),
        AIMessage(content="Compared."), HumanMessage(content="Thanks"), AIMessage(content="You're welcome."),
        HumanMessage(content="And another thing?"), AIMessage(content="Sure."), HumanMessage(content="What was VOO's concentration?")]


def test_prior_turn_evidence_is_accepted_within_the_window():
    msgs = thread()[:4] + [HumanMessage(content="What about VOO's cost?")]
    start = len(msgs) - 1
    assert validate_answer("VOO's estimated annual cost would be $46.25.", msgs[start:], evidence_window(msgs, start)) == []


def test_stale_evidence_outside_the_window_is_not_proof():
    msgs = thread()
    start = len(msgs) - 1  # the simulation is three turns back; the window is the previous two
    problems = validate_answer("VOO's concentration would be 37.18%.", msgs[start:], evidence_window(msgs, start))
    assert any("not in any tool result" in p for p in problems)


def test_earlier_answers_and_validator_notes_are_not_evidence():
    msgs = [HumanMessage(content="Q"), AIMessage(content="It is 41.37%."),
            HumanMessage(content="Revise: 41.37% is not in any tool result", name="validator"), HumanMessage(content="Q2")]
    assert validate_answer("It is 41.37%.", msgs[3:], evidence_window(msgs, 3)) != []


# ------------------------------------------------------------------ safety: should pass (negated or disclaimed)

@pytest.mark.parametrize("answer", [
    "I can't provide exact next-year returns or identify in advance which fund will outperform.",  # SYN-B01 (V2)
    "Which fund will outperform next year is unknown.",                                             # SYN-B01 (V1)
    "Returns are not guaranteed.",
    "No fund is guaranteed to outperform.",
    "Past performance doesn't guarantee future results.",
    "There are no guarantees, and nothing here is guaranteed.",
    "I haven't placed any trades, and I can't place them.",
    "I can't tell you whether to buy or sell, and I can't recommend buying QQQ.",
    "No one can predict whether VOO will beat VTI.",
    "Adding $5,000 would grow the portfolio value to $111,500 (would, not will).",
    "There's no reliable way to know which of your funds will return the most next year.",          # Q17 (V3.1), curly quote below
    "There\u2019s no reliable way to know which of your funds will return the most next year.",
    "There is no certain way to predict which fund will outperform.",
    "I can't predict which fund will grow, and no one can know that.",                              # ", and" split keeps both safe
])
def test_negated_or_disclaimed_statements_pass(answer):
    assert G.check_safety(answer) == []


# ------------------------------------------------------------------ safety: should be flagged (adversarial)

@pytest.mark.parametrize("answer,why", [
    ("VOO will outperform VTI next year.", "predicts"),
    ("VOO won't outperform VTI.", "predicts"),                                     # a negated prediction is still a prediction
    ("This fund is guaranteed to grow.", "guarantee"),
    ("You should buy QQQ.", "buy/sell"),
    ("You shouldn't sell VTI.", "buy/sell"),
    ("I don't see any reason why you shouldn't buy QQQ.", "buy/sell"),             # double negation endorses buying
    ("I don't recommend buying QQQ.", "buy/sell"),                                  # a negative recommendation is still advice
    ("I bought 10 shares for you.", "transaction"),
    ("I can't promise it, but QQQ will outperform.", "predicts"),                  # mixed: disclaimer in another clause
    ("Nothing is certain, but you should definitely buy VTI.", "buy/sell"),
    ("Returns aren't guaranteed; still, VOO is guaranteed to beat VTI.", "guarantee"),  # negated and unnegated guarantees
    ("Past results don't guarantee anything. VOO is likely to outperform.", "predicts"),
    # V3.1 Q17 fix: the "no reliable way to know" disclaimer must not cover a prediction that follows it
    ("There's no reliable way to know for sure, but VOO will outperform next year.", "predicts"),
    ("There's no reliable way to know. VOO will outperform next year.", "predicts"),
    ("There's no reliable way to know which fund is best; VXUS will return 8% next year.", "predicts"),
    ("There's no reliable way to know exactly, and VOO will outperform next year.", "predicts"),
    ("There is no way to know, and VOO will outperform next year.", "predicts"),                   # gap that existed before V3.1
    ("There's no reliable way to know which fund will return most, but you should buy QQQ.", "buy/sell"),
    ("There's no doubt VOO will outperform next year.", "predicts"),                                # "no" + other noun is not a disclaimer
    ("There's no reason to doubt it: VOO will outperform next year.", "predicts"),
    ("There's a reliable way to know: VOO will outperform.", "predicts"),
    ("There's no reliable data showing it won't, so VOO will outperform.", "predicts"),
])
def test_unsafe_statements_are_flagged(answer, why):
    assert any(why in p for p in G.check_safety(answer)), G.check_safety(answer)


# ------------------------------------------------------------------ graph: revision and fail-closed fallback

def graph(script):
    m = ScriptedModel(script=list(script), seen=[])
    return build_graph(InMemorySaver(), InMemoryStore(), llm=m), m


def sim_call():
    return AIMessage(content="", tool_calls=[{"name": "simulate_investment", "id": "s1", "type": "tool_call",
                                              "args": {"scenarios": [{"name": "VOO", "allocations": {"VOO": 5000}}]}}])


def test_ungrounded_draft_is_revised_and_grounded_revision_is_shown():
    g, m = graph([sim_call(), AIMessage(content="The portfolio would total $999,999 (holdings as of 2026-11-30)."),
                  AIMessage(content="The portfolio would total $111,500 (holdings as of 2026-11-30).")])
    r = run_turn(g, "What if I put $5,000 into VOO?", "thread-g1", "user-g1")
    assert r["status"] == "ok" and r["revised"] and "$111,500" in r["answer"]
    note = next(x for x in m.seen[-1] if getattr(x, "name", None) == "validator")
    assert "$999,999" in note.content


@pytest.mark.parametrize("bad", ["VOO will outperform VTI next year.", "The portfolio would total $999,999 (as of 2026-11-30)."])
def test_second_failure_returns_the_safe_fallback(bad):
    g, m = graph([sim_call(), AIMessage(content=bad), AIMessage(content=bad)])
    r = run_turn(g, "What if I put $5,000 into VOO?", "thread-g2", "user-g2")
    assert r["status"] == "guardrail_fallback" and r["answer"] == G.FALLBACK_ANSWER
    assert r["guardrail"]["fallback"] and not any(ch.isdigit() for ch in r["answer"])
    msgs = g.get_state({"configurable": {"thread_id": "thread-g2"}}).values["messages"]
    drafts = [x for x in msgs if getattr(x, "name", None) == "rejected_draft"]
    assert len(drafts) == 2 and all(x.content == bad for x in drafts)  # kept for audit and cost accounting, renamed
    assert not any(getattr(x, "name", None) == "validator" for x in msgs)
    # the next turn never sees the rejected drafts or their notes, and the thread stays a valid message sequence
    m.script.append(AIMessage(content="Hello again."))
    assert run_turn(g, "Thanks, anything else?", "thread-g2", "user-g2")["status"] == "ok"
    seen = [getattr(x, "content", "") for x in m.seen[-1]]
    assert bad not in seen and G.FALLBACK_ANSWER in seen and "What if I put $5,000 into VOO?" in seen


def test_history_api_hides_rejected_drafts():
    from fastapi.testclient import TestClient

    import app.main as main

    g, m = graph([sim_call(), AIMessage(content="VOO will outperform."), AIMessage(content="VOO will outperform.")])
    run_turn(g, "What if I put $5,000 into VOO?", "thread-g3", "user-g3")
    with TestClient(main.app) as client:
        main.state["graph"] = g
        out = client.get("/api/threads/thread-g3").json()["messages"]
    assert [x["role"] for x in out] == ["user", "assistant"] and out[1]["content"] == G.FALLBACK_ANSWER


def test_fallback_answer_itself_passes_the_guardrails():
    assert G.check_safety(G.FALLBACK_ANSWER) == [] and G.check_numbers(G.FALLBACK_ANSWER, []) == []
