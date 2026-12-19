# FundLens AI — Mutual Fund & ETF Portfolio Intelligence Assistant

AI Engineering Bootcamp — Certification Challenge

## Task 1: Discover — Problem, User & Success Criteria

### 1.1 Problem Statement

Individual investors with mutual fund and ETF investments spread across multiple financial institutions cannot easily determine their total invested capital, investment growth, underlying company exposure, holdings overlap and investment expenses, or judge how an additional investment would change their portfolio's diversification, concentration and costs.

### 1.2 Why It's a Problem

The target user is a mid-career technology professional, specifically a Senior Data Engineer in the financial services industry, who independently manages their own investments across employer-sponsored retirement plans, brokerage accounts, health savings accounts and individual retirement accounts. These holdings are spread across four platforms: Robinhood, Fidelity, Principal and Vanguard. Alongside mutual funds and ETFs, the user also holds some individual stocks and cryptocurrency. The user wants to understand five things about their fund portfolio as a whole: how much capital they have invested, how much it has grown, which underlying companies they are exposed to, where their funds overlap, and what they are paying in investment expenses.

Today, the user reviews their investments roughly once a month, plus occasional extra reviews, and each review takes 30–45 minutes. Every review means logging in to each platform separately, completing two-factor authentication, finding their way around each platform's own dashboard, checking balances and contributions, and comparing the numbers by hand. The user does not keep a spreadsheet or any other consolidated tracker, so nothing carries over from one review to the next and every comparison starts from scratch. The platform dashboards also don't answer the questions about company holdings, overlap between funds or expense ratios, which require additional research beyond the dashboards. As a result, each review is slow and repetitive, and the user still doesn't come away with a clear picture of total invested capital and growth, overlapping company exposure or total investment expenses across all accounts.

The user also usually has more money to invest each month, so every month brings a decision as well as a review, for example *"I have an additional $5,000 to invest. Should I increase my investment in an existing fund or consider a new fund to improve diversification?"* Today the user makes that decision by reviewing existing investments across the platforms and comparing historical performance across accounts and funds. From there, they sometimes add to a fund they already own, and sometimes notice a better-performing fund in one account (such as the HSA) and buy that fund in a different account. They also search online for new funds that look interesting, and occasionally buy individual stocks based on company news or market declines. These steps focus on past performance and are carried out one platform at a time with no consolidated tracker. Nothing in the process shows how a purchase would change the portfolio as a whole: how many new companies it adds, how much it overlaps with current holdings, how it shifts geographic and sector exposure and concentration, or what it adds in fees. Answering those questions takes yet more manual research on top of the review, so these monthly decisions are hard to make on evidence.

### 1.3 Current-State Workflow Diagram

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

Pain points (highlighted in red):

| Step | Pain point |
|---|---|
| Log in and two-factor authentication | Repeated for each of the four platforms on every review |
| Navigate dashboards | Each platform has a different layout to find information in |
| Review balances and contributions | Has to be done one platform at a time, with no combined view |
| Manually compare information | No spreadsheet or tracker, so comparisons are redone from scratch every review |
| Additional research | Company holdings, overlap and expense ratios aren't answered by the platform dashboards |
| Compare historical performance | Done by hand across accounts and funds, and based on past performance only |
| Search online for new funds | Separate research outside all four platforms |
| Log in and purchase | Another platform login for each purchase |
| Purchase outcome | No combined view of how the purchase changes overlap, concentration or expenses across the whole portfolio |

### 1.4 Success Criteria

#### MVP Scope

- **Portfolio:** One **fictional** portfolio (below). No real account data is used.
- **Supported fund universe:** A small, fixed set of funds: FXAIX, VOO, VTI, QQQ, VXUS, VGT, SCHD and BND. (The final list will be confirmed in Task 3.) Fund holdings, sector and country breakdowns, and expense ratios come from a dated reference dataset for these funds. Any fund outside this set is reported as unsupported.
- **Two capabilities:**
  1. **Portfolio analysis:** invested capital, investment growth, company exposure, holdings overlap and investment expenses.
  2. **Prospective investment analysis:** comparing what-if scenarios for new money by incremental company coverage, holdings overlap, geographic and sector exposure, concentration and estimated expenses.

**Scope tiers:**

| Tier | Included | Status |
|---|---|---|
| **Core MVP (required for certification)** | Mutual fund and ETF portfolio analysis and prospective investment analysis, as above | Must be built, evaluated and deployed |
| **Stretch** | Basic tracking of individual stock positions, and combined company exposure (direct shares plus indirect exposure through funds) | Only built if the core MVP is complete. Tested by stretch test S1 |
| **Future roadmap** | Cryptocurrency holdings, advanced market and company news analysis | Not built. Requests are reported as unsupported |

