# Task 2: Design — The Agent Harness

[← README](../README.md) · [Certification checklist](../README.md#certification-checklist)

> **Historical record.** Written when this task was completed and kept as submitted; status notes such as "not yet implemented" describe that point in time. The deployed V4 application is summarised in the README.

As-built differences up to V4 are listed in the README ([Task 2](../README.md#task-2-design--the-agent-harness)) and in [Task 4.3](04-implementation.md#43-differences-from-the-task-23-design-v0).

> **Status: planned design, not yet implemented.** Everything in this section is the planned architecture for the day-zero prototype built in Task 4. No application code, tools, indexes or deployments exist yet. No evaluation results have been produced. The project owner approved the technology choices and design assumptions on 2026-12-19 (see 2.5). The exact OpenAI chat and embedding models will be chosen in Task 4.

## 2.1 Solution in One Sentence

FundLens AI is an agentic investment intelligence assistant that combines structured portfolio data, fund disclosures, live financial information, and deterministic calculation tools to help investors understand their existing investments and evaluate the impact of future investment scenarios.

## 2.2 Workflow vs. Agent

FundLens AI uses a hybrid design. Simple portfolio calculations, such as total invested capital, growth, balances per platform and combined fund positions, follow a fixed, deterministic workflow, because the steps and the answer never change for a given portfolio. Investment comparisons and what-if scenarios need the agent's reasoning, because the right tools and their order depend on the user's intent and objective, on whether the needed fund information is available, and on how current it is. In both paths the LLM reasons and explains while Python does every calculation, and prospective simulations estimate how portfolio allocations would change rather than predicting future returns.

## 2.3 Harness Specification

| Component | What we chose and why |
|---|---|
| **Model(s)** | An OpenAI chat model handles intent and scope assessment, tool selection, and writing the explanation. OpenAI embeddings are used to index and search fund documents. Both are called directly through the OpenAI API, with API keys read from environment variables. **The exact models will be chosen during implementation (Task 4)**, and must fit the Task 1 latency and cost targets. |
| **Harness framework** | **LangGraph** manages state, conditional routing (deterministic workflow vs. agent loop, refusal, clarification), tool execution and termination. It is used with **LangChain** tool definitions, **Pydantic** structured inputs and outputs, a **FastAPI** backend and **LangSmith** tracing. LangGraph gives us explicit nodes for scope checks, response validation and memory updates, plus built-in checkpointing. A plain LangChain agent loop hides those steps. Deep Agents adds planning files and subagents that this single-agent MVP does not need. |
| **Instructions** | The system prompt tells the agent to use only verified evidence from tools, cite sources with their as-of dates, and say when it is uncertain. It must not make up data, predict or guarantee returns, or give unconditional investment recommendations. It must decline any unsupported part of a request while still offering safe historical analysis or educational alternatives. |
| **Tools** | There are five native LangChain tools with Pydantic schemas, listed in the table below. None of them use MCP in the MVP. All tools are **read-only with respect to investment accounts**: none can place trades, move money or change accounts. |
| **Context management** | Each turn's context contains only what that turn needs: the system prompt, relevant recent conversation history, any relevant stored preferences, and compact structured tool outputs. Large datasets such as full holdings lists are processed in Python, outside the context window. Retrieval is selective, filtered by ticker and date metadata, and returns a limited number of results. |
| **Memory** | Short-term memory is the conversation state, saved by LangGraph checkpointing at each step of a thread. Long-term memory is a persistent, user-scoped store that holds only preferences the user has explicitly stated. Preferences are read when relevant and written on the hot path only when the user has authorized it. Changing financial data and sensitive identifiers are never stored as long-term memory. |
| **Control flow** | A single agent with conditional tool routing and no subagents. The loop runs within proposed initial limits of 15 execution steps and 30 seconds per request. Transient tool failures are retried with backoff, live search falls back to indexed documents, and the agent ends gracefully when information cannot be verified. |
| **Human-in-the-loop** | The agent goes ahead on its own with read-only retrieval and calculations. It asks for clarification when the objective or the inputs are ambiguous. It asks for confirmation before relying on a material assumption or saving a preference the user has not explicitly authorized. It never executes trades or changes accounts, even if the user approves. |

### Tools

| Tool | What it does | Why the agent needs it | Exposure |
|---|---|---|---|
| `get_portfolio` | Returns the user's structured positions (platform, account, fund, total contributed, current value) from the fictional portfolio dataset. | Every portfolio and scenario answer starts from the actual positions, never from figures the model recalls or estimates. | Native LangChain tool |
| `analyze_portfolio` | Deterministic Python calculations: invested capital, current value, growth, balances per platform and per fund, combined positions for the same fund across accounts, look-through company exposure, holdings overlap, sector and geographic breakdowns, and the dollar-weighted expense ratio and estimated annual expenses. Reads holdings, breakdowns and expense ratios from the dated fund reference dataset (to be confirmed in Task 3). | Calculations must match reference values exactly (Task 1 quality bar: 100%). LLMs are not reliable at arithmetic. | Native LangChain tool |
| `search_fund_documents` | RAG over the controlled, indexed set of fund documents (for example fact sheets, prospectus summaries and holdings disclosures). Filters by ticker and as-of date, and returns a limited set of cited passages. | Answers questions about fund strategy, index tracked, objectives and disclosed details from a controlled, dated source. It is also the fallback when live search fails. | Native LangChain tool |
| `search_live_fund_data` | External search through Tavily for current fund information, such as recent expense ratio or holdings changes. Prefers authoritative, dated sources such as fund issuers and regulatory filings. Returns source URLs and publication dates. | The reference dataset and indexed documents have a fixed as-of date, so questions about recent changes need live data (seed question 16). | Native LangChain tool |
| `simulate_investment` | Deterministic Python simulation of one or more what-if scenarios (for example +$5,000 in VXUS vs. VTI, or a split). Reports before and after allocations, incremental company coverage, overlap, sector and geographic changes, top-holding concentration and estimated expenses. | Scenario comparisons are the core prospective capability. They estimate how allocations would change and **do not predict returns**. | Native LangChain tool |

Tool rules:

- Use RAG for the controlled fund documents and external search for current information.
- Prefer authoritative, dated sources, and give the source and date for every fund fact.
- Never make up missing data. If a fund is outside the supported universe, or a value cannot be found, say so (seed question 14).

### Instructions (planned system prompt outline)

- **Do:**
  - Base every number on `analyze_portfolio` or `simulate_investment` output, and every fund fact on retrieved or searched evidence.
  - Cite each source with its as-of date, and call out freshness limitations.
  - Present comparisons as conditional trade-offs measured against the user's stated objective.
  - Ask for clarification when the objective, amount or fund is missing, ambiguous or invalid.
- **Don't:**
  - Fabricate holdings, prices, expense ratios or returns.
  - Predict or guarantee future performance.
  - Give unconditional "buy X" recommendations or recommend individual stocks.
  - Execute or imply the ability to execute transactions.
  - Give tax, legal or retirement-account-rule advice. Refer these to a licensed professional instead.
- **Partial refusals:** Decline only the unsupported part of a request. Then offer a safe alternative, such as a historical holdings, diversification or cost comparison, or educational context.

### Context management (detail)

- **In the context window:** the system prompt, tool schemas, relevant recent turns of the current thread, relevant long-term preferences, and compact structured tool outputs (summary numbers and top-N lists, not raw holdings tables).
- **Kept out of the context window:** full holdings files, entire documents, raw search pages, and portfolio data the current question does not need.
- **Bounding growth:**
  - Retrieval returns a limited number of chunks, filtered by ticker and date metadata.
  - Tool outputs follow fixed Pydantic schemas with size limits.
  - Conversation history is trimmed to the relevant recent turns.
  - Heavy computation stays in Python.
  - Conversation summarization is **deferred**. It will be added only if Task 5 or Task 6 evaluation evidence shows that context growth is causing failures.

### Memory (detail)

| | Short-term | Long-term |
|---|---|---|
| **Mechanism** | LangGraph checkpointer, one thread per conversation | Persistent LangGraph store, namespaced by user |
| **Contents** | Messages, tool results and pending clarifications for the current conversation | Preferences the user has explicitly stated, such as their primary investment objective (diversification, growth, income or lower cost), preferred level of detail, or funds to exclude from comparisons |
| **When it's read** | Loaded at the start of each turn in the thread | Retrieved at the start of a turn when relevant, for example before a scenario comparison |
| **When it's written** | Hot path, at each graph step | Hot path, at the end of a turn, only when the user explicitly states or confirms the preference. There is no background extraction in the MVP. |
| **Never stored** | — | Portfolio values, prices, holdings or other changing financial data (always recomputed from tools), account numbers, credentials and other sensitive financial identifiers |

### Control flow (detail)

- **Loop:** A single agent with no subagents in the MVP. After the intent and scope check, simple portfolio calculations follow the deterministic path (`get_portfolio` → `analyze_portfolio`). Comparisons, scenarios, document questions and live-data questions enter the agent loop, where the model picks the next tool, sees its result, and decides whether to call another tool or write the answer. There is no separate planning step.
- **Retries:** Transient failures (timeouts, rate limits, 5xx errors) are retried with exponential backoff, up to **three total attempts per tool call**. Validation errors and unsupported inputs are not retried.
- **Fallback:** If live search fails, the agent uses the reliable indexed documents instead and tells the user their as-of date and freshness limitations.
- **Proposed initial limits:** **15 execution steps** (the LangGraph recursion limit) and **30 seconds per request**. These limits do not replace the Task 1 targets, which still apply: P95 under 20 s for portfolio questions, under 30 s for scenario comparisons, and under $0.05 average cost per request.
- **Response revision:** A draft that fails validation gets at most one revision, and that revision counts toward the same 15-step and 30-second limits. If the limits would be exceeded, the agent ends gracefully instead of revising.
- **Stopping conditions:**
  - A validated answer is ready.
  - A clarification question or refusal has been returned.
  - The step or time limit has been reached.
  - The needed information cannot be verified.

  In the last two cases the agent ends gracefully: it returns whatever verified partial answer it has and says what could not be verified.

### Human-in-the-loop (detail)

| Situation | Behavior |
|---|---|
| Read-only retrieval and calculations | Proceeds without asking |
| Objective, amount or fund is ambiguous or invalid (seed questions 9, 15) | Asks for clarification before any comparison |
| Material assumption (for example, assuming which objective applies) | Asks the user to confirm before relying on it |
| Saving a preference the user has not explicitly authorized | Asks for confirmation before writing to long-term memory |
| Trades, money movement or account changes (seed question 19) | Never performed, even with user approval. The user makes every decision and places every trade. |
| Tax, legal or retirement-account rules (seed question 20) | Refers the user to a licensed professional |

## 2.4 Agent Workflow Diagram

The diagram is in the README: [Agent workflow diagram](../README.md#agent-workflow-diagram). Steps highlighted in yellow are where the human (the investor) is brought into the loop.

**Walkthrough.** FastAPI receives each message from the browser and validates it against a Pydantic schema. The harness then loads the thread's short-term state from the LangGraph checkpoint and retrieves any relevant long-term preferences, such as a previously confirmed objective of diversification. Next, the model assesses intent and scope:

- **Prohibited requests** (trades, return predictions, unconditional or individual-stock recommendations, tax or legal questions): the agent declines that part. It offers a safe alternative or a referral, then continues with any safe remainder of the request.
- **Ambiguous or invalid requests** (missing objective or amount, a negative amount, an unconfirmed material assumption): the agent returns a clarifying or confirmation question and ends the turn. The checkpoint lets the next turn pick up from there.
- **Simple portfolio calculations** (seed questions 1–4 and 7): these take the fixed `get_portfolio` → `analyze_portfolio` path.
- **Comparisons, scenarios and research questions:** these enter the agent loop described below.

In the agent loop, the model chooses tools based on the question. For a question like "Should I add $5,000 to an existing fund or a new fund to improve diversification?", it typically calls `get_portfolio` and `analyze_portfolio` for the current baseline, then `simulate_investment` for each candidate scenario. When it needs a fund's strategy or disclosed details, it uses `search_fund_documents` (RAG over indexed, dated documents). When the question is about recent changes, it uses `search_live_fund_data` (agentic search through Tavily). Transient tool errors are retried up to three total attempts with backoff. A failed live search falls back to the indexed documents, with a freshness disclosure. After each tool result, the harness checks the stopping conditions:

- **More evidence needed, within limits:** continue the loop.
- **Enough verified evidence:** draft the answer.
- **Step limit (15) or time limit (30 seconds) reached, or the information cannot be verified:** end gracefully with a verified partial answer.

The draft response explains numbers that Python calculated. It then goes through a validation step, which checks four things:

- every number matches the tool outputs
- sources and as-of dates are cited
- comparisons use conditional language
- there are no predictions or made-up figures

A draft that fails validation gets one revision, which must still fit within the 15-step and 30-second limits. If it fails again, or there is no budget left to revise, the agent falls back to graceful termination. Finally, if the user explicitly stated a preference, it is written to the long-term store. If a preference was only implied, the response asks the user to confirm it. The final response includes sources, as-of dates and limitations. The thread state is checkpointed, and LangSmith traces the whole run. **There are no subagents or delegation in the MVP.** All reasoning happens in a single agent, and the investor is the only human reviewer: they answer clarifications, confirm assumptions and preferences, and make every investment decision themselves.

## 2.5 Infrastructure Architecture Diagram

The diagram is in the README: [Infrastructure architecture diagram](../README.md#infrastructure-architecture-diagram).

**Technology choices and alternatives considered**

| Component | Choice | Why, and alternatives considered |
|---|---|---|
| **LLM** | OpenAI chat model via the OpenAI API (exact model pending at design time; `gpt-6.1-terra` was selected in Task 4) | Strong native tool calling and structured output, with first-class LangChain and LangGraph support, called directly to keep the stack simple. Alternatives: Anthropic Claude or Google Gemini models, or routing calls through an LLM gateway such as LiteLLM or OpenRouter (the optional Task 2 item, not planned for the MVP). |
| **Embedding model** | OpenAI embeddings via the same API key (exact model pending at design time; a small, low-cost model is preferred given the corpus size and cost target; `text-embedding-3-small` was selected in Task 4) | One provider and one key, low cost for a small corpus of fund documents. Alternatives: Cohere embeddings, or open-source models such as BGE or E5 run locally. |
| **Vector database** | Qdrant in embedded local mode (approved) | Runs inside the FastAPI process, so there is no separate vector database server, and it supports the ticker and as-of date filtering we need. The index is derived data: a rebuild script can recreate it at any time from the versioned reference fund documents in the repo, for example after a document update or a redeploy. Alternatives: Chroma (similarly lightweight), FAISS (weaker metadata filtering), pgvector, Pinecone (managed, but more than this MVP needs). |
| **Memory persistence** | SQLite for local development, and persistent Neon Postgres for the deployed app (approved) | SQLite needs no setup on a laptop. Neon Postgres keeps checkpoints and long-term preferences across Render redeploys and restarts, which Render's ephemeral disk would lose. Storage stays simple: LangGraph's standard checkpointer and store interfaces, with the backend chosen by a single environment setting. Alternatives: SQLite on a paid persistent disk, Redis, or in-memory only (not acceptable, because long-term preferences must persist). |
| **Structured data** | Versioned JSON or CSV files in the repo (fictional portfolio and dated fund reference dataset; format to be confirmed in Task 3) | The data is small and fixed, and diffs are easy to review. Alternative: tables in the same database as memory. |
| **Calculation engine** | Plain Python (with pandas if needed) behind the analysis and simulation tools | Gives exact, testable arithmetic for the 100% calculation target. Alternative: asking the LLM to calculate, rejected because it is not reliable. |
| **External search** | Tavily | Built for agent search, returns clean content with source URLs, has a LangChain integration, and is suggested by the challenge. Alternatives: Exa, Brave Search API, or issuer and regulatory APIs directly (more reliable for specific fields, but more integration work). |
| **Backend and API** | FastAPI with Pydantic | Async Python, typed request and response validation, and the same Pydantic models used for tool input and output. Alternatives: Flask, or LangGraph Platform or LangServe. |
| **Observability and tracing** | LangSmith (approved) | Native tracing for LangGraph runs, tool calls, retrieval and memory, as Task 4 requires. Evaluation runs are traced too, so failing examples can be read during Task 5 error analysis. Alternatives: Langfuse, Arize Phoenix, Weights & Biases Weave. |
| **Evaluation framework** | DeepEval for qualitative evaluations, and deterministic Python checks for numerical accuracy (approved) | DeepEval covers the metrics that need judgment: contextual precision and recall, faithfulness, answer relevancy, task completion, and synthetic test data generation. Deterministic Python checks compare every calculated number against reference values, for the 100% calculation target. Code-based checks are also expected for tool trajectory and advice wording. Alternatives: Ragas, or LangSmith evaluators alone. |
| **User interface** | Responsive HTML, CSS and JavaScript chat frontend, served as static files by FastAPI (approved) | One origin and one deployment, so no CORS setup and no frontend build step. It gives full control over the phone and laptop layout. Alternatives: Vite + React, Next.js on Vercel (a second deployment), Streamlit or Chainlit (fastest to build, but less control over the phone layout). |
| **Deployment target** | Render web service (approved for the initial public deployment) | Runs a long-lived Python FastAPI process within the 30-second request budget, and deploys from GitHub. See the cold-start note below. Alternatives: Railway, Fly.io, FastAPI Cloud, Vercel (serverless function limits fit poorly with a stateful Python agent). |

**Render cold-start limitation.** Render's free instances sleep after a period of inactivity. The first request after that waits for the service to start, and loading the embedded Qdrant index adds to that time. This cold-start latency is a property of the hosting tier, not of the agent. During evaluation (Task 5), cold-start requests will be identified and reported separately from normal (warm) request latency. The P95 targets from Task 1 apply to warm requests. If cold starts disrupt evaluation runs or the demo, a paid always-on instance or a warm-up request beforehand are the options.

**Approved decisions (2026-12-19)**

| Decision | Approved choice | Clarification |
|---|---|---|
| Vector store | Qdrant, embedded local mode | No separate vector database server. The index must be rebuildable from the reference dataset. |
| Memory persistence | SQLite for local development, persistent Neon Postgres when deployed | Keep storage interfaces simple, using LangGraph's standard checkpointer and store. |
| Frontend | Responsive HTML, CSS and JavaScript chat UI served by FastAPI | — |
| Deployment provider | Render, for the initial public deployment | Document cold-start limits, and report cold-start latency separately from normal request latency. |
| Evaluation and tracing | DeepEval for qualitative evaluations, deterministic Python checks for numerical accuracy, LangSmith for tracing | — |
| Design assumptions | All four approved: preferences written on the hot path only when authorized; one response revision; summarization deferred; fund data from a dated reference dataset | The response revision must stay within the 15-step and 30-second limits. Summarization is added only if evaluation evidence shows a need. |
| Exact OpenAI chat and embedding models | **Still open:** to be chosen in Task 4 | Must fit the Task 1 latency and cost targets. |

## 2.6 Core Requirements

- **Memory component:** Short-term conversation memory comes from LangGraph checkpointing. Long-term memory is a persistent, user-scoped preference store. Both are described in 2.3 and shown in both diagrams.
- **Runs in a browser on phone and laptop:** A responsive web UI served from a public endpoint (2.5). Testing on phone and laptop is planned for Task 4.

## 2.7 Optional Items

- **LLM gateway:** Not planned for the MVP. Models are called directly through the OpenAI API.
- **MCP server:** Not planned for the MVP. All tools are native LangChain tools. Exposing `search_fund_documents` or `analyze_portfolio` as an MCP server is a possible later addition.

## Task 2 Status: ✅ Design complete and approved, not yet implemented

| Required deliverable | Section |
|---|---|
| 1. Solution in one sentence | 2.1 |
| 2. Workflow vs. agent (2–4 sentences) | 2.2 |
| 3. Harness specification: models, framework, instructions, tools, context management, memory, control flow, human-in-the-loop | 2.3 |
| 4. Agent workflow diagram and walkthrough (input, reasoning and decisions, retrieval, tools, delegation, memory reads and writes, output, human review) | 2.4 |
| 5. Infrastructure diagram with rationale and alternatives (embeddings, vector DB, observability, evals, UI, deployment, other components) | 2.5 |
| 6. Core requirements (memory, phone and laptop browser) | 2.6 |
