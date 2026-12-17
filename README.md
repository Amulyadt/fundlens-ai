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

TODO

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