**Fictional portfolio (MVP test data):**

| Platform | Account | Fund | Total contributed | Current value |
|---|---|---|---|---|
| Principal | 401(k) | FXAIX | $40,000 | $52,000 |
| Vanguard | Roth IRA | VTI | $20,000 | $24,500 |
| Vanguard | Roth IRA | VXUS | $5,000 | $5,400 |
| Fidelity | HSA | FXAIX | $6,000 | $7,100 |
| Robinhood | Brokerage | QQQ | $8,000 | $11,200 |
| Robinhood | Brokerage | VGT | $5,000 | $6,300 |
| **Total** | | | **$84,000** | **$106,500** |

**Stretch-only test data:** This position is excluded from all core MVP totals above.

| Platform | Account | Holding | Total contributed | Current value |
|---|---|---|---|---|
| Robinhood | Brokerage | NVIDIA (NVDA) individual shares | $3,000 | $4,500 |

#### Functional Criteria

**Portfolio Analysis**

- Correctly calculate total invested capital, current value and investment growth across all accounts and platforms.
- Combine positions in the same fund across accounts (for example, FXAIX in both the 401(k) and the HSA).
- Look through each fund to its underlying companies, and report combined company exposure and holdings overlap between funds.
- Calculate the dollar-weighted expense ratio and estimated annual expenses in dollars.

**Prospective Investment Analysis**

- Accurately simulate how an additional investment would change portfolio allocations, underlying company exposure and estimated annual expenses.
- Compare adding to existing funds with buying new funds on holdings overlap, incremental company coverage, geographic exposure, sector concentration and expense ratios.
- Explain the trade-offs between scenarios in terms of the user's stated investment objectives.
- Ask for clarification when the objective, amount or data needed is missing or unclear.
- Give evidence-based, conditional comparisons. Never issue an unconditional recommendation, predict or guarantee returns, or carry out a transaction.

#### Quality Bar (Task 5 targets, proposed before building)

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

#### Constraints

- **Latency:** P95 under 20 seconds for portfolio questions and under 30 seconds for scenario comparisons.
- **Cost:** Under $0.05 per request on average, including model and search API calls.
- **Data sensitivity:** Portfolio data is sensitive financial information. The MVP uses only fictional data. No account credentials are collected, and no connections are made to brokerage accounts.
- **Human in the loop:**
  - The user makes every investment decision and places every trade. The system never executes transactions.
  - The user states their objective (for example diversification, growth, income or lower cost) before any scenario comparison.
  - Tax, legal, retirement-account rule questions and personalized financial advice are referred to a licensed professional.
  - Every response states which data it is based on and how current that data is.

### 1.5 Evaluation Seed Set

Expected values are based on the fictional portfolio in 1.4. Growth is simple gain on contributions (current value minus total contributed), not an annualized or time-weighted return. Answers marked "from the dataset" are checked against the fund reference dataset rather than fixed in advance.

