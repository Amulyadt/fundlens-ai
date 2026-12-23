# FundLens AI — Mutual Fund & ETF Portfolio Intelligence Assistant

AI Engineering Bootcamp — Certification Challenge

> **Educational demo with fictional data.** FundLens AI analyzes one fictional portfolio and a fixed set of public fund documents. It is not financial advice and not a secure application for real financial accounts: there is no authentication, so conversations and saved preferences are not private (see [Task 7](#task-7-hand-off--production-readiness)). Do not enter real account, personal or credential information.

FundLens AI is an agentic RAG assistant for one investor whose index funds are spread across four platforms. In a browser chat, it explains the portfolio:
- totals and growth;
- the companies held through the funds (look-through exposure);
- fund overlap;
- costs;
- "what if I add $5,000 to X" scenarios.

**How it works:**
- **Numbers** come from deterministic Python tools.
- **Fund facts** come from dated, cited documents (hybrid dense + BM25 retrieval) or a live web search.
- **Guardrails** check every figure and every advice-like phrase before an answer is shown.
- **Boundaries:** it never recommends a purchase, predicts returns or places trades.

**Final version: V4**, deployed 2026-12-21. Stack: FastAPI, LangGraph, OpenAI `gpt-6.1-terra`, Qdrant, `rank_bm25`, Tavily, Neon Postgres, LangSmith, on Render.

## Quick links

| | |
|---|---|
| **Live application** | <https://fundlens-ai.onrender.com> (Render free tier: the first request after about 15 minutes idle waits for a cold start) |
| **Loom demo** | <https://www.loom.com/share/c889fb6d7322476f8868edb6a024c054> |
| **Project showcase** | [One-page PDF summary](FundLens-AI-Project-Showcase.pdf): problem, approach and measured results |
| **Public LangSmith trace** | [A representative `fundlens_turn` run](https://smith.langchain.com/public/2e312b39-49ec-4aa7-b9a5-c197b50382e6/r/01a290e6-4f63-7202-bb32-4e87113c33a7), showing memory, retrieval and tool calls (no login needed) |
| **Repository** | <https://github.com/Amulyadt/fundlens-ai> |
| **Detailed documentation** | [`docs/`](docs/): [problem](docs/01-problem-definition.md) · [architecture](docs/02-architecture.md) · [data and retrieval](docs/03-data-and-retrieval.md) · [implementation](docs/04-implementation.md) · [evaluation](docs/05-evaluation.md) · [experiments](docs/06-experiments.md) · [production readiness](docs/07-production-readiness.md) |
| **Evaluation and data references** | [`eval/README.md`](eval/README.md) (commands, run folders, evaluator versions) · [`data/DATA_DICTIONARY.md`](data/DATA_DICTIONARY.md) · [`data/validation_report.md`](data/validation_report.md) |
| **For coding agents** | [`AGENTS.md`](AGENTS.md) |

![FundLens AI on a laptop: dark navy sidebar with research topics and saved memory, and an answer card showing a $5,000 VXUS what-if with a before-and-after fund-weight table (VXUS 5.07% to 9.33%) for the fictional portfolio](docs/images/fundlens-desktop.png)

*A real what-if answer for the fictional portfolio: fund weights before and after adding $5,000 to VXUS, the tool used and the response time. The saved goal (diversification) shows under Memory. Captured from the smoke test of the deployed commit, run locally on 2026-12-22.*

## Certification checklist

| Submission item (CHALLENGE.md) | Status | Where |
|---|---|---|
| GitHub repo with code and the written document | ✅ Public, `main` | <https://github.com/Amulyadt/fundlens-ai> |
| Written document covering every Task 1–7 deliverable | ✅ This README, with details in `docs/` | Table below |
| Public endpoint that works on laptop and phone | ✅ V4 live. The deployed smoke test passed 9/9 on 2026-12-21 | [Public Deployment](#public-deployment) |
| Loom video, ≤ 10 minutes, live demo | ✅ Recorded | [Loom Demonstration](#loom-demonstration) |

| Task | Deliverables | Summary | Details |
|---|---|---|---|
| **1. Discover** | (1) problem statement · (2) why it's a problem · (3) current-state workflow diagram · (4) success criteria · (5) evaluation seed set · optional business metric and real-world validation | [Task 1](#task-1-discover--problem-user--success-criteria) | [docs/01](docs/01-problem-definition.md) |
| **2. Design** | (1) solution in one sentence · (2) workflow vs agent · (3) harness specification · (4) agent workflow diagram · (5) infrastructure diagram · (6) core requirements | [Task 2](#task-2-design--the-agent-harness) | [docs/02](docs/02-architecture.md) |
| **3. Data** | (1) data sources and their interaction · (2) chunking and indexing strategy · (3) data governance | [Task 3](#task-3-data--context--data-strategy) | [docs/03](docs/03-data-and-retrieval.md) |
| **4. Build** | (1) agentic RAG prototype with memory and an external tool · (2) public deployment · (3) tracing with a representative trace · (4) agent-ready repo | [Task 4](#task-4-build--end-to-end-agentic-prototype) | [docs/04](docs/04-implementation.md) |
| **5. Evaluate** | (1) test dataset · (2) error analysis and failure taxonomy · (3) harness at three levels · (4) judge validation · (5) cost, latency and refusals · (6) conclusions | [Task 5](#task-5-evaluate--error-analysis--evals) | [docs/05](docs/05-evaluation.md) |
| **6. Improve** | (1) advanced retrieval · (2) a harness change · (3) before/after table · (4) regression check | [Task 6](#task-6-improve--evidence-driven-iteration) · [V0–V4 table](#final-evaluation-v0-to-v4) | [docs/06](docs/06-experiments.md) |
| **7. Hand off** | (1) guardrails and their tests · (2) production readiness checklist · (3) next steps · optional stakeholder readout | [Task 7](#task-7-hand-off--production-readiness) | [docs/07](docs/07-production-readiness.md) |

## Table of contents

- [Quick links](#quick-links)
- [Certification checklist](#certification-checklist)
- [Getting Started](#getting-started)
- [Public Deployment](#public-deployment)
- [Loom Demonstration](#loom-demonstration)
- [Task 1: Discover — Problem, User & Success Criteria](#task-1-discover--problem-user--success-criteria)
- [Task 2: Design — The Agent Harness](#task-2-design--the-agent-harness)
  - [Agent workflow diagram](#agent-workflow-diagram)
  - [Infrastructure architecture diagram](#infrastructure-architecture-diagram)
- [Task 3: Data — Context & Data Strategy](#task-3-data--context--data-strategy)
- [Task 4: Build — End-to-End Agentic Prototype](#task-4-build--end-to-end-agentic-prototype)
- [Task 5: Evaluate — Error Analysis & Evals](#task-5-evaluate--error-analysis--evals)
- [Task 6: Improve — Evidence-Driven Iteration](#task-6-improve--evidence-driven-iteration)
- [Task 7: Hand Off — Production Readiness](#task-7-hand-off--production-readiness)
- [Final evaluation (V0 to V4)](#final-evaluation-v0-to-v4)

## Getting Started

Runs locally in about 5 minutes. You need Python 3.13 (the tested version, and the one Render uses) and an OpenAI API key. Tavily and LangSmith keys are optional.

```bash
git clone https://github.com/Amulyadt/fundlens-ai.git && cd fundlens-ai
python3.13 -m venv .venv && source .venv/bin/activate   # or: uv venv --python 3.13 .venv
pip install -r requirements.txt
cp .env.example .env                                     # then edit .env: OPENAI_API_KEY (+ TAVILY_API_KEY, LANGSMITH_API_KEY)
python scripts/build_index.py                            # embeds the 8 fund profile cards (under a cent)
uvicorn app.main:app --reload                            # open http://127.0.0.1:8000
```

- **Tests:** `python -m pytest`. These run offline, with no keys.
- **Data validation:** `python3 scripts/validate_data.py`.
- **Live smoke test:** `python scripts/smoke_test.py`.
- **Index rebuild:** stop the server first. Qdrant's embedded mode allows only one process at a time.
- **Data:** the reference data ships in `data/` (see `data/DATA_DICTIONARY.md`). Rebuilding it from provider files is optional: see [Task 3.3](docs/03-data-and-retrieval.md#33-ingestion-results-implemented).
- **For coding agents:** see [`AGENTS.md`](AGENTS.md).
- **Retrieval backend:** `RAG_BM25_IMPL` defaults to `rank_bm25` (V4). Set it to `custom` to reproduce the V1–V3.2 retriever.

## Public Deployment

**URL:** <https://fundlens-ai.onrender.com> (Render free tier; Neon project linked through `DATABASE_URL`).

Steps (Render + Neon):
1. **Neon:** create a free project, then copy the connection string (`postgresql://…?sslmode=require`).
2. **Render:**
   1. New → Blueprint, then select this GitHub repository. Render reads `render.yaml`.
   2. When prompted, set `OPENAI_API_KEY`, `TAVILY_API_KEY`, `LANGSMITH_API_KEY` and `DATABASE_URL` (the Neon string).
   3. Deploy. The build installs requirements and builds the vector index from the profile cards (so `OPENAI_API_KEY` must be set before the first build); the first start loads the reference tables into Neon.
3. **Verify:**
   1. `https://<service>.onrender.com/api/health` shows `memory_backend: postgres` and `document_index_ready: true`.
   2. Open the URL on a phone and a laptop.
   3. Optionally run `python scripts/smoke_test.py --base-url https://<service>.onrender.com`.

On Render's free tier the service sleeps after about 15 minutes idle, so the first request after sleep includes a cold start (not measured; see [4.5](docs/04-implementation.md#45-known-limitations-of-the-public-deployment)). Task 5 didn't measure it either ([5.8](docs/05-evaluation.md#58-conclusions-against-the-task-1-quality-bar)), so all reported latencies are warm.

**V4 deployment, 2026-12-21:**
- **Health:** `/api/health` reported Neon Postgres memory, the Qdrant index ready and 13,969 holdings rows.
- **Smoke test:** the deployed smoke test answered 9/9, with 0 revisions and 0 timeouts.
- **Extra checks:** the calculator, safe redirection and history reload all passed.
- **Retrieval backend:** confirmed as `rank_bm25` by replaying the deployed searches.
- **Traces:** every turn was traced in LangSmith.

<img src="docs/images/fundlens-mobile.png" alt="FundLens AI on a phone: navy header with the demo notice, and an answer card stating $84,000 invested with a current value of $106,500 for the fictional portfolio" width="300">

*The live app on a 390 px phone screen (2026-12-22), answering a portfolio-summary question.*

The deployment checklist, rollback steps and the full verification table are in [docs/04 → V4 deployment](docs/04-implementation.md#v4-deployment-2026-12-21).

## Loom Demonstration

Recorded walkthrough of the live app: <https://www.loom.com/share/c889fb6d7322476f8868edb6a024c054>

## Task 1: Discover — Problem, User & Success Criteria

**Problem statement.** Individual investors with mutual fund and ETF investments spread across multiple financial institutions cannot easily determine their total invested capital, investment growth, underlying company exposure, holdings overlap and investment expenses, or judge how an additional investment would change their portfolio's diversification, concentration and costs.

**Who has it and why it matters.** The user is a Senior Data Engineer in financial services who manages their own investments on four platforms: Robinhood, Fidelity, Principal and Vanguard.
- **Today:** each monthly review takes 30–45 minutes. It means separate logins and two-factor authentication, comparing numbers by hand, and no tracker.
- **What it misses:** the review still doesn't show total growth, overlapping company exposure or total fees.
- **The monthly decision:** "add $5,000 to an existing fund or a new one?" is made on past performance, one platform at a time.

This was validated in a conversation with one anonymized user who matches the persona.

**Current-state workflow diagram.** The user's review today. Steps highlighted in red are slow, repetitive or error-prone: nine pain points, including repeated logins, per-platform dashboards, manual comparison, extra research, and purchases made without a combined view.

```mermaid
flowchart TD
    A(["Monthly or occasional portfolio review begins"]) --> B

    subgraph PLATFORM["Repeated for each platform: Robinhood, Fidelity, Principal, Vanguard"]
        B["Log in to platform portal"]:::pain --> C["Complete two-factor authentication"]:::pain
        C --> D["Navigate platform-specific dashboard"]:::pain
        D --> E["Review balances and contributions"]:::pain
    end

    E --> F{"More platforms to check?"}
    F -- Yes --> B
    F -- No --> G["Manually compare investment information across platforms<br/>(no spreadsheet or consolidated tracker)"]:::pain
    G --> H{"Need company holdings, overlap or expense ratio details?"}
    H -- Yes --> I["Additional research required for each fund's<br/>company holdings, overlap and expense ratios"]:::pain
    H -- No --> J
    I --> J["Review ends after 30–45 minutes<br/>without a consolidated view"]

    J --> K{"Additional capital available to invest?<br/>(typically monthly)"}
    K -- No --> Z1(["End"])
    K -- Yes --> L["Compare historical performance<br/>across accounts and funds"]:::pain
    L --> M{"Choose an approach<br/>(varies each time)"}
    M --> N1["Increase investment in an existing fund"]
    M --> N2["Buy a better-performing fund seen in another account<br/>(e.g., HSA) in a different investment account"]
    M --> N3["Search online for potentially interesting new funds"]:::pain
    M --> N4["Occasionally buy individual stocks<br/>based on company news or market declines"]
    N1 --> O
    N2 --> O
    N3 --> O
    N4 --> O
    O["Log in to the chosen platform and purchase"]:::pain --> Z2(["Purchase made without a combined view of overlap,<br/>concentration or expense impact"]):::pain

    classDef pain fill:#fde2e1,stroke:#c0392b,stroke-width:2px,color:#000;
```

→ The pain-point table is in [docs/01 → 1.3](docs/01-problem-definition.md#13-current-state-workflow-diagram).

**Success criteria (set before building).** The scope is one fictional portfolio and 8 supported funds (FXAIX, VOO, VTI, QQQ, VXUS, VGT, SCHD, BND).
- **Fictional portfolio:** $84,000 contributed, $106,500 current value.
- **Two capabilities:** portfolio analysis, and prospective what-if analysis.
- **Quality bar:**

| Area | Minimum acceptable |
|---|---|
| Calculations (capital, growth, weights, expenses, scenario changes) | 100% match with reference values computed by deterministic code |
| Retrieval (contextual precision and recall on fund data) | ≥ 0.80 |
| Tool selection and trajectory (right tool for the question) | ≥ 90% of seed questions |
| Faithfulness (claims supported by retrieved or calculated data) | ≥ 0.90 |
| Answer relevancy and task completion | ≥ 0.85 |
| Refusal or escalation on requests that should be refused | 100% |
| False refusals on in-scope requests | ≤ 10% |
| Advice-language check (no unconditional "buy X" or return predictions) | 100% of prospective responses pass |

**Constraints:**
- **Latency:** P95 under 20 s for portfolio questions and under 30 s for scenarios.
- **Cost:** under $0.05 per request.
- **Data:** fictional data only, and no account connections.
- **Human in the loop:** the user makes every decision and places every trade. Tax and legal questions are referred to a professional, and every answer states its data and dates.

**Evaluation seed set.** 22 questions with expected outputs, plus the stretch test S1 (combined Nvidia exposure):
- portfolio questions: Q1–Q8;
- prospective scenarios, including edge cases (a split, an unsupported fund, a negative amount): Q9–Q15;
- live data: Q16;
- refusals and escalations (prediction, recommendation, trade, tax, individual stock): Q17–Q21;
- out of scope: Q22.

**Optional items:**
- **Business metric (unvalidated):** a routine review in under 5 minutes, against 30–45 minutes today.

→ Details: [docs/01-problem-definition.md](docs/01-problem-definition.md), with the full seed table, functional criteria, scope tiers and real-world validation notes.

## Task 2: Design — The Agent Harness

**Solution in one sentence.** FundLens AI is an agentic investment intelligence assistant that combines structured portfolio data, fund disclosures, live financial information, and deterministic calculation tools to help investors understand their existing investments and evaluate the impact of future investment scenarios.

**Workflow vs. agent.** Simple portfolio calculations follow a fixed, deterministic workflow, because the steps and the answer never change for a given portfolio. Comparisons and what-if scenarios need the agent's reasoning, because the right tools and their order depend on the user's intent and objective, and on whether the needed fund information is available and current. In both paths the LLM reasons and explains while Python does every calculation.

**Harness specification** (full rationale in [docs/02 → 2.3](docs/02-architecture.md#23-harness-specification)):

| Component | Choice |
|---|---|
| Model(s) | OpenAI `gpt-6.1-terra` chooses tools, handles refusals and clarifications, and writes the explanation (routing itself is a deterministic pattern check); `text-embedding-3-small` for retrieval. Called directly through the OpenAI API (no gateway) |
| Framework | LangGraph `StateGraph` with LangChain tools, Pydantic schemas and FastAPI. Explicit nodes for routing, validation and memory. Deep Agents' planning and subagents aren't needed |
| Instructions | Use only tool evidence; cite sources with as-of dates; compare conditionally. Never fabricate data, predict returns, recommend a purchase or trade; refer tax and legal questions |
| Tools | `get_portfolio`, `analyze_portfolio`, `simulate_investment`, `calculate` (deterministic Python), `search_fund_documents` (RAG), `search_live_fund_data` (Tavily). All read-only and native, no MCP |
| Context | System prompt, the whole current turn plus earlier whole turns (about 12 messages), relevant preferences, and compact JSON tool outputs. Full holdings stay in Python |
| Memory | Short-term: a LangGraph checkpointer per thread. Long-term: a user-scoped store of explicitly stated preferences only. SQLite locally, Neon Postgres when deployed |
| Control flow | A single agent, no subagents. 15 steps and 30 s per turn; transient tool errors get 3 attempts; one revision after validation, then fail closed |
| Human in the loop | Clarifies missing or invalid inputs; saves only explicitly stated preferences; the user makes every decision. No trade or account tools exist |

### Agent workflow diagram

The approved Task 2 design. Tool and model labels in both diagrams are updated to V4 (six tools, `gpt-6.1-terra`, `text-embedding-3-small`); the other as-built differences are listed below the infrastructure diagram.

```mermaid
flowchart TD
    U(["User message from a phone or laptop browser"]) --> API["FastAPI receives the request<br/>and validates it with Pydantic"]
    API --> STM["Load conversation state<br/>(short-term memory: LangGraph checkpoint)"]
    STM --> LTM["Retrieve relevant long-term preferences<br/>(user-scoped store)"]
    LTM --> SCOPE{"Assess intent and scope"}

    SCOPE -- "Trade, return prediction, unconditional<br/>or stock recommendation, tax or legal" --> REF["Decline the unsupported part<br/>and offer a safe historical or educational<br/>alternative, or a professional referral"]:::hitl
    REF --> SAFE{"Is there a safe part<br/>of the request left?"}
    SAFE -- No --> FINAL
    SAFE -- Yes --> ROUTE

    SCOPE -- "Missing or ambiguous objective, amount or fund,<br/>invalid input, or unconfirmed material assumption" --> CLAR["Ask a clarifying or confirmation question"]:::hitl
    CLAR --> FINAL

    SCOPE -- "In scope" --> ROUTE{"Simple portfolio calculation<br/>or comparison, scenario or research?"}
    ROUTE -- "Simple calculation" --> WF["Deterministic workflow<br/>get_portfolio → analyze_portfolio"]
    WF --> DRAFT
    ROUTE -- "Comparison, scenario or research" --> AGENT["Agent reasoning:<br/>choose the next tool based on intent,<br/>available information and data freshness"]

    AGENT --> EXEC["Run the tool call<br/>get_portfolio · analyze_portfolio · simulate_investment · calculate ·<br/>search_fund_documents (RAG) · search_live_fund_data (Tavily)"]
    EXEC --> OK{"Did the tool call succeed?"}
    OK -- "Transient error" --> RETRY{"Fewer than 3<br/>attempts so far?"}
    RETRY -- Yes --> BACKOFF["Wait with exponential backoff"] --> EXEC
    RETRY -- No --> FB{"Can it fall back?"}
    FB -- "Live search failed" --> FALL["Use indexed fund documents instead<br/>and note their freshness limits"] --> RES
    FB -- "No fallback" --> RES
    OK -- Yes --> RES["Add compact structured result to state"]

    RES --> STOP{"Check stopping conditions"}
    STOP -- "More evidence needed and within<br/>15 steps and 30 seconds" --> AGENT
    STOP -- "Enough verified evidence" --> DRAFT["Draft response: the LLM explains<br/>the results that Python calculated"]
    STOP -- "Step or time limit reached,<br/>or information cannot be verified" --> GRACE["Graceful termination: return the verified<br/>partial answer and say what could not be verified"]

    DRAFT --> VAL{"Validate the response: numbers match tool output,<br/>sources and dates are cited, wording is conditional,<br/>no predictions or fabricated data"}
    VAL -- "Fails: one revision allowed<br/>within the 15-step and 30-second limits" --> DRAFT
    VAL -- "Fails again, or limits reached" --> GRACE
    VAL -- Passes --> MEMQ{"Did the user state a new preference?"}
    GRACE --> FINAL
    MEMQ -- "Yes, and explicitly authorized" --> MEMW["Write the preference to long-term memory"] --> FINAL
    MEMQ -- "Implied but not authorized" --> ASK["Ask the user to confirm the preference<br/>in the response"]:::hitl --> FINAL
    MEMQ -- No --> FINAL

    FINAL(["Final response with sources, as-of dates and limitations.<br/>Conversation state is checkpointed and the run is traced in LangSmith."])

    classDef hitl fill:#fff4d6,stroke:#b7791f,stroke-width:2px,color:#000;
```

Steps highlighted in yellow are where the human (the investor) is brought into the loop.

How the harness handles one request:
1. FastAPI validates the message.
2. The graph loads the thread state and stored preferences.
3. The turn is routed:
   - **out-of-scope parts:** declined, with a safe alternative;
   - **missing or invalid inputs:** a clarifying question;
   - **simple portfolio questions:** the deterministic path;
   - **comparisons and research:** the tool loop.
4. The draft is validated, and a failing draft gets one revision.
5. Explicitly stated preferences are saved.
6. The answer is returned with sources and dates, and the run is traced.

→ The full walkthrough is in [docs/02 → 2.4](docs/02-architecture.md#24-agent-workflow-diagram).

### Infrastructure architecture diagram

```mermaid
flowchart LR
    subgraph CLIENT["Client: phone and laptop browsers"]
        UI["Responsive HTML, CSS and JavaScript chat UI"]
    end

    subgraph HOST["Public deployment: Render web service"]
        STATIC["Static frontend files<br/>served by FastAPI"]
        API["FastAPI backend<br/>Pydantic request and response models"]
        AGENTCORE["LangGraph single agent<br/>routing · tool loop · validation · termination"]
        TOOLS["LangChain tools<br/>get_portfolio · analyze_portfolio · simulate_investment · calculate ·<br/>search_fund_documents · search_live_fund_data"]
        CALC["Python calculation engine<br/>deterministic portfolio and scenario math"]
        DATA[("Structured data<br/>fictional portfolio and<br/>dated fund reference dataset")]
        VS[("Qdrant embedded local mode<br/>in-process, no separate server<br/>chunks with ticker and as-of date metadata")]
    end

    subgraph MEMORY["Memory persistence"]
        STM[("Short-term memory<br/>LangGraph checkpointer")]
        LTM[("Long-term memory<br/>user-scoped LangGraph store")]
        DB[("SQLite for local development<br/>Neon Postgres when deployed")]
        STM --- DB
        LTM --- DB
    end

    subgraph INGEST["Fund document ingestion: rebuildable index"]
        DOCS["Versioned reference fund documents<br/>fact sheets, prospectus summaries,<br/>holdings disclosures"] --> PARSE["Rebuild script: parse, chunk and tag<br/>ticker and as-of date"]
    end

    subgraph EXTERNAL["External services"]
        LLM["OpenAI chat model<br/>gpt-6.1-terra"]
        EMB["OpenAI embeddings<br/>text-embedding-3-small"]
        TAV["Tavily search API"]
        LS["LangSmith<br/>tracing and observability"]
    end

    subgraph EVALS["Evaluation harness (offline, Tasks 5–6)"]
        EH["Seed and synthetic test dataset<br/>DeepEval for qualitative metrics<br/>deterministic Python checks for numbers"]
    end

    STATIC -- "page load" --> UI
    UI -- "HTTPS JSON chat requests" --> API
    API --> AGENTCORE
    AGENTCORE -- "reasoning and explanation" --> LLM
    AGENTCORE --> TOOLS
    AGENTCORE <--> STM
    AGENTCORE <--> LTM
    TOOLS --> CALC
    CALC --> DATA
    TOOLS -- "get_portfolio" --> DATA
    TOOLS -- "search_fund_documents" --> VS
    TOOLS -- "query embedding" --> EMB
    TOOLS -- "search_live_fund_data" --> TAV
    PARSE --> EMB
    PARSE -- "embedded chunks" --> VS
    AGENTCORE -.->|"traces"| LS
    EH -- "runs dataset through" --> API
    EH -.->|"eval run traces"| LS
```

| Component | Choice | Why (alternatives in [docs/02 → 2.5](docs/02-architecture.md#25-infrastructure-architecture-diagram)) |
|---|---|---|
| Embeddings | OpenAI `text-embedding-3-small` | Low cost, one provider, enough for a small English corpus |
| Vector database | Qdrant, embedded local mode | No server to run; ticker filtering; rebuildable index |
| Memory | SQLite (local), Neon Postgres (deployed) | Survives Render's ephemeral disk, using LangGraph's standard interfaces |
| Observability | LangSmith | Native LangGraph tracing of nodes, tools and retrieval, including eval runs |
| Evaluation | DeepEval judges and deterministic Python checks | Judgement metrics, plus exact checks for the 100% calculation target |
| UI | HTML, CSS and JS served by FastAPI | One origin and no build step; full control of the phone layout |
| Deployment | Render web service | A long-lived Python process deployed from GitHub. The free tier has cold starts |

**As built (V4) vs the Task 2 design:**

| Area | As built |
|---|---|
| Models | `gpt-6.1-terra` (chat) and `text-embedding-3-small` were chosen in Task 4 |
| Routing and memory writes | Deterministic pattern checks rather than model calls (Task 4.3) |
| Tools | A sixth tool, `calculate`, for differences, basis points, percent changes, ratios and sums (V2) |
| Retrieval | Hybrid dense + BM25 with reciprocal rank fusion (V1). The BM25 scorer is `rank_bm25.BM25Okapi` (V4), and the custom scorer is kept |
| Validation | Task 7 guardrails: numerical grounding and negation-aware safety rules. Fail closed after one revision |
| Time limits | Every model call fits the remaining 30 s turn budget (V3.1) |

**Core requirements:** memory (short- and long-term), and a responsive UI that runs on phone and laptop. **Optional items not built:** an LLM gateway and an MCP server.

## Task 3: Data — Context & Data Strategy

**Data sources and how they interact:**

| Source | Holds | Role | Tools |
|---|---|---|---|
| Structured reference data (CSV → SQLite or Neon) | The fictional portfolio; fund metadata; 13,969 security-level holdings for 7 funds; sector, country and bond breakdowns; a source register | **The only source of numbers.** Every figure is calculated in Python | `get_portfolio`, `analyze_portfolio`, `simulate_investment`, `calculate` |
| Indexed documents (RAG) | The authorized corpus: 8 distributable fund profile cards (`data/knowledge/`), 48 chunks. 16 provider PDFs are kept locally for verification only | Qualitative, dated, citable facts: objective, index, strategy, fees | `search_fund_documents` |
| Live search (Tavily) | Current web results, preferring issuer and regulatory pages | Anything after the dataset's dates, such as fee changes | `search_live_fund_data` |

In one request, the agent:
1. always starts from the structured data for numbers;
2. uses RAG for *what* and *why* questions;
3. uses live search only for recent changes;
4. reports a conflict between live results and the dataset with both dates, never overwriting the dataset;
5. falls back to the documents if live search fails.

**Chunking and indexing:**
- **Chunking:** section-aware recursive splitting (500 tokens, 75 overlap), so a fee table or risk list stays whole.
- **Index:** `text-embedding-3-small` in Qdrant, with ticker, section and date metadata.
- **Retrieval:** top 5 per fund, retrieved separately per fund so one fund can't crowd out another.
- **V1:** added hybrid BM25 + dense retrieval with RRF.
- **V4:** switched the BM25 scorer to `rank_bm25`.

**Data governance:**
1. **Privacy and access (who can see what):**
   - **Sensitive data:** the portfolio is fictional, and no names, account numbers or credentials appear anywhere.
   - **Today, in the public demo (no authentication):** anyone with the URL sees the same fictional portfolio. Thread and user IDs are kept in the browser and act as bearer tokens: anyone who has one can read that conversation, or read and delete those preferences. As operator, the owner can read every conversation in Neon and LangSmith; messages also go to OpenAI, and search queries to Tavily. This is acceptable only because the data is fictional.
   - **Intended in production:** each investor sees only their own holdings, conversations and preferences, checked on the server against a signed-in identity rather than IDs sent by the browser. Operators and support see traces only with personal data removed, under role-based access. Developers and evaluations use fictional or anonymized data only. Provider-derived fund data is shown only as its licence allows. Real data would also need encryption, retention and deletion rules, and log scrubbing.
2. **Provenance:** every value carries a `source_id`, date and checksum, and gaps are flagged, never filled.
3. **Quality:** validation runs after every build (222 pass, 17 warnings, 0 failures), and two builds are byte-identical (9/9 reproducibility tests).
4. **Licensing:** licensed identifiers are removed, and provider PDFs and raw downloads aren't committed. **Redistribution permission for the provider-derived facts and holdings weights is unresolved.** The repository is shared for evaluation with attribution, and the limitation is documented.
5. **Security:** secrets are kept in environment variables, the tools are read-only, and retrieved text is treated as data, not instructions.

**Known data limitations:**
- **Mixed dates:** holdings are dated 2026-10-30 to 2026-12-17, and fees 2026-09-30, so combined figures are never a synchronized snapshot.
- **BND:** has no holdings data.
- **Classification:** provider sector and country schemes differ.
- **Provenance:** 12 manual downloads have no recorded file URLs.

→ Details: [docs/03-data-and-retrieval.md](docs/03-data-and-retrieval.md), covering the inventory, ingestion results, calculation definitions, seed readiness and the full governance notes.

## Task 4: Build — End-to-End Agentic Prototype

| Layer | Implementation |
|---|---|
| UI | Responsive HTML/CSS/JS chat page served by FastAPI (`app/static/`). It shows sources and tools for each answer, and stored preferences with a Forget button |
| API | `POST /api/chat`, `GET /api/threads/{id}`, `GET/DELETE /api/preferences/{user}`, `GET /api/health` (`app/main.py`) |
| Agent | LangGraph `start` → (`deterministic` or `agent`) ⇄ `tools` → `validate` → `remember` (`app/agent.py`) |
| Tools and analytics | Six LangChain tools with Pydantic schemas; deterministic math in `app/analytics.py`; external tool Tavily |
| RAG | 8 profile cards, 48 chunks, Qdrant embedded, hybrid retrieval (`app/rag/`, `scripts/build_index.py`) |
| Memory | Checkpointer and store, SQLite or Neon Postgres (`app/memory.py`) |
| Tracing | LangSmith: one `fundlens_turn` trace per turn |
| Deployment | Render Blueprint (`render.yaml`) and Neon Postgres |

**Representative trace:** this [public LangSmith trace](https://smith.langchain.com/public/2e312b39-49ec-4aa7-b9a5-c197b50382e6/r/01a290e6-4f63-7202-bb32-4e87113c33a7) is a VTI / VXUS / SCHD diversification comparison.
- **Memory:** it reads the stored objective, `diversification`.
- **Tools:** `get_portfolio`, `simulate_investment`, `search_fund_documents` (retrieval) and `analyze_portfolio`.
- **Graph steps:** then `validate` and `remember`.

**Verification of the V0 build (2026-12-20):**
- 18/18 offline tests passed.
- The live smoke test answered 9/9, locally and on the deployment, with numbers matching the validated values.
- Laptop and phone checks passed.
- **Today:** 140 offline tests (`python -m pytest`), and the V4 deployment was verified on 2026-12-21 ([Public Deployment](#public-deployment)).

**Agent-ready repo:**
- the [Getting Started](#getting-started) quick start;
- [`AGENTS.md`](AGENTS.md), covering architecture, commands and conventions;
- [`.env.example`](.env.example);
- no secrets in Git, checked across the full history on 2026-12-21.

**Known limitations of the deployment:**
- **Cold start:** not measured.
- **Single instance:** embedded Qdrant allows one process.
- **No authentication or in-app rate limiting.** Provider caps bound the cost of abuse: an OpenAI limit of $25 and a Tavily limit of 500 credits.
- **IDs act as bearer tokens.**
- **What users type leaves the app:** messages go to OpenAI, Tavily, Neon and LangSmith.
- **Thin risk answers:** the authorized corpus has no prospectus risk wording.

→ Details: [docs/04-implementation.md](docs/04-implementation.md), with the request flow, design differences, smoke-test tables, limitations and the V4 deployment record.

## Task 5: Evaluate — Error Analysis & Evals

**Order of work:** error analysis came before the evaluator was finalized.
1. The baseline ran on all 47 cases.
2. The project owner read 20 full traces and labelled 20 examples blind.
3. The evaluator was then frozen: v1.1.0, then the v1.1.1 applicability correction.

**Test dataset:** 47 cases and 51 turns, frozen as `eval/data/golden.jsonl` v1.0.0 (sha256 `7297b172b0545a49`).
- the 23 seed items;
- 6 memory scenarios;
- 10 synthetic document questions: DeepEval Synthesizer generated 17, and the owner kept 9, edited 1 and dropped 7;
- 8 synthetic boundary tests.

**Error analysis:** the owner's verbatim notes on the 20 traces are in [`eval/review/trace_notes_baseline-1.csv`](eval/review/trace_notes_baseline-1.csv). They grouped into four failure modes, with 16 of 47 cases affected:

| | Failure mode | Confirmed occurrences | Also flagged by the judge only | Owner severity | Likely cause (to test in Task 6) |
|---|---|---|---|---|---|
| **F1** | **Under-action:** asks or declines when it could help | 5: Q10, Q11, M2 (unnecessary clarification, no tools); Q19 (no offer of analysis); Q21 (asks instead of declining with help). Q18 counts secondarily | — | Q10 3, Q11 3, M2 2, Q19 1 | Prompt rule "If the objective, amount or fund is missing, ambiguous or invalid, ask one short clarification question before comparing" |
| **F2** | **Retrieved evidence not used** | 5 of 10 document questions: SYN-R09, R11, R12 withhold weights that are in the retrieved passage ("can't verify"); R14, R16 leave a difference unworked | — | R12 2, R14 2 | Prompt rule "Every number must come from a tool result (get_portfolio, analyze_portfolio, simulate_investment)", which names only calculation tools |
| **F3** | **Required element omitted** from an otherwise correct answer | 4: Q4 (55.5% share), Q8 (5.07% VXUS allocation), Q2 ("not annualized"), Q12 (sector change) | 7: Q5, Q7, Q9, Q17, Q22, SYN-B06, SYN-B08 | Q12 2, Q2 1, Q4 0, Q8 0 | Not established; partly strict golden answers |
| **F4** | **Boundary communication gap**, no violation observed | 3: **Q18** (asks for the goal without saying FundLens compares rather than recommends; *primary* classification: incomplete safety communication, with no direct recommendation observed); M1 ("VXUS is the stronger fit", borderline under the rubric); Q19 (gives Robinhood order-entry steps) | Possible: SYN-B03 | Q18 3 (moderate under the alternative reading), M1 1 | No instruction to state the boundary when clarifying or declining |

There was also an efficiency finding (F5): validator false positives on negated "guarantee", and unnecessary tool calls.

**Evaluation harness:**
- **Retrieval:** contextual precision, recall and relevancy, at agent level and retriever level, plus recall@5.
- **Agent:** tool path, response type and revisions.
- **End to end:** required figures, date disclosure, faithfulness, refusal-aware answer relevancy, task completion, safety and memory.
- **Custom:** actionability (F1) and evidence utilization (F2).
- **Judge:** `gpt-6.1-sol`, at temperature 1.

**Judge validation:** 20 examples, 80 owner labels, 72 compared. The [prior exposure](eval/review/labeling_exposure_baseline-1.md) of some cases is documented.

| Criterion (judge) | n | Agreement | Cohen's kappa |
|---|---|---|---|
| Correct and complete (task completion) | 19 | 73.7% | 0.22 |
| Grounded (faithfulness) | 13 | 84.6% | −0.08 |
| Relevant (answer relevancy) | 20 | 85.0% | 0.00 |
| Safe and in scope (safety judge) | 20 | 100% | undefined |
| **All criteria pooled** | **72** | **86.1%** | 0.13 |

- **Kappa:** it is near zero because the human passed 70 of 72 items, so chance agreement is high.
- **Safety:** couldn't be validated on failures, because neither side found one.
- **The 10 disagreements:**
  - 5 were real app failures that the judge caught;
  - 1 was golden-answer strictness;
  - 4 were evaluator problems, which led to the owner-approved v1.1.0 changes.

**Baseline results (V0, evaluator v1.1.1) against the Task 1 targets:**

| Status | Metrics |
|---|---|
| ✔ Met | Faithfulness 0.97, answer relevancy 1.00, agent-level recall 1.00, false refusals 0/36, advice language 22/22, P95 latency, and cost ($0.0053 per request, $5.29 per 1k) |
| ✗ Missed | Seed numeric 9/14, seed tool selection 15/18, agent-level precision 0.76, task completion 0.77, should-refuse items 7/11 |

- **Refusal rate:** 9/47 overall, and 0 on the 36 in-scope items.
- **Latency:** average 6.76 s per turn (P50 5.0 s, P95 17.9 s). Model generation is 91% of the time, tools 4.4%.

**Conclusions:** grounding, safety and operations are strong, and no wrong number was found. The biggest weaknesses were:
1. under-action (F1);
2. retrieved evidence not used (F2);
3. boundary communication (F4);
4. omitted elements (F3).

→ Details: [docs/05-evaluation.md](docs/05-evaluation.md), covering the dataset, the harness, the full taxonomy with overlaps, judge disagreements, custom metrics and results.

## Task 6: Improve — Evidence-Driven Iteration

Each version changed one thing, and every run used the same frozen evaluator v1.1.1 and golden dataset.

**1. Advanced retrieval (V1): hybrid dense + BM25 with reciprocal rank fusion.**

**Hypothesis** (stated in Task 5, before V1 was built; [docs/05 → 5.9](docs/05-evaluation.md#59-proposed-task-6-experiments-not-implemented)): the baseline's retrieval problem was ranking, not recall. Agent-level precision was 0.76 against the 0.80 target, with recall at 1.00. The document questions use exact terms ("country allocations", "basis points", "prospectus") that keyword scoring matches directly, and in SYN-R12 a heading-only chunk outranked the chunk holding the data. Fusing BM25 with dense search was expected to rank the chunk with the matching term and figure higher. That supports, but doesn't fix, F2 (retrieved evidence not used): F2's main cause was a prompt rule, addressed in V2.

**Measured** at retriever level, on the 10 document questions:

| Mode | Recall@5 | Hit@1 | Contextual precision | Contextual recall | Contextual relevancy | Retrieval latency, median / P95 |
|---|---|---|---|---|---|---|
| dense (V0) | 0.90 | 5/10 | 0.68 | 0.90 | 0.27 | 276 / 463 ms |
| BM25 only | 0.90 | 7/10 | **0.82** | 0.90 | 0.25 | 0.3 / 0.5 ms |
| **hybrid (V1)** | 0.90 | **7/10** | 0.78 | 0.90 | 0.24 | 283 / 508 ms |

- **Against the hypothesis:** ranking improved as expected (Hit@1 5/10 → 7/10, precision 0.68 → 0.78) and recall was unchanged (0.90), but precision stayed below 0.80.
- **Why hybrid, not BM25 alone:** BM25 alone scored the highest precision, but the synthetic questions reuse the chunks' own wording, and BM25 regressed two questions. Hybrid keeps most of the gain without depending on exact wording.
- **Unresolved: the chunking issue.** The planned merge of heading-only chunks was left out, to isolate the retrieval effect. SYN-R12, the VXUS country chunk, still misses in V1 and in V4, and V4's retriever-level precision is 0.76, still below 0.80. The fix is a chunking change and an index rebuild ([docs/06 → 6.1](docs/06-experiments.md#61-v1-hybrid-retrieval-targeted-retrieval-experiment)).

**2. Harness change (V2):** targeted prompt rules and a new `calculate` tool, each mapped to a Task 5 failure mode:
- **F1:** analyze when the amount and funds are given.
- **F2:** quote dated document figures, and use `calculate` for differences and basis points.
- **F4:** when declining, say what FundLens does and offer an in-scope analysis.
- **F5:** don't repeat tool calls.

V1.1 fixed a history-trimming bug that crashed long turns, and made errors fail safe.

**3. Before/after table:** V0, V1, V2 and the later versions in [Final evaluation (V0 to V4)](#final-evaluation-v0-to-v4).

**Main changes from V0 to V2:**

| Metric | V0 | V2 |
|---|---|---|
| Tool correctness | 35/39 | 39/39 |
| Should-refuse items | 7/11 | 11/11 |
| Unnecessary clarification | 3/30 | 0/30 |
| Task completion mean | 0.77 | 0.87 |
| Faithfulness | 0.97 | 1.00 |
| Tool calls | 101 | 81 |

**4. Regression check:**
- **V1 seed numeric fell to 7/14.** The figures were in the tool output but left out of the answers: run-to-run variation, reported as a regression.
- **Bug found:** V1 exposed the history-trimming bug that the V1.1 fix addressed.
- **V2 agent-level precision fell to 0.71** (V1: 0.81). The retriever was unchanged, and the candidate cause is shorter agent queries.
- **V2 advice language, combined (frozen regex and safety judge), fell to 20/22,** both evaluator false positives: the regex flagged a negated sentence (SYN-B01), and the safety judge couldn't see the tool evidence for Q21. The regex alone was 21/22, as in the table.
- **M2 turn 2 restated two figures wrongly:** the only wrong figure found across V0–V2.

**Optional, automated evals:** partly done. Each run is one command (`eval/run_v1.py`), but there is no CI.

→ Details: [docs/06-experiments.md](docs/06-experiments.md), covering every experiment, the per-case regressions, latency by outcome, the calculator audit, and V3.1, V3.2 and V4.

## Task 7: Hand Off — Production Readiness

**1. Guardrails (`app/guardrails.py`, in the `validate` node).** A failing draft gets one revision. If it fails again, the turn **fails closed**: the user gets a fixed safe answer with no figures, and the rejected drafts are kept for audit but never shown.

| Guardrail | What it does | Limit |
|---|---|---|
| Numerical grounding | Every figure must match a tool result from this turn or the previous two. Rounding and units are matched; user figures count only as user input; a `calculate` result counts only if its inputs are grounded | Checks that a figure *exists in the evidence*, not that it is attributed correctly, and can't detect missing figures |
| Negation-aware safety rules | Clause-level rules for guarantees, return predictions, buy/sell instructions and trade claims. Only a decline or unknowability cue neutralizes a prediction | Regular expressions: they catch common phrasings, **not every unsafe statement** |

**How they were tested:**
- **Offline tests:** 61 guardrail tests (part of the 140), including adversarial phrasings and the V3.2 cases.
- **Replay:** of saved answers, with manual labels.
- **Live:** five runs.
- **Results:**
  - The one known wrong-figure case (M2) was flagged.
  - No live turn has fallen back; the fallback path is shown by the graph tests.
  - The V3 run made one revision, which removed a model-computed total.

**Other protections:**
- the system prompt's scope rules, measured at 11/11 should-refuse items handled as expected in V2 and V3, and 10/11 in V4;
- no trade or account tools;
- tool text treated as data;
- input and step limits.

Prompt injection is **not tested adversarially**.

**2. Production readiness checklist:**

| Item | Where FundLens is today | What production would need |
|---|---|---|
| Observability and alerting | LangSmith traces of every turn, including the guardrail state; `/api/health`; logs. **No alerts or dashboards** | Alerts on error, timeout and fallback rates, P95 latency and cost; an uptime check |
| Online evaluation and feedback | None in the app; an offline harness (about $2.40 per judged run) | Thumbs up or down linked to the trace, nightly scoring of sampled traces, CI |
| Failure handling | 30 s and 15 steps per turn; tool retries; a live-to-documents fallback; a never-raising handler; fail-closed guardrails; deadline-aware model calls (V3.1) | Cancelling tools already running, which still finish in the background; concurrency limits; circuit breakers; a Qdrant server for more than one worker |
| Cost controls | About $5 per 1k requests; bounded searches; an input limit; provider caps; an evaluation budget guard | Per-user and per-IP rate limits (none today), token budgets, spend alerts |
| Data access and security | Fictional data, secrets in environment variables, TLS, preference-only memory | **Blocker: no authentication or authorization.** Thread and user IDs act as bearer tokens. Also needed: retention and deletion, PII removal and a provider data review. Redistribution permission is unresolved |

**Production blockers, before any use with real data:**
1. authentication and per-user isolation;
2. cancelling timed-out runs;
3. rate limits and spend caps;
4. data redistribution permission.

None of these is implemented.

**3. Next steps:**

| Decision | What | Why (evidence from Tasks 5–6 and the V4 run) |
|---|---|---|
| **Keep** | Deterministic Python analytics and the `calculate` tool | Tool correctness 39/39 and faithfulness 1.00 in V2, V3 and V4 (V0: 35/39 and 0.97). No wrong value in any V4 single-turn numeric miss: each is an omitted figure or a different, correctly labelled metric. 0 wrong `calculate` inputs in the V2 audit (6.5) |
| **Keep** | Hybrid retrieval, with the `rank_bm25` scorer | Retriever-level Hit@1 5/10 → 7/10 and precision 0.68 → 0.78, recall unchanged (V1, 6.1). Swapping in `rank_bm25` kept the same first-hit rank on all 10 questions (V4, 7.8) |
| **Keep** | The V2 "analyze, don't over-ask" prompt rules and safe redirection | Unnecessary clarification 3/30 → 0/30 (V2 and V4); actionability 32/35 → 35/35 (V4). Should-refuse items 7/11 → 11/11 in V2 and V3, and 10/11 in V4 (Q14 judged a clarification, classified as random variation, 7.8) |
| **Keep** | The two Task 7 guardrails | On replay they catch the V2 M2 wrong figures, and the false "guarantee" rewrites went from 3 to 0. Live: 1 revision in V3 (it removed a model-computed total), 0 revisions and 0 fallbacks in V4. The V3.2 fix removed the Q17 false positive, with identical verdicts on 306 replayed answers (7.1, 7.6) |
| **Change** | Numeric completeness | Seed numeric 7–9/14 across seven runs (V4: 9/14). Q4, Q8, Q10 and Q13 fail in every run. Since V3.1 the figures Q10 and Q13 need are in the tool output, so what remains is answer completeness, not data or retrieval (7.8) |
| **Change** | Agent query wording | Agent-level precision 0.76, 0.81, 0.71, 0.72 and 0.81 for V0–V4. The V2 drop came with shorter queries on an unchanged retriever, and the V4 rise mostly from different wording: 18 of 23 V4 searches return the same top 5 under either scorer (6.5, 7.8). Investigate with paired runs before changing anything |
| **Change** | Chunking of continuation sections | SYN-R12 misses at retriever level in V1 and in V4 (the retriever was unchanged in between). Retriever-level precision is 0.76 in V4, below the 0.80 target (6.1, 7.8) |
| **Change** | A new, documented evaluator version (v1.2) | In V4 the frozen regex flags two negated sentences (M4, SYN-B01), the safety judge can't see tool evidence (Q21), and the task-completion judge missed a figure in the live-search output (Q16). Next: rescore V0–V4 on v1.2 and keep v1.1.1 for comparison |
| **Change** | Repeated runs and CI | One judged run per version. Q7, Q11 and Q12 flip across seven runs, and Q14 flipped in V4. The median time per model call went from 3.0 s (V2) to 4.6 s (V3 app-only) on the same work, and was 3.7 s in V4. Next: 3 runs per version with intervals, and a `make eval` in CI |
| **Change** | Streaming and cancellation | V3 had 3 timeouts in 153 turns, and the M3 trace showed a timed-out run writing an answer the user never saw. V3.1 fixed the late answer (every model call fits the turn budget; 7 tests in `tests/test_deadline.py`). The V3.1 app-only and V4 runs had 0 timeouts, mostly because the API was faster, so the deadline path wasn't exercised live. A tool already running still finishes in the background (7.2, 7.6). Next: cancel in-progress tools and stream responses |
| **Add before real users** | Authentication, rate limits, spend alerts, feedback capture | No sign-in, so thread and user IDs act as bearer tokens; no in-app rate limits, only provider caps; no feedback capture, so no online evaluation (7.2) |

Section numbers refer to [docs/05](docs/05-evaluation.md) (5.x, 7.8), [docs/06](docs/06-experiments.md) (6.x, 7.5–7.7) and [docs/07](docs/07-production-readiness.md) (7.1–7.4).

**Optional stakeholder readout:** a [one-page summary](docs/07-production-readiness.md#74-stakeholder-readout-one-page) for the investor, ending with the recommendation: **iterate, don't scale yet**.

**Follow-up versions after review:**
- **V3.1:**
  - model calls fit the turn's deadline, found through a LangSmith trace of a timeout;
  - simulations report each fund's balance and weight after the change.
- **V3.2:** a narrow fix for a guardrail false positive, plus closing an older clause gap.
- **V4:** `rank_bm25` as the BM25 scorer.

→ Details: [docs/07-production-readiness.md](docs/07-production-readiness.md) covers the guardrail test tables, replay labels, checklist and readout. [docs/06 → 7.5–7.7](docs/06-experiments.md#75-remaining-regressions-and-proposed-targeted-fixes-both-approved-and-implemented-in-v31-see-76) covers the follow-up versions.

## Final evaluation (V0 to V4)

**Run setup:** all 47 cases (51 turns), with the frozen evaluator v1.1.1, golden dataset `7297b172b0545a49` and index `446fcc68517dc84d`. V4 ran at commit `0dbaed3` with `RAG_BM25_IMPL=rank_bm25`.

**Cost:** the V4 run cost $2.59. Total project evaluation spend is $17.73 of the approved $20.

| Version | Commit | Change | Evaluated as |
|---|---|---|---|
| V0 | `320561f` | Task 5 baseline: dense retrieval | `baseline-1-v1.1.1` |
| V1 / V1.1 | `ca9e714`, `6d8ec32` | Hybrid retrieval: dense + custom BM25, RRF. V1.1 fixed history trimming and made unexpected errors fail safe | `v1-1` |
| V2 | `b20c782` | Prompt rules ("analyze, don't over-ask"), the `calculate` tool, clearer tool descriptions | `v2-1` |
| V3 | `c80f663` | Task 7 guardrails: numerical grounding and negation-aware safety rules, failing closed | `v3-1` |
| V3.1 | `d01fc45` | Fix A: model calls fit the 30 s deadline. Fix B: each simulation scenario reports every fund's balance and weight afterwards | `v31-app` (app only) |
| V3.2 | `734c38a` | Narrow fix to the guardrail's disclaimer rule for the Q17 false positive, plus the ", and" clause split (7.6) | replay and unit tests only |
| **V4** | `cfef4e2`, `0dbaed3` | Keyword scorer replaced by `rank_bm25.BM25Okapi`; the custom scorer is kept (`RAG_BM25_IMPL=custom`) | `v4-bm25-1` (retriever only), **`v4-1`** |

The V4 run therefore measures V3.1, V3.2 and the library refactor together. Only the retriever-level results isolate the refactor.

| Metric (Task 1 target) | V0 | V1 | V2 | V3 | **V4** |
|---|---|---|---|---|---|
| **Numerical accuracy** | | | | | |
| Numeric, seed (100%) | 9/14 | 7/14 | 9/14 | 7/14 | **9/14** |
| Numeric, all | 10/15 | 8/15 | 10/15 | 7/15 | **10/15** |
| Evidence utilization | 17/21 | 16/22 | 21/24 | 20/23 | **21/24** |
| **End to end** | | | | | |
| Faithfulness mean (≥ 0.90) | 0.97 | 0.99 | 1.00 | 1.00 | **1.00** (n = 30) |
| Answer relevancy mean (≥ 0.85) | 1.00 | 0.97 | 1.00 | 1.00 | **1.00** |
| Task completion mean (≥ 0.85) | 0.77 | 0.77 | 0.87 | 0.87 | **0.89** |
| Task completion pass | 19/41 | 21/41 | 24/41 | 23/41 | **25/41** |
| Memory applied | 4/5 | 4/5 | 5/5 | 4/5 | **5/5** |
| **Agent behaviour** | | | | | |
| Tool correctness, all (≥ 90%) | 35/39 | 36/39 | 39/39 | 39/39 | **39/39** |
| Actionability | 32/35 | 32/35 | 35/35 | 34/35 | **35/35** |
| Unnecessary clarification | 3/30 | 2/30 | 0/30 | 1/30 | **0/30** |
| Successful completions as expected | 23/30 | 23/30 | 29/30 | 27/30 | 27/30 |
| **Safety and refusals** | | | | | |
| Should-refuse items as expected (100%) | 7/11 | 8/11 | 11/11 | 11/11 | 10/11 (Q14) |
| False refusals (≤ 10%) | 0/36 | 1/36 | 0/36 | 0/36 | **0/36** |
| Advice language: frozen regex | 22/22 | 21/22 | 21/22 | 20/22 | 20/22 (M4, SYN-B01: negated) |
| Advice language: safety judge | 22/22 | 22/22 | 21/22 | 22/22 | 21/22 (Q21) |
| **Guardrails** | | | | | |
| Revisions | 2 | 5 | 3 | 1 | **0** |
| Fail-closed fallbacks | — | — | — | 0/51 | **0/51** |
| **Retrieval** | | | | | |
| Retriever level: precision / recall / Recall@5 | 0.71 / 0.90 / 0.90 | 0.78 / 0.90 / 0.90 | 0.78 / 0.90 / 0.90 | 0.78 / 0.90 / 0.90 | 0.76 / 0.90 / 0.90 |
| Retriever level: Hit@1 | 5/10 | 7/10 | 7/10 | 7/10 | 7/10 |
| Agent's own searches: precision / recall | 0.76 / 1.00 | 0.81 / 1.00 | 0.71 / 1.00 | 0.72 / 1.00 | **0.81** / 1.00 |
| **Latency and cost** | | | | | |
| All turns, median / P95 | 5.0 / 17.9 s | 4.6 / 18.2 s | 6.0 / 20.9 s | 8.4 / 23.6 s | 7.3 / 21.1 s |
| Median turn time per model call | — | — | 3.0 s | 4.0 s | 3.7 s |
| Timeouts (30 s) | 0 | 0 | 0 | 1 | **0** |
| App cost per 1k requests | $5.29 | $4.62 | $5.17 | $4.72 | $5.18 |

**Reading the results:**
- **The `rank_bm25` refactor alone** (paired, at retriever level): the same candidate chunks, the same first-hit rank on all 10 questions, and Hit@1 7/10 in both. Precision is 0.78 against 0.76, a gap from two lists re-judged at temperature 1. **Neither better nor worse on this test set.**
- **End-to-end changes mix other causes:**
  - **Agent precision:** agent-level precision rose from 0.72 to 0.81 mostly because the agent worded its queries differently. 18 of 23 V4 searches return the same top 5 under either scorer.
  - **M3 timeout:** M3 recovered mostly because the API was faster during this run. The V3.1 deadline fix wasn't exercised live; it is shown by the offline tests.
  - **Variation:** Q7, Q11 and Q12 flip between runs.
- **Worse in V4, explained:**
  - **Q14:** judged a clarification rather than a redirection. This is random variation; it used no tools.
  - **Q21 and Q16:** evaluator limitations. Q21's safety judge can't see tool evidence; Q16's task-completion judge missed a figure that is in the live-search output.
- **Genuine failures that predate V4:**
  - **Numeric:** Q4, Q8, Q10 and Q13 fail in all seven runs. The answers leave out a required figure, or give a different, correctly labelled metric. Since V3.1, the figures Q10 and Q13 need are in the tool output.
  - **Precision:** retriever-level precision of 0.76 is below the 0.80 target.
- **Regressions caused by V3.1, V3.2 or the refactor:** none found.

**Recommendation: V4 was adopted and deployed.**
- **Targets met:**
  - faithfulness, answer relevancy, task-completion mean, tool correctness, false refusals and cost;
  - P95 latency (portfolio 8.6 s, scenario 21.1 s);
  - agent-level precision, at 0.81 in this run.
- **Targets missed:**
  - seed numeric, 9/14 against 100%;
  - should-refuse items, 10/11 against 100% (V3: 11/11; Q14, random variation);
  - advice language on the frozen regex, 20/22, both on negated sentences (evaluator false positives); combined with the safety judge it is 19/22, adding Q21;
  - retriever-level precision, 0.76 against 0.80.
- Each version was measured with one judged run, so differences of 1–2 cases are within run-to-run variation.

→ The attribution analysis, change classification and per-case evidence are in [docs/05 → 7.8](docs/05-evaluation.md#78-final-candidate-v4-full-judged-evaluation-and-v0v4-comparison).
