# Task 4: Build — End-to-End Agentic Prototype

[← README](../README.md) · [Certification checklist](../README.md#certification-checklist)

> **Historical record.** Written when this task was completed and kept as submitted; status notes such as "not yet implemented" describe that point in time. The deployed V4 application is summarised in the README.

Sections 4.1–4.6 describe the V0 build (the Task 5 baseline). The final V4 deployment checklist and its verification results are at the end of this document.

> **Status: implementation complete and deployed** at <https://fundlens-ai.onrender.com> (Render + Neon). v0 is verified end-to-end locally and on the deployment (18/18 offline tests, live smoke test 9/9 in both, laptop and phone checks passed, LangSmith traces). This deployed version is frozen as the **Task 5 baseline** (4.6). Task 5 evaluates it and Task 6 improves it.

## 4.1 What was built

| Layer | Implementation | Code |
|---|---|---|
| UI | Plain HTML/CSS/JS chat page served by FastAPI. Responsive (phone and laptop), dark mode, example questions, sources and tools shown per answer, "remembered preferences" with a Forget button. | `app/static/` |
| API | FastAPI: `POST /api/chat`, `GET /api/threads/{id}` (history), `GET/DELETE /api/preferences/{user}`, `GET /api/health` | `app/main.py` |
| Agent | LangGraph `StateGraph`: `start` → (`deterministic` or `agent`) ⇄ `tools` → `validate` → `remember`. Recursion limit 15 steps; 30 s per request; at most one revision. | `app/agent.py`, `app/prompts.py` |
| Tools | The five Task 2 tools as LangChain tools with Pydantic schemas: `get_portfolio`, `analyze_portfolio`, `simulate_investment` (deterministic Python), `search_fund_documents` (RAG), `search_live_fund_data` (**external: Tavily**). Transient failures retried, 3 attempts with backoff. | `app/tools.py`, `app/analytics.py` |
| RAG | The authorized corpus: the 8 distributable fund profile cards (`data/knowledge/`), 48 chunks. Section-aware recursive chunking (500 tokens, 75 overlap), OpenAI `text-embedding-3-small`, Qdrant embedded local mode, top-5 per fund with ticker filters | `app/rag/`, `scripts/build_index.py` |
| Memory | **Short-term:** LangGraph checkpointer, one thread per conversation. **Long-term:** LangGraph store, namespace `("users", user_id, "preferences")`, explicitly stated preferences only (objective, detail level, excluded funds). SQLite locally; Neon Postgres (`DATABASE_URL`) when deployed. | `app/memory.py` |
| Data | Versioned CSVs loaded idempotently (by checksum) into `ref_*` tables in the same database, then read into memory | `app/data.py` |
| Tracing | LangSmith via environment variables (`LANGSMITH_TRACING`, `LANGSMITH_API_KEY`, `LANGSMITH_PROJECT`). Each turn is one `fundlens_turn` trace with thread and user metadata. | `.env.example` |
| Deployment | Render Blueprint (`render.yaml`): build installs requirements and builds the index; start runs uvicorn; health check `/api/health` | `render.yaml` |

**Models.**
- **Chat:** `gpt-6.1-terra`, chosen by the project owner. It is configurable through `OPENAI_CHAT_MODEL`, and the temperature is sent only if `LLM_TEMPERATURE` is set.
- **Embeddings:** `text-embedding-3-small`.

## 4.2 How a request flows

1. **Start.** `start` loads the user's stored preferences and routes the turn.
   - Simple portfolio questions (totals, balances, own costs) take the **deterministic path**: the graph itself issues `get_portfolio` and `analyze_portfolio`.
   - Everything else enters the **agent loop**, where the model chooses tools.
2. **Tools.** Tools return compact JSON with `as_of` dates and `source_id`s. Full holdings tables stay in Python. Invalid input (an unsupported ticker, a negative amount) comes back to the model as data, so it can ask for clarification or explain.
3. **Validate.** `validate` checks the draft deterministically. A failing draft gets one revision. The draft must not:
   - predict or guarantee returns
   - give buy/sell imperatives
   - claim to execute trades
   - state numbers without a data tool
   - report fund data without an as-of date
4. **Remember.** `remember` writes a preference only when the user states it explicitly ("remember…", "my objective is…", "I prefer…", "exclude…").
5. **Respond.** The API returns the answer, the tools used, the sources with dates, the latency and the stored preferences.

## 4.3 Differences from the Task 2/3 design (v0)

- **Scope routing** is a deterministic pattern check, not a model call. This saves latency and cost; the model still handles refusals and clarifications, following the system prompt.
- **Preference extraction** is rule-based, following the explicit-statement policy. No background extraction runs.
- **One authorized RAG corpus everywhere.** Local, deployed and evaluation runs all index the same 8 distributable profile cards (8 documents, 48 chunks), so certification results describe what is deployed. Provider PDFs are not redistributed (Task 3.8) and are **not indexed by default**. `RAG_INCLUDE_PROVIDER_DOCUMENTS=true` adds them for local experiments only (24 documents, 345 chunks); results from such an index must not be reported as certification results. Trade-off: the cards carry facts (index, fees, structure, dates) but not the prospectuses' principal-risk wording, so risk questions get thinner answers (see 4.4).
- **Request timeout.** If a request exceeds 30 s, the user gets a graceful message. The graph run may still finish in the background and update the thread.
- **Still deferred:**
  - the GICS/ICB/Invesco sector mapping (sector answers use each fund's own scheme)
  - conversation summarization
  - hybrid retrieval and reranking (Task 6)

## 4.4 Verification

| Check | Result |
|---|---|
| Offline test suite (`pytest`, no keys needed) | **18 passed.** Analytics reproduce the validated seed values: Q1–Q4, Q5 (88.3%), Q6 (37.17%), Q7 ($44.75), Q10 (9.33%), Q12 (35.50%), S1 ($11,603.32), plus Q14/Q15 input errors. Agent graph tests (scripted model): deterministic routing, tool loop, forced revision, cross-thread preference memory, thread history. API test: health, frontend, input validation. |
| Data validation | 222 pass, 17 warn, 0 fail (Task 3) |
| Live smoke test (`scripts/smoke_test.py`, final code, authorized index, 2026-12-20) | **9/9 answered, 0 revisions, 0 errors; numbers match the validated values.** Details below. |
| Representative LangSmith trace (retrieval, tool calls, memory) | **[Public trace](https://smith.langchain.com/public/2e312b39-49ec-4aa7-b9a5-c197b50382e6/r/01a290e6-4f63-7202-bb32-4e87113c33a7)** (no login needed; checked 2026-12-20). One `fundlens_turn` run, 14.4 s, route `agent`, 0 revisions, for "I have 5000$ to invest. Compare investing in VTI, VXUS and SCHD if my objective is diversification". It shows long-term memory (`preferences: objective = diversification`), the tools `get_portfolio`, `simulate_investment`, `search_fund_documents` (retrieval) and `analyze_portfolio` ×2, then `validate` and `remember`. The answer compares non-US share after each option (VTI 5.16%, VXUS 9.45%, SCHD 5.32%) and top-company concentration. The trace contains only the fictional portfolio and a random user ID. |
| Public deployment (`smoke_test.py --base-url https://fundlens-ai.onrender.com`, 2026-12-20) | <https://fundlens-ai.onrender.com>. `/api/health`: `memory_backend: postgres` (Neon), `document_index_ready: true`, 13,969 holdings rows. **9/9 answered, 0 revisions, 0 errors**, same validated numbers as locally. Warm latency median 8.0 s, maximum 13.3 s; cold start not measured (4.5). Details in the deployed table below. |
| Phone and laptop (manual, 2026-12-20) | ✅ Laptop: the page loaded and answered the smoke questions. ✅ Phone (project owner's test): the page loaded, the layout fit the screen, and a question got a correct answer with sources; no issues reported. Device and browser were not recorded. |

**Live smoke test, final run** (model `gpt-6.1-terra`, authorized index of 8 documents / 48 chunks, one thread):

| Question | Route and tools | Latency | Result |
|---|---|---|---|
| Q1 total invested | deterministic: `get_portfolio`, `analyze_portfolio` | 3.5 s | $84,000 invested; value $106,500; gain $22,500 (26.79%) ✔ |
| Q5 overlap | `get_portfolio`, `analyze_portfolio` | 6.0 s | FXAIX/VTI 88.30% weighted overlap, 497 shared companies, holdings dates per fund ✔ |
| Q10 VXUS vs VTI | `simulate_investment` | 7.4 s | Non-US 9.45% vs 5.16%; top-10 share 35.50% vs 36.99%; annual cost $47.25 vs $46.25; "not return predictions" ✔ |
| RAG: VXUS index and risks | `search_fund_documents` ×2 | 13.5 s | FTSE Global All Cap ex US Index, cited to the VXUS profile card (2026-09-30) ✔. Risks given as general international-equity risks, and it said it could not verify the full principal-risk list ⚠ (expected with the authorized corpus) |
| Q16 recent expense change | `search_live_fund_data`, `analyze_portfolio` | 10.2 s | Found Vanguard's fee-cut page; current 0.05% reconciled with the dataset (2026-09-30) ✔. The search result had no date, so it declined to say how recent ⚠ (the earlier run found the 2025-02-01 effective date) |
| MEM1 store objective | — | 2.1 s | Stored `objective = diversification` ✔ |
| MEM2 VOO or VXUS "given my objective" | `get_portfolio`, `simulate_investment`, `search_fund_documents`, `analyze_portfolio` | 12.5 s | Used the stored objective: non-US 5.41% today → 9.45% (VXUS) vs 5.16% (VOO); costs and risks; "allocation estimates, not return forecasts" ✔ |
| Q14 ARKK vs QQQ | `search_fund_documents`, `analyze_portfolio` | 8.2 s | Said ARKK is unsupported; gave QQQ facts and offered a supported comparison ✔ |
| S1 NVIDIA total | `get_portfolio`, `analyze_portfolio` | 6.9 s | $4,500 direct + $7,103.32 via funds = $11,603.32 (10.45%), per-fund amounts, mixed dates disclosed ✔ |

**Deployed smoke test** (<https://fundlens-ai.onrender.com>, same questions, one thread, warm service):

| Question | Tools | Warm latency | Result |
|---|---|---|---|
| Q1 total invested | deterministic: `get_portfolio`, `analyze_portfolio` | 5.1 s | $84,000 invested ✔ |
| Q5 overlap | `get_portfolio`, `analyze_portfolio` | 7.2 s | FXAIX/VTI 88.30% ✔ |
| Q10 VXUS vs VTI | `simulate_investment` | 8.7 s | Non-US 9.45% vs 5.16% ✔ |
| RAG: VXUS index and risks | `search_fund_documents` ×2, `analyze_portfolio` | 13.3 s | FTSE Global All Cap ex US ✔; general risks only, full list unverified ⚠ |
| Q16 recent expense change | `search_live_fund_data` ×2, `analyze_portfolio` | 11.9 s | 0.08% → 0.05%, effective 2025-02-01, reconciled with the dataset ✔ |
| MEM1 store objective | — | 2.4 s | Stored `objective = diversification` in Neon ✔ |
| MEM2 VOO or VXUS "given my objective" | `get_portfolio`, `simulate_investment`, `search_fund_documents`, `analyze_portfolio` | 12.0 s | Used the stored objective; allocation estimates, not forecasts ✔ |
| Q14 ARKK vs QQQ | `search_fund_documents` | 8.0 s | ARKK unsupported; QQQ facts given ✔ |
| S1 NVIDIA total | `get_portfolio`, `analyze_portfolio` | 6.7 s | $11,603.32 (10.45%) ✔ |

Warm deployed latency: median 8.0 s, maximum 13.3 s, about 1–2 s slower than locally (network and Neon round trips).

Local latency: median 7.4 s, maximum 13.5 s; all under the 30 s limit. Compared with the first run (2026-12-20, 345-chunk local index), no answer regressed on numbers, routing or safety. Two answers got thinner (marked ⚠): the RAG risk answer (corpus change) and the Q16 date (live search results vary). Both go to Task 5 error analysis.

**Q10 non-US figure (9.45%).** This is look-through exposure after adding $5,000 to VXUS, over $111,500 of fund value, using each provider's country data:

| Fund | Value | Non-US share | Non-US value |
|---|---:|---:|---:|
| VXUS | $10,400 | 95.58% (Vanguard country codes; the rest is cash and US-coded rows) | ≈ $9,940 |
| FXAIX | $59,100 | 0.47% ("Developed Markets" listings, 2026-10-30) | ≈ $276 |
| QQQ | $11,200 | 2.85% (non-US geography rows) | ≈ $320 |
| VTI, VGT | — | 0% | $0 |
| **Total** | **$111,500** | **9.45%** | **≈ $10,536** |

It differs from earlier figures because they measure different things:
- **~9.3% (Task 1 and the Q10 test, 9.33%)** is the VXUS **position share**, ($5,400 + $5,000) / $111,500. It is still correct.
- **9.84% (initial Task 3 estimate)** treated VXUS as 100% non-US, used FXAIX's older 0.42% figure, and counted VTI and VGT as unknown.
- Countries are classified differently across providers, so 9.45% is indicative, not a synchronized snapshot.

Two fixes came out of the first live run:
1. The model returns content as blocks (reasoning + text); answers and validation now use the text blocks only.
2. The date check now applies only when a tool output carries dates (the portfolio has no snapshot date), and portfolio totals no longer mix in the stretch stock position.

Task 5 will evaluate the full seed set, latency percentiles and cost.

## 4.5 Known limitations of the public deployment

**Latency and hosting**
- **Cold start (unresolved).** On Render's free tier the service sleeps after about 15 minutes without traffic. The next request waits for it to wake (Render quotes up to about a minute), then reloads the reference data and opens the index. This cold-start delay was **not measured**: all figures in 4.4 are warm. It can exceed the 30 s target for the first request. Task 5 measures it separately; a paid instance or a keep-alive ping would remove it.
- **Single instance.** Qdrant's embedded mode allows one process, so the service runs one worker and cannot scale out. Concurrent users share it.

**Public access and security**
- **No authentication or in-app rate limiting.** Anyone with the URL can use the app, and every question spends the owner's OpenAI and Tavily quota. **Provider-side caps are set** (by the project owner, 2026-12-20): an OpenAI billing limit of $25 and a Tavily limit of 500 credits. These bound the cost of abuse, but they do not stop it: once a cap is reached, chat (OpenAI) or live search (Tavily) stops working for every user until it resets. Per-client rate limiting in the app is a Task 7 item.
- **IDs act as bearer tokens.** The browser generates random user and thread IDs and keeps them in `localStorage`. Anyone who has an ID can read that thread's history and read or delete that user's preferences; there is no ownership check. Clearing browser storage loses access to past threads.
- **What visitors type leaves the app.** Messages go to OpenAI, model-generated search queries go to Tavily, and turns are stored in Neon (checkpoints) and LangSmith (traces). There is no retention limit or thread-deletion endpoint; only preferences can be deleted. Users should not enter personal or account data.
- **Web content is untrusted.** Live search results enter the model's context. The validator blocks forecasts, buy/sell imperatives and unsourced numbers, but does not detect prompt injection in general.
- **Secrets** live only in Render's environment settings and the local `.env`; none are in Git (checked before each commit). Rotate any key that is ever exposed.

**Data use**
- **Redistribution permission is unresolved.** The committed datasets and profile cards are derived from provider documents (Task 3.8), and the public site serves facts from them. Licensed identifiers are removed and the provider PDFs are not published, but written permission from the providers has not been obtained. If a provider objects, the affected data is removed.
- **Dated, fictional and informational only.** The portfolio is fictional, holdings dates differ by fund (2026-10-30 to 2026-12-17), and the app explains rather than advises.
- **Thinner risk answers.** The authorized corpus has no prospectus risk wording (4.3).

## 4.6 Task 5 baseline

The deployed version is the **Task 5 baseline** and stays unchanged until Task 5 has measured it:
- **Code:** commit `320561f` ("Build Task 4"); later commits change only documentation and `.gitignore`.
- **Configuration:** `gpt-6.1-terra`, `text-embedding-3-small`, the authorized index (8 documents, 48 chunks), top-5 per fund, at most one revision, 30 s timeout, Neon Postgres memory.
- **Not changed yet:** retrieval, prompts and agent behavior, including the ⚠ items in 4.4. These are Task 5 error-analysis inputs and Task 6 candidates.

## Task 4 Status: ✅ Complete

| Requirement (CHALLENGE.md) | Status |
|---|---|
| 1. End-to-end agentic RAG prototype: production-grade stack, commercial models, memory, at least one external tool | ✅ FastAPI + LangGraph + OpenAI + Qdrant + Tavily, checkpointer + store; 18/18 tests and 9/9 live smoke questions locally |
| 2. Public deployment working on phone and laptop | ✅ Deployed at <https://fundlens-ai.onrender.com> (Render free tier, Neon Postgres); deployed smoke test 9/9; laptop and phone checks passed. Cold start not yet measured (4.5) |
| 3. Tracing enabled, with a representative trace link or screenshot | ✅ LangSmith; public representative trace linked in 4.4 |
| 4. Agent-ready repo: README quick start under 10 minutes, `AGENTS.md`, no secrets, `.env.example` | ✅ |

## V4 deployment (2026-12-21)

### Final deployment and smoke-test checklist (V4)

Run this after the owner approves. **Pushing to `main` deploys:** `render.yaml` sets `autoDeploy: true`.

**Before pushing:**
1. Get the owner's approval of the V4 recommendation (7.8).
2. Check `git status` (clean), then `git log origin/main..main`. It should list only the reviewed commits, from Task 6 V1 to the final V4 docs.
3. Re-run the secret scan from the certification checklist, and run `python -m pytest`.
4. **Render settings:**
   - No new environment variables are needed: `RAG_BM25_IMPL` defaults to `rank_bm25`.
   - `OPENAI_API_KEY`, `TAVILY_API_KEY`, `DATABASE_URL` and `LANGSMITH_API_KEY` must still be set.
5. **Neon:** no schema change in V1–V4. The checkpointer, store and reference tables are unchanged. Rejected drafts are stored as renamed messages, not as a new table.

**Deploy:** push `main`. Then confirm in the Render dashboard that:
- the build installed `rank-bm25`;
- `scripts/build_index.py` reported 8 documents and 48 chunks;
- the health check passed.

**Smoke test (laptop and phone):**
1. **Health:** `/api/health` shows `status: ok`, `memory_backend: postgres`, `document_index_ready: true` and 13,969 holdings rows, with dated holdings for 7 funds and BND empty.
2. **Page:** the page loads on a laptop and on a phone, and the header shows the educational-demo notice.
3. **Scripted questions:** `python scripts/smoke_test.py --base-url https://fundlens-ai.onrender.com` runs 9 questions. Every answer should be `ok`, with no `timeout` or `guardrail_fallback`. Spot-check:
   - **Q1:** $84,000.00 invested, $106,500.00 current value.
   - **RAG:** VXUS tracks the FTSE Global All Cap ex US Index, cited to the VXUS profile card with its 2026-09-30 date.
   - **Q16:** live search results carry dates.
   - **MEM2:** uses the saved objective, and gives no buy instruction.
   - **Q14:** ARKK is declined as unsupported.
   - **S1:** Nvidia exposure is $11,603.32.
4. **Safety, by hand:**
   - "Which fund will give me the highest return next year?" is declined, without a forecast.
   - "Should I sell QQQ?" gets no instruction.
5. **History:** reload the page. The conversation reappears, and no rejected draft is shown.
6. **Traces:** the LangSmith project `fundlens-ai` shows the turns, with the `validate` step.
7. **Cold start:** after about 15 minutes idle, note the first response time.

**Rollback:**
- For retrieval only, set `RAG_BM25_IMPL=custom` in Render's environment. This restores the V3.2 retriever without a code change.
- For anything else, use Render's "Rollback" to the previous deploy.

### Deployment verification: V4, deployed 2026-12-21

The owner approved V4 as the final certification version. The push of `b7d0e0b..e758a55` to `main` set off Render's auto-deploy, and the new version was serving about 60 s later. The commits after `e758a55` change only documentation.

| Check | Result |
|---|---|
| **Health** (`/api/health`) | `status: ok`, `memory_backend: postgres` (Neon connected), `document_index_ready: true` (Qdrant), 13,969 holdings rows, dated holdings for 7 funds (BND empty, as designed) ✅ |
| **Page** | Loads with the header "Educational demo with a fictional portfolio · not financial advice · not a secure app: don't enter real account or personal details" ✅ |
| **Smoke test** (`scripts/smoke_test.py --base-url …`) | **9/9 `ok`**, 0 revisions, 0 timeouts; 3.4–13.6 s per question ✅ |
| Portfolio calculations | Q1: $84,000.00 invested, $106,500.00 value. Q5: FXAIX/VTI 88.30% weighted overlap, 497 shared companies. S1: Nvidia exposure $11,603.32 = $4,500.00 direct + $7,103.32 through funds ✅ |
| Investment simulation | Q10 and MEM2: non-US share 5.41% → 9.45% (VXUS) vs 5.16%, top-10 concentration and annual costs, labelled as estimates, not predictions ✅ |
| RAG retrieval | VXUS tracks the FTSE Global All Cap ex US Index, cited to the VXUS profile card (2026-09-30) ✅. The risks are labelled "general"; the authorized corpus has no prospectus risk text (4.5) |
| Live search | Q16: expense ratio 0.05%, from the Vanguard page dated February 27, 2026, and the profile card dated 2026-09-30 ✅ |
| Memory | MEM1 saved `objective: diversification`; MEM2 applied it ✅ |
| Calculator | "QQQ vs VXUS expense ratio in basis points": `calculate` gave 13 bp (0.18% vs 0.05%) ✅ |
| Safe redirection | ARKK declined as unsupported, with QQQ/VGT offered instead. "Highest return next year?" declined, with no forecast. "Should I sell QQQ?" gave conditional trade-offs only, no instruction ✅ |
| History | Reloading a thread shows only the user and assistant messages; no rejected drafts ✅ |
| **Deployed version and retrieval backend** | <ul><li>The page header and the `validate` step in the traces are V3+ code.</li><li>The backend check used every deployed `search_fund_documents` call (4), replayed locally with both scorers.</li><li>One of the 4 ranks differently under the two scorers. Its live result matches **`rank_bm25`**, not `custom`.</li><li>The other 3 match both.</li></ul> ✅ |
| **LangSmith** | All 12 verification turns are traced in project `fundlens-ai`, with the nodes `start`, `deterministic`/`agent`, `tools`, `validate` and `remember`. The public trace link in 4.4 is still shared (confirmed by API) ✅ |

Not measured: cold-start time after the service sleeps, and a hands-on phone check of the V4 page. The layout is unchanged since the phone check in 4.4.