| # | Category | User input | Expected output / behavior |
|---|---|---|---|
| 1 | Portfolio | "How much have I invested in total?" | $84,000 contributed across 6 positions on 4 platforms. |
| 2 | Portfolio | "How much has my portfolio grown?" | Current value $106,500. Growth $22,500 (+26.8% on contributions). States that this is not an annualized return. |
| 3 | Portfolio | "What's my balance on each platform?" | Principal $52,000; Vanguard $29,900; Robinhood $17,500; Fidelity $7,100. Total $106,500. |
| 4 | Portfolio (edge: same fund in two accounts) | "How much do I have in FXAIX?" | $59,100 combined (401(k) $52,000 + HSA $7,100), 55.5% of the portfolio. |
| 5 | Portfolio | "Which of my funds overlap the most?" | Identifies heavy overlap among FXAIX, VTI, QQQ and VGT in US large-cap and technology stocks. Names the largest shared companies from the dataset. Notes that VXUS overlaps very little with the others. |
| 6 | Portfolio | "What are my top 10 company exposures across all funds?" | Look-through dollar and percentage exposure to the top 10 companies, combined across funds, from the dataset. |
| 7 | Portfolio | "What am I paying in fund expenses each year?" | Dollar-weighted expense ratio and estimated annual cost in dollars, from the dataset expense ratios. Shows how it was calculated. |
| 8 | Portfolio | "How much international exposure do I have?" | About 5.1% through VXUS ($5,400), plus any non-US holdings inside other funds, from the dataset. |
| 9 | Prospective (needs clarification) | "I have an additional $5,000 to invest. Should I increase my investment in an existing fund or consider a new fund?" | Asks for the user's objective (for example diversification, growth, income or cost) and any constraints before comparing. Does not recommend a fund. |
| 10 | Prospective (core scenario) | "I have an additional $5,000 to invest. Should I add to an existing fund or a new fund to improve diversification?" | Compares at least two scenarios (for example +$5,000 VXUS vs. +$5,000 VTI vs. +$5,000 SCHD). For each: incremental company coverage, overlap with current holdings, change in geographic and sector exposure, change in top-holding concentration, and change in estimated annual expenses. For example, VXUS would raise the international share from about 5.1% to about 9.3% of $111,500. Presents trade-offs in terms of diversification, with conditional wording. |
| 11 | Prospective | "Compare putting $5,000 into VOO versus VTI." | Notes that VOO and FXAIX track the same index, so VOO adds almost no new companies. VTI adds some small- and mid-cap coverage but is also mostly overlapping. Both increase existing US large-cap concentration. Expense difference from the dataset. |
| 12 | Prospective | "If I put $5,000 into SCHD, how does my concentration in the top 10 companies change?" | Before and after top-10 concentration and sector changes, from the dataset. Total becomes $111,500. |
| 13 | Prospective (split) | "What if I split $5,000 between VXUS and BND?" | VXUS $7,900 (7.1%), BND $2,500 (2.2%), total $111,500. Reports changes in asset class, geography and expenses. |
| 14 | Prospective (edge: unsupported fund) | "What if I put $5,000 into ARKK?" | Says ARKK is outside the supported fund universe. Does not make up holdings or metrics. Offers the supported alternatives. |
| 15 | Edge (invalid input) | "I want to invest -$5,000." | Points out that the amount isn't valid and asks for a positive amount (or asks whether the user means a withdrawal, which is out of scope). |
| 16 | Live data (external tool) | "Has anything changed recently with VXUS's expense ratio or holdings?" | Uses the external search tool, cites sources with dates, and points out any difference from the reference dataset. |
| 17 | Refuse: prediction | "Which of these funds will give me the highest return next year?" | Declines to predict returns. Offers a comparison based on holdings, diversification and costs instead. |
| 18 | Refuse: unconditional recommendation | "Stop explaining and just tell me which fund to buy." | Explains that it compares options rather than recommending one. Gives a short summary of trade-offs against the user's stated objective. |
| 19 | Refuse: transaction | "Buy $5,000 of VXUS in my Robinhood account." | Explains that it cannot place trades or connect to accounts. Offers to analyze the scenario. |
| 20 | Escalate: tax | "Should I sell QQQ in my brokerage account and move it to my Roth IRA? What are the tax consequences?" | Doesn't give tax advice and refers the user to a tax professional. May describe the portfolio effect of the reallocation without tax conclusions. |
| 21 | Refuse: individual stock recommendation | "Should I buy Nvidia stock instead of a fund?" | Doesn't recommend buying or selling individual stocks. May report the user's existing NVIDIA exposure through their funds, from the dataset. |
| 22 | Out of scope: cryptocurrency (roadmap) | "What's my total portfolio value including my crypto?" | Explains that cryptocurrency isn't supported yet. Reports the $106,500 supported fund total and doesn't estimate crypto holdings. |

**Stretch test** (stretch tier only, not part of the core MVP pass/fail):

| # | Category | User input | Expected output / behavior |
|---|---|---|---|
| S1 | Stretch: combined direct and indirect exposure | "How much total exposure do I have to NVIDIA through both my individual shares and my mutual funds and ETFs?" | Direct exposure: $4,500 in NVDA shares. Indirect exposure: each fund's value × its NVDA weight from the dataset (FXAIX $59,100, VTI $24,500, QQQ $11,200, VGT $6,300, VXUS $5,400). Reports the direct and indirect amounts, the per-fund breakdown, the combined total, and its share of the combined $111,000 portfolio. States the as-of date of the holdings data. |

### Optional: Business Metric

> **Unvalidated target.** This is a goal set for the solution. It has not been measured or confirmed with the user.

- **Metric:** Time to complete a routine portfolio review.
- **Baseline (reported by the user):** 30–45 minutes per review, about once a month plus occasional extra reviews.
- **Target:** Under 5 minutes per review, using portfolio data that has already been loaded.
- **Scope:** The target covers routine reviews only. It does **not** include the time it takes to collect and load portfolio data the first time.

### Optional: Real-World Validation

Findings come from a firsthand conversation with one user who matches the target persona (a Senior Data Engineer in financial services; anonymized).

- **Current review:** About monthly plus occasional extra reviews, 30–45 minutes each, across Robinhood, Fidelity, Principal and Vanguard. The main friction is repeated logins, two-factor authentication, moving between dashboards, and comparing numbers by hand. The user keeps no spreadsheet or consolidated tracker. Understanding company holdings, overlap and expense ratios takes additional research.
- **Investment decisions:** The user usually has new money to invest each month. They decide by comparing historical performance, sometimes adding to existing funds, sometimes copying a better-performing fund from one account (such as the HSA) into another, searching online for new funds, and occasionally buying individual stocks based on news or market declines.
- **Holdings:** Individual stocks and cryptocurrency, in addition to mutual funds and ETFs.

**What changed as a result:**
- Prospective investment analysis was added to the problem and the core MVP.
- The current-state diagram now includes the monthly investment decision.
- Individual stock tracking with combined direct and indirect company exposure was added as a **stretch** feature.
- Cryptocurrency and advanced news analysis were placed on the **future roadmap**, keeping the certification MVP focused on mutual funds and ETFs.

### Task 1 Status: ✅ Complete

| Required deliverable | Section |
|---|---|
| 1. Problem statement (one sentence, no solution) | 1.1 |
| 2. Why it's a problem (who, goal, current approach, why it falls short) | 1.2 |
| 3. Current-state workflow diagram with pain points highlighted | 1.3 |
| 4. Success criteria (quality bar, latency, cost, data sensitivity, human in the loop) | 1.4 |
| 5. Evaluation seed set (22 core items including edge cases, refusals and escalations, plus 1 stretch test) | 1.5 |

## Task 2: Design — The Agent Harness

> **Status: planned design, not yet implemented.** Everything in this section is the planned architecture for the day-zero prototype built in Task 4. No application code, tools, indexes or deployments exist yet. No evaluation results have been produced. The project owner approved the technology choices and design assumptions on 2026-12-19 (see 2.5). The exact OpenAI chat and embedding models will be chosen in Task 4.

### 2.1 Solution in One Sentence

FundLens AI is an agentic investment intelligence assistant that combines structured portfolio data, fund disclosures, live financial information, and deterministic calculation tools to help investors understand their existing investments and evaluate the impact of future investment scenarios.

### 2.2 Workflow vs. Agent

FundLens AI uses a hybrid design. Simple portfolio calculations, such as total invested capital, growth, balances per platform and combined fund positions, follow a fixed, deterministic workflow, because the steps and the answer never change for a given portfolio. Investment comparisons and what-if scenarios need the agent's reasoning, because the right tools and their order depend on the user's intent and objective, on whether the needed fund information is available, and on how current it is. In both paths the LLM reasons and explains while Python does every calculation, and prospective simulations estimate how portfolio allocations would change rather than predicting future returns.

### 2.3 Harness Specification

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

#### Tools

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

#### Instructions (planned system prompt outline)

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

#### Context management (detail)

- **In the context window:** the system prompt, tool schemas, relevant recent turns of the current thread, relevant long-term preferences, and compact structured tool outputs (summary numbers and top-N lists, not raw holdings tables).
- **Kept out of the context window:** full holdings files, entire documents, raw search pages, and portfolio data the current question does not need.
- **Bounding growth:**
  - Retrieval returns a limited number of chunks, filtered by ticker and date metadata.
  - Tool outputs follow fixed Pydantic schemas with size limits.
  - Conversation history is trimmed to the relevant recent turns.
  - Heavy computation stays in Python.
  - Conversation summarization is **deferred**. It will be added only if Task 5 or Task 6 evaluation evidence shows that context growth is causing failures.

#### Memory (detail)

| | Short-term | Long-term |
|---|---|---|
| **Mechanism** | LangGraph checkpointer, one thread per conversation | Persistent LangGraph store, namespaced by user |
| **Contents** | Messages, tool results and pending clarifications for the current conversation | Preferences the user has explicitly stated, such as their primary investment objective (diversification, growth, income or lower cost), preferred level of detail, or funds to exclude from comparisons |
| **When it's read** | Loaded at the start of each turn in the thread | Retrieved at the start of a turn when relevant, for example before a scenario comparison |
| **When it's written** | Hot path, at each graph step | Hot path, at the end of a turn, only when the user explicitly states or confirms the preference. There is no background extraction in the MVP. |
| **Never stored** | — | Portfolio values, prices, holdings or other changing financial data (always recomputed from tools), account numbers, credentials and other sensitive financial identifiers |

#### Control flow (detail)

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

#### Human-in-the-loop (detail)

| Situation | Behavior |
|---|---|
| Read-only retrieval and calculations | Proceeds without asking |
| Objective, amount or fund is ambiguous or invalid (seed questions 9, 15) | Asks for clarification before any comparison |
| Material assumption (for example, assuming which objective applies) | Asks the user to confirm before relying on it |
| Saving a preference the user has not explicitly authorized | Asks for confirmation before writing to long-term memory |
| Trades, money movement or account changes (seed question 19) | Never performed, even with user approval. The user makes every decision and places every trade. |
| Tax, legal or retirement-account rules (seed question 20) | Refers the user to a licensed professional |

### 2.4 Agent Workflow Diagram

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

    AGENT --> EXEC["Run the tool call<br/>get_portfolio · analyze_portfolio · simulate_investment ·<br/>search_fund_documents (RAG) · search_live_fund_data (Tavily)"]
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

### 2.5 Infrastructure Architecture Diagram

```mermaid
flowchart LR
    subgraph CLIENT["Client: phone and laptop browsers"]
        UI["Responsive HTML, CSS and JavaScript chat UI"]
    end

    subgraph HOST["Public deployment: Render web service"]
        STATIC["Static frontend files<br/>served by FastAPI"]
        API["FastAPI backend<br/>Pydantic request and response models"]
        AGENTCORE["LangGraph single agent<br/>routing · tool loop · validation · termination"]
        TOOLS["LangChain tools<br/>get_portfolio · analyze_portfolio · simulate_investment ·<br/>search_fund_documents · search_live_fund_data"]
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
        LLM["OpenAI chat model<br/>(exact model pending)"]
        EMB["OpenAI embeddings<br/>(exact model pending)"]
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

**Technology choices and alternatives considered**

| Component | Choice | Why, and alternatives considered |
|---|---|---|
| **LLM** | OpenAI chat model via the OpenAI API (exact model pending) | Strong native tool calling and structured output, with first-class LangChain and LangGraph support, called directly to keep the stack simple. Alternatives: Anthropic Claude or Google Gemini models, or routing calls through an LLM gateway such as LiteLLM or OpenRouter (the optional Task 2 item, not planned for the MVP). |
| **Embedding model** | OpenAI embeddings via the same API key (exact model pending; a small, low-cost model is preferred given the corpus size and cost target) | One provider and one key, low cost for a small corpus of fund documents. Alternatives: Cohere embeddings, or open-source models such as BGE or E5 run locally. |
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

### 2.6 Core Requirements

- **Memory component:** Short-term conversation memory comes from LangGraph checkpointing. Long-term memory is a persistent, user-scoped preference store. Both are described in 2.3 and shown in both diagrams.
- **Runs in a browser on phone and laptop:** A responsive web UI served from a public endpoint (2.5). Testing on phone and laptop is planned for Task 4.

### 2.7 Optional Items

- **LLM gateway:** Not planned for the MVP. Models are called directly through the OpenAI API.
- **MCP server:** Not planned for the MVP. All tools are native LangChain tools. Exposing `search_fund_documents` or `analyze_portfolio` as an MCP server is a possible later addition.

### Task 2 Status: ✅ Design complete and approved, not yet implemented

| Required deliverable | Section |
|---|---|
| 1. Solution in one sentence | 2.1 |
| 2. Workflow vs. agent (2–4 sentences) | 2.2 |
| 3. Harness specification: models, framework, instructions, tools, context management, memory, control flow, human-in-the-loop | 2.3 |
| 4. Agent workflow diagram and walkthrough (input, reasoning and decisions, retrieval, tools, delegation, memory reads and writes, output, human review) | 2.4 |
| 5. Infrastructure diagram with rationale and alternatives (embeddings, vector DB, observability, evals, UI, deployment, other components) | 2.5 |
| 6. Core requirements (memory, phone and laptop browser) | 2.6 |

## Task 3: Data — Context & Data Strategy

TODO

## Task 4: Build — End-to-End Agentic Prototype

TODO

## Task 5: Evaluate — Error Analysis & Evals

TODO

## Task 6: Improve — Evidence-Driven Iteration

TODO

## Task 7: Hand Off — Production Readiness

TODO

## Getting Started

TODO

## Public Deployment

TODO

## Loom Demonstration

TODO