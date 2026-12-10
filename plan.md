# ClaimVeritas — Goal-Based Implementation Plan

> **Execution document for Codex and the project team**  
> Project: *ClaimVeritas — An Agentic Claim Verification System with Traceable Citations*  
> Source of requirements: *ClaimVeritas Revised Proposal*, FAST-NUCES Karachi, Agentic AI semester project  
> Priority: **Complete the original evaluated, reproducible MVP. No date-based scheduling applies.** Preserve the working demonstration.  
> Team: **Muhammad Abbas, Muhammad Sabeeh, Zaid bin Naveed**  
> Hard budget ceiling: **US$100**  
> State: **Admission-v3 execution closed. 20/20 saved, 20 valid completions, 0 failed and 0 unexecuted. Mock mode restored. Target comparisons and original human-reference limitations remain explicit. Recording, independent reproducibility evidence and owner release review remain. See evaluation/results/admission-v3/README.md.**

**Final GitHub delivery authorization, 5 December 2026:** the owner approved
publication of the verified project and confirmed Actions is covered by free
allowance or a $0 spending limit. Release preparation is isolated on
release/claimveritas-v1.0; original owner README/tmp/raw-review work is preserved.
No model requests, repository CI-setting changes, history rewrites or direct
default-branch overwrite are authorized. The subsequent owner continuation
approved the presented smoke-test startup-only correction; workflow triggers,
permissions, runner and provider-disabled flags remain unchanged. Final PowerPoint/PDF, notes and demo handoff are
under final-presentation/. See docs/release-verification.md for actual checks,
publication status and remaining manual academic/submission tasks.

**Final authorized presentation enhancement, 5 December 2026:** /showcase is a
read-only interactive research portal over the authentic admission-v3 archive.
Evaluated application checkpoint **62e64cf** remains unchanged. The new route
includes real saved results/traces, architecture and workflow inspectors, measured
dashboard, quotation illustration, Q&A and explicit limitations. Local Docker,
frontend checks and browser/offline-archive verification are documented in
docs/showcase-verification.md. Final startup, submission and release instructions
are in docs/showcase-handoff.md. This enhancement does not satisfy the remaining
human-reference or missed performance criteria and does not authorize further
development, paid inference or publication.

**Owner-approved evaluation-method amendment, 4 December 2026:** the original
three-human staffing is unavailable. Preserve independent-human-v2 historically;
use separately versioned ai-assisted-human-validated-v1 for the final path: two
blind AI candidates plus actual owner inspection/approval of every reference.
Do not fabricate human authorship. The reference set must be transparently labelled
AI-assisted/human-validated and frozen before a separately authorized benchmark.
Original selection counts, G4, audited paths, production workflow and scoring
requirements remain; material candidate revisions still require owner adoption.
See `docs/g8-ai-assisted-protocol.md` and `evaluation/review-ai-v1/README.md`.
No reviewer/benchmark provider request is authorized by this amendment.

**Current owner-selected evaluation method, 4 December 2026:** the earlier
AI-assisted human-validation staffing path is also impractical. Preserve it and
independent-human-v2 unchanged. Use dual-model-ai-exploratory-v1 with provenance
ai_annotated_exploratory_not_human_validated: source-grounded AI adjudication,
exact source/span/path validation and a frozen reference set before real inference.
No human READ or inspection is claimed. Original independent-human reference
requirements remain unmet; final metric is agreement with AI labels, not verified
legal accuracy. See evaluation/exploratory-v1/README.md and
docs/g8-exploratory-execution.md for actual prepared manifests and execution gates.

## 0. Instructions to Codex — read this first

This is an **executable delivery plan**, not an invitation to generate the whole codebase in one pass. Work goal by goal. The objective is a tested, reproducible MVP, not a polished-looking repository with untested features.

**Current owner priority override, 3 December 2026:** complete all unblocked original
MVP implementation and delivery work continuously. The prior presentation deadline
and date-based scheduling are superseded. Preserve existing accepted work and the
working demonstration. Independent human annotation/adjudication, material dataset
revision, fresh credit/account evidence, paid calls, pushes/CI and destructive
operations remain separately gated. Presentation readiness alone is not completion.
See `docs/final-requirements-audit.md` for every original criterion and
`docs/final-mvp-verification.md` for current evidence and remaining gates.

1. **First inspect the repository.** Read this file, the proposal if present, `README.md`, existing code, tests, environment templates and git status. Preserve existing work. Do not blindly reinitialize a nonempty repository.
2. **Find the next unblocked goal** in Section 5, identify its tasks, and explain the specific files/contracts to change before implementing. Parallel work is allowed when interfaces are agreed.
3. **Use vertical slices.** At the end of each goal, demonstrate the promised behavior, run its tests, and confirm the exit gate. Implement useful functionality over scaffolding for its own sake.
4. **Keep this plan truthful.** Change `[ ]` to `[x]` only after the criterion is verified. Add brief evidence (test command/output summary, artifact path, date) to the execution log in Section 11. Do not erase failed checks.
5. **Make small, reviewable commits/PRs.** Never overwrite teammates' files, discard dirty changes, rewrite shared history, or make destructive DB changes without a migration and a backup/rollback path.
6. **Ask for a decision** if it affects source edition, cost, credentials, security exposure, scope, or deadline. Otherwise choose the simplest approach consistent with this document and record the decision in `docs/decisions.md`.
7. **Treat external LLM output as untrusted.** Validate structured output; do not execute generated code/SQL; never present an unverified quotation or fabricate a source link.
8. **Avoid unnecessary framework expansion.** No new vector DB, graph DB, scraping framework, MCP server, autonomous multi-agent swarm, production auth system, or additional corpus during the MVP unless the team explicitly approves a scope change.
9. **Keep an offline test path.** Unit and integration tests must not require a live model API or network; mock the hosted model for deterministic testing. Record integration tests that actually contact the model separately.
10. **Report completion honestly.** A goal is `DONE` only when its acceptance checks pass, its documentation is updated, and its output works in the integrated application. If blocked, document the blocker and move only to independent work.

### Status conventions

- `[ ]` Not done; `[x]` verified complete. Use `BLOCKED` with an explanation when relevant.
- **P0:** blocks the 30-day MVP; **P1:** required for final submission; **P2:** optional only after all P0/P1 gates pass.
- Goal IDs (`G0`–`G9`) and acceptance criteria are stable references for issues, commits and Codex prompts.
- Owners are **accountability assignments from the proposal**, not restrictions on collaboration.

## 1. Product mission and non-negotiable constraints

**Mission:** A user submits a short regulatory claim. ClaimVeritas decomposes it if necessary, searches a **versioned official EU AI Act corpus**, follows relevant explicit cross-references, assesses the evidence, and returns a **reviewable verdict with exact source-backed quotations and locations**. Ambiguous or conflicting cases receive a human-review flag. It is research/decision support, **not legal advice or compliance certification**.

### MVP user journey

1. Enter one sentence or a short paragraph (start with **1–5 atomic claims**, and make the configured limit visible).
2. Validate input; show each atomic claim and its individual result.
3. Retrieve text using **PostgreSQL lexical search + FastEmbed semantic search + Reciprocal Rank Fusion (RRF)**.
4. Follow **checked, explicit** article/paragraph/annex references for **at most two hops**.
5. Extract evidence spans from stored source text and **verify every displayed quotation deterministically**.
6. Use a hosted LLM to assess whether the verified evidence supports, contradicts, is mixed, or is insufficient for each claim.
7. Allow **at most one query reformulation and retry per atomic claim** if evidence is weak; end with a bounded verdict/abstention.
8. Show outcome, precise citation, evidence text, retrieval path, and review state; allow a local reviewer to save an override and note.

### Hard scope boundaries

| In scope | Explicitly out of scope for MVP |
|---|---|
| One fixed, English-language official EU AI Act edition, with selected articles and annexes | Live web search/crawling, arbitrary document upload, second corpus |
| Short user inputs; structured atomic claims | Long-document QA, OCR, translation, multilingual search |
| Hybrid retrieval; 1–2 hop references; verified quotes | Large knowledge graph or separate graph database |
| LangGraph with one retry and human-review recording | Open-ended agent loops or complex approval workflow |
| Local Docker deployment and optional inexpensive demo host | Production SaaS, accounts/RBAC, public reviewer access |
| Evaluation on a frozen 20-claim set | Claiming legal accuracy/generalization from 20 samples |
| Standard request/response JSON API | Public third-party API product, streaming, MCP server, graph visualization |

### The critical trust boundary

**Quote integrity ≠ correct legal interpretation.** A source-span check proves only that words exist at specified offsets. The LLM's *entailment judgment* can still be wrong. Keep these as separate checks, separate fields, and separate evaluation measures. Do not label an answer "verified true" merely because its quotation passed validation.

## 2. Definition of done — the finish line

The project is not complete until **all** of these are true:

- [ ] **D1:** `docker compose up --build` (or one documented equivalent) starts Postgres/pgvector, FastAPI and frontend on a clean team laptop with a configured `.env`.
- [x] **D2:** An idempotent ingestion command creates a versioned EU AI Act subset, stable section IDs, raw text, embeddings and checked reference edges; re-running it does not duplicate records. **Verified G2:** frozen source/vector inventory and zero-insert rerun, rechecked unchanged in G3.
- [x] **D3:** A query returns ranked lexical, semantic and fused results, with stable section IDs and inspectable reference paths. **Verified G3/G7:** backend, container and integrated API/UI execution; see `docs/g3-verification.md` and `docs/g7-verification.md`.
- [x] **D4:** Tests demonstrate **100% integrity of all displayed quotations**: each output quote equals `raw_text[start:end]` for its section, with matching source metadata; invalid proposals never reach the UI. **Verified G4/G7:** adversarial unit/API/render checks and 18/18 quotes in eight integrated development probes. G8 benchmark measurement remains separate.
- [x] **D5:** LangGraph demonstrably decomposes, retrieves, traverses, verifies, assesses, optionally retries once, and terminates, including timeout/failure cases. **Verified G5/G7 and 3 December live web smoke:** actual normal frontend/OpenAI/G3/audited references/G4/assessment/persistence/read-back; bounded reformulation and failure/deadline cases covered by the 786-test comprehensive regression. This one live development case does not establish benchmark accuracy; see `docs/live-web-smoke-2026-12-03.md`.
- [x] **D6:** The web UI supports input, loading/errors, individual claim results, source evidence, provenance paths, and a reviewer decision/note. **Verified G6/G7:** renderer regressions and actual browser submissions, saved URL reload and reviewer override.
- [x] **D7:** Results and reviews are persisted without changing the original machine verdict; review access is appropriate for a local/student demo. **Verified G6/G7:** append-only reviews, local loopback configuration and exact result/review reload after DB/API/frontend restarts.
- [x] **D8:** Automated tests and a manual end-to-end smoke run pass without exposing secrets. **Verified G7:** 246 full backend tests, frontend/static/contract checks, eight HTTP probes, five browser scenarios and credential-signature scan; see `docs/g7-verification.md`.
- [x] **D9:** A **frozen 20-claim benchmark** and evaluation script produce real counts, confusion matrix, retrieval@5, insufficient-evidence recall, quote integrity, tool success, review rate and latency.
- [x] **D10:** Measured results are compared honestly with proposal targets; misses and limitations are documented, not edited out.
- [x] **D11:** README, setup steps, environment template, architecture diagram, sample claims, known limitations and budget record are complete.
- [ ] **D12:** A reliable local demo, short screen recording and final university presentation/report are prepared for final submission. Demo/assets/content are prepared in the sprint; recording, final slide/report assembly and team rehearsal remain explicit human tasks.

### Proposal targets — targets, not promised results

| Metric | Initial target | Unambiguous reporting rule |
|---|---:|---|
| Displayed quotation integrity | **100%** | Number of rendered evidence quotes passing exact raw-text/offset validation divided by all rendered evidence quotes; zero rendered quotes is **N/A**, not success |
| Verdict agreement | **≥70%** | At least **14/20** correct against frozen gold labels; show all outcomes and confusion matrix |
| Evidence retrieval@5 | **≥75%** | Denominator = claims **with a labelled gold evidence section** (exclude truly insufficient/out-of-corpus cases). If 15 cases are eligible, at least **12/15** must hit in the top five initial fused results; report excluded cases separately |
| Insufficient-evidence recall | **≥80%** | At least **4/5** designated out-of-corpus cases classified `INSUFFICIENT_EVIDENCE` |
| Tool execution success | **≥90%** | Successful validated calls / all attempted calls in a defined repeatable tool test run |
| Review rate and latency | Report actuals | Review count, percent flagged, p50/p95 wall time and number of failed/timeout runs |

**Evaluation nuance:** The proposal's **six supported / four contradicted / five multi-hop / five insufficient** are *20 case-selection buckets*. "Multi-hop" describes retrieval difficulty, **not a verdict class**. Every case also needs its own `gold_verdict` and `requires_cross_reference` metadata. State how `NEEDS_REVIEW`/abstentions are scored; for strict verdict accuracy, count them as nonmatches and separately report coverage and review rate.

## 3. Technical blueprint and interfaces

### Architecture

```mermaid
flowchart TD
    UI[Next.js user interface] --> API[FastAPI + Pydantic]
    API --> G[LangGraph state machine]
    G --> RET[Hybrid retrieval + reference traversal]
    RET --> DB[(PostgreSQL + pgvector)]
    G --> Q[Deterministic quote verifier]
    Q --> DB
    G --> LLM[Single hosted LLM]
    G --> API
    API --> REVIEW[Review record API]
    REVIEW --> DB
```

### Fixed MVP choices

| Layer | Decision | Notes |
|---|---|---|
| Frontend | Next.js, React, TypeScript, Tailwind CSS | Minimal accessible responsive UI; no state-management framework unless necessary |
| Backend | Python, FastAPI, Pydantic v2 | Typed schemas and OpenAPI; separate service and persistence layers |
| Workflow | LangGraph Python `StateGraph` | Explicit conditional routing; finite retry count, timeout and step bound |
| Embeddings | FastEmbed CPU | Select one supported compact English model in G0 and pin its ID, dimensions and version |
| Database | PostgreSQL + pgvector + built-in full-text search | `ts_rank_cd` for lexical rank is **not BM25**; use RRF to merge ranked lists |
| Models | One low-cost hosted LLM provider | Decide once in G0 using access, structured-output reliability, limits and cost; mock for tests |
| Testing | Pytest, DB integration tests, frontend lint/typecheck, UI smoke | Use deterministic fixtures; do not tune on the final evaluation set |
| Hosting | Docker Compose locally | Optional cloud only after cost and security review; local demo must always work |

### Suggested repository layout (adapt to existing code)

```text
claimveritas/
  plan.md                         # this file — tracked execution contract
  README.md                       # setup, commands, demo, limitations
  .env.example                    # placeholders only, never secrets
  .gitignore
  compose.yaml
  backend/
    pyproject.toml
    app/
      main.py                     # FastAPI routes and app startup
      api/                        # request/response schemas and route handlers
      core/                       # settings, model client, errors, logging
      db/                         # models, queries, migrations
      ingestion/                  # source fetch/parse/version/reference extraction
      retrieval/                  # lexical/dense/RRF and traversal
      verification/               # deterministic quote matching/offsets
      workflow/                   # LangGraph state, nodes, routing
      evaluation/                 # metrics/report builder
    tests/
      unit/                       # zero-network deterministic tests
      integration/                # local Postgres + mocked LLM
      fixtures/
  frontend/
    src/app/                      # claim and result screens
    src/components/               # evidence, verdict, review, states
    src/lib/                      # typed API client
  data/
    source_manifest.json          # authoritative corpus edition metadata
    raw/                          # pinned official text or documented download cache
    fixtures/                     # compact sample article/reference fixtures
    eval/                         # 20 gold cases, versioned; no tuning leakage
  docs/
    architecture.md
    decisions.md
    data_dictionary.md
    evaluation.md
    demo_script.md
    progress.md                     # detailed day-to-day journal if useful
  scripts/                          # ingest, seed, check, eval, smoke helpers
```

### Database contract (minimum entities)

Use migrations; do not build everything around a giant unversioned JSON blob. The schema below is a **contract**, not a demand for a particular ORM.

| Table | Essential fields / invariants |
|---|---|
| `documents` | `id`, regulation/CELEX ID, title, edition type/date, source URL, downloaded timestamp, language, content hash, parser version; no mixed editions |
| `sections` | `id`, `document_id`, canonical article/paragraph/annex label, parent/ordering, type, **immutable `raw_text`**, source URL, raw hash, embedding (`vector(d)` for pinned model), full-text indexed expression; unique `(document_id, canonical_label)` |
| `section_references` | `from_section_id`, `to_section_id`, reference label/type, extraction method, `verified` flag; edges resolve to real indexed sections |
| `runs` | `id`, input text, status, source edition/hash, model ID, start/end, error category, retry counts; avoid storing secrets or raw API credentials |
| `atomic_results` | `id`, run ID, ordinal, atomic claim, **machine verdict**, `needs_review`, short evidence-based reasoning, retry count, timestamps |
| `evidence_spans` | atomic result, section ID, **start/end offsets into `raw_text`**, exact quote, evidence role, retrieval method, ordered traversal path; enforce `quote == raw_text[start:end]` on write/read |
| `review_decisions` | atomic result, original machine verdict snapshot, reviewer-selected verdict, note, timestamp; append a new review rather than silently rewriting the model's assessment |

**Offset contract:** Use Python Unicode string indices (code-point offsets, start inclusive/end exclusive) consistently. Preserve source `raw_text`; normalization may create a temporary search string with an index map, but reported offsets and rendered text must always reference the unmodified stored text.

### API contract (finalize during G0; keep stable for frontend)

| Method and path | Input | Response / behavior |
|---|---|---|
| `POST /api/v1/verify` | `{ "text": "..." }` | Validated run with stable `run_id`; atomic results, verdicts, evidence spans, paths, review flags, source edition and timing; synchronous MVP request |
| `GET /api/v1/runs/{run_id}` | Path ID | Persisted run/result; clean 404 for unknown IDs |
| `POST /api/v1/results/{result_id}/reviews` | `{ "final_verdict": "...", "note": "..." }` | Append review and return effective review state; validate allowed verdicts and note length |
| `GET /api/v1/health` | None | Liveness; use separate readiness for DB when needed |

Use one shared Pydantic/OpenAPI contract to generate or maintain TypeScript types. A result **must** include `document_version`, `canonical_section_id`, `source_url`, `quote`, `start`, `end`, `retrieval_path`, `machine_verdict`, `needs_review` and optional `review_decision`. Errors must have stable codes, not raw tracebacks. Treat long latency as a clear, recoverable UI state.

### Verdict and workflow contract

- Machine verdict enum (proposal): `SUPPORTED`, `CONTRADICTED`, `INSUFFICIENT_EVIDENCE`, `NEEDS_REVIEW`.
- The assessor may internally return `supports`, `contradicts`, `mixed`, `insufficient`. **Mixed/unclear/conflicting** becomes `NEEDS_REVIEW`; insufficient after the allowed retry becomes `INSUFFICIENT_EVIDENCE` unless conflict or model failure makes review safer.
- Keep `needs_review` as a separate boolean, so a review flag does not erase *why* the machine abstained.
- Show each atomic result. For a multi-claim input, do **not** flatten disagreeing results into an unjustified single "true" label. A summary can say "2 supported, 1 needs review".
- **Retry budget is per atomic claim: 0 or 1**. Retry only on inadequate evidence/query, never endlessly after bad JSON or provider failures; handle failures with a controlled error/review state.
- Record **observable tool events and source IDs**, not private chain-of-thought or unverified legal conclusions.

## 4. Execution sequence and dependencies

```mermaid
flowchart TD
    G0["G0 Foundation and decisions"] --> G1["G1 Source corpus"]
    G0 --> G6["G6 Frontend and API skeleton"]
    G1 --> G2["G2 Data and indexing"]
    G2 --> G3["G3 Retrieval and references"]
    G3 --> G4["G4 Verified quotations"]
    G4 --> G5["G5 LangGraph assessment"]
    G5 --> G7["G7 End-to-end integration"]
    G6 --> G7
    G7 --> G8["G8 Evaluation and hardening"]
    G8 --> G9["G9 Demo and submission"]
```

| Dependency stage | Main owner | Remaining completion evidence |
|---|---|---|
| G0–G4 | Original owners | Preserve tested foundation/source/storage/retrieval/quotation integrity; independent teammate setup and legal multi-hop necessity remain explicit |
| G5–G7 | All | Complete normal bounded hosted web integration and fake-provider/full regression; separate real web smoke approval |
| G8 | Two reviewers + adjudicator; all | Decide versioned revisions, genuine gold/freeze, staged paid execution and honest all-case metrics |
| G9 | All | Independent setup/rehearsal; finalize measured report/presentation, actual recording and release after remaining gates |

**Critical path:** G0 → G1 → G2 → G3 → G4 → G5 → G7 → G8 → G9. G6 is parallel after its API mock contract is approved. Do not postpone first end-to-end integration until Week 4.

## 5. Goal cards — work in this order unless dependencies permit parallel tasks

### G0 — Establish a reproducible foundation [P0]

**Outcome:** Any teammate can clone, configure, start, lint and test the skeleton; the model/corpus/API choices are recorded before expensive coding.

**Tasks**

- [x] **G0.1** Inspect existing repository and proposal, create issues/branches/ownership map and define the MVP backlog. Do not erase existing content. **Verified 2026-11-08:** full plan/proposal review; local `goal/g0-foundation` branch and issue/ownership backlog in `docs/backlog.md`; no remote tracker configured.
- [x] **G0.2** Agree on source **edition**. Recommended for reproducibility: the English **original Official Journal edition of Regulation (EU) 2024/1689**, rather than silently fetching a changed consolidated text. Record ELI/CELEX, edition URL, date accessed, checksum and precise selected sections. If the team prefers the **current consolidated edition**, explicitly approve and pin that snapshot; never combine both in one index.
  - **PARTIAL 2026-11-08:** user approved original English OJ edition; ELI/CELEX and metadata access date recorded in `docs/decisions.md`. Raw snapshot checksum and precise section coverage remain G1 source-preparation work; no ingestion performed.
  - **RESOLVED 2026-11-11:** approved original OJ bytes, metadata, checksum and precise selected section inventory now pinned in `data/source_manifest.json`; source validation and sample QA passed in G1.
- [x] **G0.3** Select **one hosted model provider and model ID**, check present access/rate limits/pricing, set a project-side call/token budget and usage logging. Keep a mock client for offline work; never check API keys into git.
  - **PARTIAL 2026-11-08:** user selected OpenAI `gpt-6.1-sol`; official model/pricing docs checked. Offline schema-validating mock model client/fixtures, zero-call defaults and tested token/call reservation logging exist. Account entitlement/rate limits/retention and durable project usage accounting remain unverified; no live transport or paid call enabled.
  - **APPROVED CHANGE 2026-11-28:** owner prefers GroqCloud because OpenAI credits are unavailable. Primary `openai/gpt-oss-120b`, explicit alternative `openai/gpt-oss-20b`; see `docs/providers.md` and D014. OpenAI adapter preserved and disabled. Documentation/fake-transport compatibility does not verify account access or spending permission.
  - **RECONCILED 2026-12-03:** OpenAI `gpt-6.1-sol` / low is selected again. Actual authorized Responses decomposition and complete G3/G4 workflow succeeded; account access and owner-reported limits were verified for those executions. Durable per-request usage and spending safeguards are implemented; see `docs/hosted-application.md`. This closes the original provider-selection/engineering criterion, not future spending authorization. Every new live session still needs fresh account/credit confirmation and explicit approval. Groq/history remain preserved.
- [x] **G0.4** Choose and pin one FastEmbed model; determine embedding dimension and compatibility with pgvector; document first model download size and offline/cache handling. **Verified:** FastEmbed 0.9.1 registry confirms `BAAI/bge-small-en-v1.5`, 384 dimensions, published 0.067 GB; cache policy documented, weights not downloaded.
- [x] **G0.5** Create repository skeleton, Python environment lockfile, frontend package lockfile, `.gitignore`, `.env.example`, Compose services, DB migrations, Makefile or documented scripts, CI lint/test basics. **Created and locally checked:** lockfile installs, Alembic offline SQL, scripts/CI and static YAML. Container builds/actual migration execution remain unverified under the exit gate below.
- [x] **G0.6** Freeze initial request/result/error schemas and hand mock JSON fixtures to the frontend owner. Clarify input size and max atomic-claim count. Default: **1,500 characters / max five claims**, with friendly validation errors; adjust only with team agreement. **Verified:** Pydantic/OpenAPI/generated TypeScript and shared synthetic JSON used by frontend; schema tests/typecheck/render pass. Artifacts ready for Sabeeh; team review still pending.
- [x] **G0.7** Create a source-selection and baseline test document (`docs/decisions.md`); put an API-call budget guard in development settings, with live-provider tests opt-in. **Verified:** disabled-by-default zero-call guard, concurrent reservation/limit tests and budget record; no live client exists.

**Exit checks**

- [x] `docker compose config` passes; services start; `/api/v1/health` responds. **Verified 2026-11-16 on Windows Docker Desktop:** actual builds/startup, DB/API health, frontend HTTP smoke and migration execution passed.
  - **RESOLVED 2026-11-16:** Docker Engine/CLI 29.9.3, Compose v5.7.0, PostgreSQL 17.10, pgvector 0.8.2, Alembic `0001_vector_extension`; DB restart retained the volume/revision. No G2 tables/indexes. See `docs/g0-verification.md`.
- [x] A team member can install frontend/backend dependencies from lockfiles and run a no-network unit test. **Verified locally:** frozen uv sync and offline `npm ci`; 34 tests pass with external connections blocked. Independent teammate-machine reproduction remains unperformed.
- [x] `docs/decisions.md` contains selected corpus edition, model/provider, embedding ID/dimension and constraints.
- [x] An API mock response renders in frontend without a live database or model call. **Verified:** production build plus real HTTP synthetic-fixture render smoke; all four verdicts and empty/review/evidence states found.

**G0 foundation/provider engineering sign-off reconciled 2026-12-05.** Docker and provider access are verified. Fresh owner account evidence and all 64 validated OpenAI responses are recorded for the closed admission-v3 scopes. Independent-machine reproduction remains D1/G9 work.

**Historical G0 operational note, 2026-11-16.** See `docs/g0-verification.md` for evidence and outstanding operational checks. The user explicitly approved G1 on 2026-11-11; Docker has now been verified separately, while provider-account checks remain pending. Actual model/hosting cost remains **$0.00**.

### G1 — Build the trustworthy EU AI Act source snapshot [P0]

**Outcome:** A reproducible, versioned corpus whose original wording and cross-references remain inspectable.

**Tasks**

- [x] **G1.1** Download the **official** chosen EUR-Lex English edition using the most structured available source (HTML/XML preferred over PDF). Save retrieval metadata, raw content hash, source link, and license/attribution note in `data/source_manifest.json`.
- [x] **G1.2** Define a useful **bounded subset** of articles, paragraphs, definitions and annexes with enough cross-reference coverage to support 20 varied claims. Suggested starting inspection: definitions, high-risk classification, provider obligations, conformity assessment, and their referenced annexes. Confirm the actual identifiers in the chosen source before hard-coding them.
- [x] **G1.3** Parse exact section boundaries and hierarchy; create stable canonical labels such as `ART_6_P1` or `ANNEX_III_ITEM_...` **only where the official structure supports them**. Preserve raw section text, ordering, parent label and official location.
- [x] **G1.4** Extract explicit references to other included articles/annexes; store unresolved links separately rather than inventing target nodes. Manually check a sample and mark edge provenance/verification.
- [x] **G1.5** Make parsing deterministic and idempotent; add fixtures covering headings, nested paragraphs, unusual whitespace, punctuation and cross-reference syntax.
- [x] **G1.6** Document corpus coverage and omissions (selected versus excluded sections); never claim a verdict about a part of law not indexed.

**Exit checks**

- [x] Source manifest includes edition, URL, retrieval date, selected IDs, raw checksum and parser version.
- [x] Parsed section order/labels match at least **10 manually inspected source samples**, including articles and annexes.
- [x] At least **10 reference links** are manually checked where available; report the true count if the selected corpus contains fewer.
- [x] Re-ingestion of the same source produces identical IDs and text hashes; malformed and unresolved edges are logged.

**G1 sign-off: DONE, 2026-11-11.** Evidence: `docs/g1-verification.md`, `docs/corpus.md`, `data/source_manifest.json` and `data/qa/source_review.json`. Original source: 1,262,391 bytes; 20 roots / 347 sections; 127 resolved reference occurrences, 12 inspected and verified; 54 unresolved diagnostics. Twelve source samples checked; repeat builds preserve bytes/IDs/hashes. All 49 tests and consolidated checks passed. Review is explicitly Codex source inspection, not an invented human legal review. G2 is not started; stop for user approval.

**Readiness review 2026-11-16:** G1 remains verified after correcting external-instrument classification and rejecting diagnostics at the review boundary. Current output: **347 unchanged sections; 124 resolved candidates; 12 inspected/verified; 112 unreviewed; 57 diagnostics (46 outside subset / 11 external)**. Raw source, section IDs/text hashes and 12 inspected edges unchanged. Reference extractor version `explicit_text_v1.0.1` is pinned with regenerated artifact hashes. All **54 tests** and Docker operations pass; no graph traversal, DB corpus import, embeddings or G2 work has started. See `docs/readiness-2026-11-16.md`; await approval before G2.

### G2 — Persist and index the corpus [P0]

**Outcome:** Searchable, migration-managed section records that retain original text and provenance.

**Tasks**

- [x] **G2.1** Implement migrations for documents, sections and references first; later add runs/evidence/reviews without breaking schema contracts. **Verified:** Alembic `0002_corpus_storage`; seven corpus/profile/vector tables and filtered verified-reference view, source/target FKs, immutable rows and original provenance. No later-goal tables.
- [x] **G2.2** Build a seeded import command with transaction boundaries and `ON CONFLICT`/upsert rules; avoid duplicates and partial corrupt imports. **Verified:** `corpus_db.py ingest`, per-document advisory lock, one transaction, compare-on-conflict, rollback on mismatch; complete rerun inserts zero rows without loading the encoder.
- [x] **G2.3** Generate embeddings locally using the exact pinned FastEmbed model; store `model_id`, vector dimension and corpus hash so indexes cannot silently mix embeddings from different models. **Verified:** FastEmbed 0.9.1 / BAAI model, immutable quantized ONNX revision and seven file checksums; CPU-only, 384 dimensions, 347 section vectors / 375 complete source-span chunk vectors, profile/source FKs; local ignored cache only.
- [x] **G2.4** Enable pgvector; implement cosine-distance retrieval and a PostgreSQL full-text `tsvector` index with appropriate English text configuration. **Verified:** exact parameterized cosine and independent English phrase probes; generated tsvector + GIN. These are storage sanity commands only; G3 hybrid retrieval is not implemented.
- [x] **G2.5** Add DB indexes and source/section integrity constraints. Start with exact pgvector search if the corpus is tiny; add an HNSW index only when justified and correctly configured for the chosen distance metric. **Verified:** stable IDs, SHA-256, original root/mention/chunk spans, same-document hierarchy, status constraints and required B-tree/GIN indexes; no ANN index.
- [x] **G2.6** Add inspect/rebuild/check commands (document count, section count, vector nulls, unresolved references, source checksum). **Verified:** `inspect`, `check`, `diagnose`, explicit `prepare-model`, compare-only `ingest --recompute` and non-destructive GIN `reindex`; complete source/vector validation and restart fingerprint comparison.

**Exit checks**

- [x] Fresh migration + ingestion + embedding commands succeed on a clean DB. **Verified:** fresh isolated-schema migration tests plus real CPU ingestion from empty G2 development tables; no volume deletion. Migration head `0002_corpus_storage`, PostgreSQL 17.10 / pgvector 0.8.2.
- [x] A second run adds **zero duplicate sections or edges**. **Verified:** zero inserts in all seven tables; one document / 347 sections / 124 resolved occurrences / 57 diagnostics retained, encoder skipped.
- [x] All selected sections have nonempty raw text and embeddings of the expected dimension. **Verified:** 347 source rows / 347 section vectors / 375 chunk vectors, 384 dimensions, zero nulls, contiguous full-text coverage, matching original hashes and model profile.
- [x] Known phrase and known semantic queries return plausible canonical section IDs, with SQL parameterization and no raw LLM SQL. **Verified:** quality-management phrase returns Article 17 / Annex VII; technical-documentation cosine query returns Article 11 / Annex IV. Independent storage probes only; no evaluation score claimed.

**G2 sign-off: DONE, 2026-11-16.** User approved G2 from `d6f2dfb`; implementation is on `goal/g2-storage-ingestion`. All **85 backend tests pass** with DB/model opt-ins (67 default regression/unit + 17 DB + one real offline model); consolidated Ruff/OpenAPI/frozen-source/frontend lint/type checks and Docker HTTP/render smoke pass. DB restart retained all seven table fingerprints, source provenance and vectors. Source snapshot unchanged; 12 inspected references remain verified, 112 unreviewed and 57 diagnostic occurrences remain excluded from trust. Schema/encoder decisions, actual failures, commands and limitations: `docs/g2-verification.md`. Local checkpoint only; no paid/OpenAI calls or hosting, **$0.00** project spend. **G3 is not started; stop for user approval.**

### G3 — Hybrid retrieval and bounded cross-reference traversal [P0]

**Outcome:** Explainable top-five evidence candidates that can follow checked links without wandering indefinitely.

**Tasks**

- [x] **G3.1** Implement independent `lexical_search(query, limit=20)` using PostgreSQL full-text ranking and `semantic_search(query, limit=20)` using pgvector cosine distance. **Verified:** English websearch/identifier matching, exact pgvector chunk cosine, one winning chunk per original section with complete text/offset provenance. Query-to-vector uses the existing cached CPU encoder.
- [x] **G3.2** Implement deterministic RRF using `score(d) = sum(1 / (k + rank_i(d)))` with a documented starting constant **k=60**; deduplicate by section ID and tie-break consistently. Return rank/score/method metadata; do not pretend RRF is a probability. **Verified:** one vote per distinct section/method, stable full-ID ties, raw scores/ranks and duplicate/no-result tests.
- [x] **G3.3** Return a default **top five** fused sections for the primary retrieval view; keep a separate bounded candidate pool for traversal/assessment. Preserve source-coverage filters. **Verified:** top five, <=40 section candidates from two top-20 lists, fixed document/model profile, full source metadata. Distinct parent/child canonical units retained with overlap diagnostics.
- [x] **G3.4** Traverse **verified** explicit reference edges with BFS/DFS to depth **≤2**, a visited set, and a hard expansion cap (starting cap: **10 additional sections per claim**). Include an ordered path: source section → reference → target section; handle loops, missing targets and self-links. **Verified:** directed BFS and exact frozen 12-occurrence allowlist, <=2 legal hops / <=10 additional sections; real containment steps separately serialized. All 112 unreviewed and 57 diagnostic rows rejected.
- [x] **G3.5** Score/prioritize referenced sections against the claim; don't attach every reachable section as if it were supporting evidence. Track `initial_search` versus `reference_hop` origin and hop depth. **Verified:** chunk-cosine/lexical relevance ordering and explicit floor, deterministic canonical path per target, seed/path/occurrence provenance; no entailment or quotation claim.
- [x] **G3.6** Add diagnostics for empty lexical hits, dense-only hits, duplicate hits, missing links, and out-of-scope queries. **Verified:** empty results, overlap, invalid/missing edges, cycles/routes/caps/relevance pruning and explicit excluded identifiers; arbitrary topic coverage remains uncertain and is clearly warned.

**Exit checks**

- [x] Tests cover keyword-only, semantic-only, overlapping results, stable RRF order, no-result cases, cycles and two-hop cap. **Verified:** 17 new pure tests / five new DB tests; 107 complete backend tests pass with DB/model opt-ins.
- [ ] One seeded claim retrieves a relevant direct passage and one seeded claim reaches a **needed** target through an explicit checked edge. **Verified:** quality-management search retrieves Article 17 / Annex VII; technical-documentation query reaches Article 9 through Annex IV item 5 while Article 9 is absent from the initial top five. Separate explicit Article 43(2) seed reaches Article 17 via Annex VI item 2. Development probes only, not frozen evaluation scores.
- [x] No path in a result contains an unindexed or fabricated section ID. **Verified:** every emitted endpoint is in the validated snapshot; exact audited rows only; negative missing/forged/unreviewed/external cases, real Article 6(2)/Annex III cycle and containment direction tests pass.
- [x] The returned result exposes the exact path and ranks so UI/evaluation can inspect them. **Verified:** JSON-serializable independent/fused rank/score/source/chunk metadata, seed/origin/hop depth, directed reference IDs/mentions/inspection metadata and separate containment steps; actual container CLI passed.

**G3 sign-off: DONE, 2026-11-16.** G2 local and remote branch hashes match `a582c9054cfd4e3a9126dd4c0bfd45143340c549`; normal push, no merge/force. G3 is isolated on `goal/g3-hybrid-retrieval`. All **107 tests pass** with DB/model opt-ins; default **84 passed / 23 explicit opt-ins skipped**. Ruff, frozen-source/OpenAPI/frontend lint/type checks and Docker DB/API/render/retrieval smoke pass. All seven persisted table counts and complete-row SHA-256 fingerprints remain identical to the G2 baseline; no migrations, corpus or vectors changed. See `docs/g3-verification.md` for algorithms, actual examples/timings, CI caveat and limitations. No OpenAI/paid API use or new hosting. **Stop before G4 and G5 pending approval.**

### G4 — Enforce exact citation provenance [P0 — safety-critical]

**Outcome:** No model-written or unmatched string can masquerade as a verified source quotation.

**Tasks**

- [x] **G4.1** Implement `verify_quote(section_id, candidate_text_or_span)` in pure Python. It may normalize repeated spaces, line breaks and typographic quote variants **for matching only**; keep a character-index map back to original `raw_text`.
- [x] **G4.2** For successful matches, return **actual** original substring, `(start, end)`, section ID, source URL, edition and `verified=true`; for failure return a typed rejection with no displayable quote.
- [x] **G4.3** Prefer evidence extraction by source span/offset over accepting freeform LLM quotes. LLM may identify section and relevant phrase; final quote must come from DB text. If multiple matches are ambiguous, require disambiguation or return multiple candidates safely.
- [x] **G4.4** Re-check all persisted/rendered evidence against its immutable section on serialization or read; if a source edition changes, invalidate/rebuild previous offsets rather than displaying mismatched text.
- [x] **G4.5** Cover exact, substring, repeated whitespace, Unicode punctuation, line breaks, duplicate phrases, off-by-one, wrong-section, nonexistent quote, manipulated offsets, and empty input tests.

**Exit checks**

- [x] All accepted spans satisfy **`quote == raw_text[start:end]`**.
- [x] All malicious/incorrect candidate quotations are rejected and do not reach the UI.
- [x] Quote verifier works without network/API keys and contains edge-case regression tests.
- [x] The frontend contract displays only `verified` spans from the backend, not LLM narrative copied into a quote block.

**G4 sign-off, 2026-11-16.** All 347 sections round-tripped with exact section and root
offsets. The suite passed all 156 backend cases, including 49 new G4 cases. The
fixture renderer displayed one exact quotation and suppressed all 11 altered variants.
The pure matcher runs with sockets disabled. The regulatory CLI uses the local database.
The seven stored table fingerprints match G3. Project-wide D4 remains open for real
persisted-run evaluation. See [G4 verification](docs/g4-verification.md).

### G5 — Orchestrate bounded agent reasoning in LangGraph [P0]

**Outcome:** A finite, testable graph that performs real tool calls and abstains safely when evidence is weak.

**Tasks**

- [x] **G5.1** Define typed graph state: input, atomic claims, current index, queries, retrieved/linked section IDs, verified spans, assessment, retry count, verdict, review flag, errors and tool-event trace.
- [x] **G5.2** Implement nodes with narrow responsibilities: `decompose` → `retrieve` → `follow_references` → `select_and_verify_spans` → `assess_evidence` → `decide`; optional `reformulate` back to retrieval **once**, then finish or mark review.
- [x] **G5.3** Validate model output through Pydantic. Reject unsupported references, unknown verdict tokens, ungrounded spans or hallucinated section IDs. Never require a model to output its private reasoning.
- [x] **G5.4** Use a compact evidence-based critic prompt which can say **insufficient** or **mixed**. Only verified evidence can be cited in the final response. Ask it to consider exceptions/definitions found by traversal.
- [x] **G5.5** Add retry policy: retry **only** when search/evidence is inadequate and `retry_count==0`; ensure no more than two searches total per atomic claim and an overall graph step/time cap.
- [x] **G5.6** Route conflicting evidence, unresolvable citations, low-confidence judgment or provider failure to `NEEDS_REVIEW`/controlled failure; no confident fabricated answer.
- [x] **G5.7** Run separate atomic results for multi-claim input; preserve original text and decomposition order. Handle bad decomposition conservatively (review/clear error, no invented extra obligations).
- [x] **G5.8** Record compact trace metadata: node names, timestamps, tool status, section IDs, hop paths and retry count. **Do not** log credentials, hidden chain-of-thought or sensitive input beyond the defined prototype policy.

**Exit checks**

- [x] Mock-LLM tests prove direct success, contradiction, insufficient evidence, mixed review, one retry, provider timeout, invalid JSON, empty retrieval and two atomic claims.
- [x] No graph test exceeds **one** reformulation per atomic claim or **two** reference hops.
- [x] Every citation in all graph outputs passes G4; no LLM generated quote is directly rendered.
- [x] Workflow terminates predictably; run status is recorded even when a tool fails.

**G5 sign-off, 2026-11-19.** All 219 backend cases passed with DB/model opt-ins
on 18 November, including 63 new G5 cases. Default offline checks passed 183
tests with 36 opt-ins skipped. Actual local and container CLI runs preserved
the Article 11(1) slice and a two-hop Article 9 quotation. Scripted direct,
retry and uncertain-review traces are documented in `docs/g5-verification.md`.
Ruff, frozen-source/OpenAPI validation, frontend lint/types/render and Docker
DB/API/UI smoke passed. Assessments are explicitly mock outputs. Separate
approval is required for G6/G7.

### G6 — Deliver the FastAPI and frontend experience [P0, parallel work]

**Outcome:** A useful, accessible interface connected to versioned API schemas; first built with mocks, then real results.

**Tasks**

- [x] **G6.1 Backend (Abbas):** Implement typed FastAPI routes from Section 3, input validation, stable error codes, DB session management, health/readiness and a mock workflow adapter.
- [x] **G6.2 Frontend (Sabeeh):** Build a clean submission page with examples, character/claim limit guidance, validation, loading, timeout, empty and error states.
- [x] **G6.3 Frontend:** Build per-atomic-claim verdict cards and a clear distinct badge for `SUPPORTED`, `CONTRADICTED`, `INSUFFICIENT_EVIDENCE`, `NEEDS_REVIEW`. Avoid confidence percentages not backed by calibration.
- [x] **G6.4 Frontend:** Build evidence panels with original quoted text, article/paragraph/annex identifier, official link, corpus edition, retrieved-via method, and expandable reference path/hop count. Visually separate **quote verified** from **claim verdict**.
- [x] **G6.5 Backend + frontend:** Build a **simple local reviewer** form with allowed verdict choice, a short note (e.g., ≤1,000 chars), submission status and stored review history/effective outcome. Keep machine verdict immutable.
- [x] **G6.6 Frontend:** Make keyboard interactions, focus, contrast, mobile layout, copyable citation and no-result states usable; use semantic labels and accessible status text.
- [x] **G6.7 Integration:** Generate/maintain TS types from OpenAPI, configure same-origin/restricted CORS, avoid raw HTML rendering of untrusted legal/model text, and map backend errors to friendly messages.
- [x] **G6.8 Deployment safety:** For a **local single-reviewer demo**, clearly label review controls. If remotely hosted without authentication, make reviewer mutations unavailable or restrict access; do not expose an anonymous public override endpoint.

**Exit checks**

- [x] Frontend lint/typecheck pass; component tests or equivalent smoke checks cover all four verdicts and no evidence.
- [x] Mock API yields all required UI states including verified citations and review notes.
- [x] A real local API run renders exact DB source text and saves a review without rewriting the original verdict.
- [x] A reviewer can trace the result back to the precise official section in **two clicks or fewer** from the result panel.

**G6 sign-off, 2026-11-21.** All 221 backend cases passed; offline suite 183 passed
with 38 opt-ins skipped. UI render checks cover verdicts, loading/error/empty
states and invalid evidence responses. Browser submission, original source quote,
review save and reload passed. Mobile width inspection passed. Schema
`0003_runs_reviews` adds run/review persistence. The seven frozen corpus table
fingerprints match G5. G6 uses an explicit fixture adapter. LangGraph-to-HTTP
integration remains G7. See `docs/g6-verification.md`.

### G7 — Integrate the minimum end-to-end vertical slice [P0]

**Outcome by 5 December:** From pasted input to persisted result to source panel to reviewer note, all layers work on a teammate's machine.

**Tasks**

- [x] **G7.1** Replace mock workflow adapter with LangGraph service; align request/response schemas with frontend types. New production submissions use actual G5/G3/G4 tools; only hosted model behavior is mocked. OpenAPI and generated frontend types match.
- [x] **G7.2** Apply migrations and ingest pinned corpus in Docker; confirm CPU embedding works from a clean environment. Separate Compose project/new volume automatically migrated to 0004 and imported all 347 sections / 375 actual CPU chunks in 101.437 s; zero-insert rerun. Existing cache restored read-only; second physical machine remains untested.
- [x] **G7.3** Verify five golden scenarios through the UI: directly supported, contradicted, requires a linked section, out of corpus, conflicting/needs review. Actual browser runs are recorded in `docs/g7-verification.md`; labels are controlled mock assessments, not real-model accuracy.
- [x] **G7.4** Add graceful startup validation (missing API key, missing corpus, DB down), timeout error UI, and human-readable setup remedies. Offline mode needs no API key and refuses enabled live calls. Source, cache, database/migration, malformed output, timeout and interrupted-run cases pass.
- [x] **G7.5** Resolve contract/drift issues, run integration tests, and record five demo run IDs/screenshots if useful to the team (do not embed secrets). Eight HTTP traces and five browser run IDs documented; 246 full backend tests and frontend/static checks pass.

**Exit checks**

- [x] The entire flow works in fresh Compose, without manual DB fiddling or hardcoded demo-only outputs. Prior separate production-container/new-volume migration/ingestion and five browser scenarios passed. On 3 December a separately authorized normal frontend submission also completed all three actual OpenAI stages through G3/audited traversal/G4 and PostgreSQL read-back; session closed, mock mode restored. No scripted hosted output or CLI replay was used; see `docs/live-web-smoke-2026-12-03.md`.
- [x] All visible quotes in golden runs pass offset validation; each citation link opens the correct official source edition/location. G4 proof and official link/anchor binding are rechecked at persistence/read boundaries; all 18 development-probe quotations match original text.
- [x] Reviewer decisions persist after refresh; errors are survivable; latency and model call count are visible in logs. Eight recorded results/reviews survived all three container restarts; browser restored its saved override from the run URL; sanitized production timing log observed.
- [x] **Original G7 feature-freeze checkpoint recorded.** The current owner explicitly authorized final normal hosted integration, benchmark completion and independent G9 work; earlier phase-stop instructions are historical, not current blockers.

**G7 sign-off (2026-11-21):** 246 full backend tests passed (195.66 s),
including 25 cases added since G6. Default offline checks passed 190 tests with
56 explicit database/model opt-in skips (19.40 s); Ruff lint/format, snapshot,
OpenAPI, ESLint, TypeScript and both React render suites passed. Eight HTTP
development probes and five browser scenarios exercised the actual graph, CPU
retrieval and source verifier. All 18 probe quotations matched their original
source slices; all seven frozen database fingerprints matched G6. Original
suggestions and reviewer history survived database/API/frontend restarts.
Fresh Compose and fresh-schema CPU ingestion passed. G0 provider checks,
real-model accuracy, independent teammate setup and assistive-technology auditing
remain open. See `docs/g7-verification.md`; no G8 evaluation work has begun.

### G8 — Evaluate, stabilize and document limitations [P0/P1]

**Outcome:** Honest, reproducible quality measurements and a safe, stable demo.

**Human handoff submilestone (2026-12-02, methodology accepted at 0d02bae):**

- [x] Prepare a blind source/span/verdict/evidence-group guide and separate reviewer packets without proposed labels, candidate evidence or model predictions.
- [x] Inspect exact CV-11–15 text, origin/target sufficiency and existing audited paths; separate unverified wording drafts from actual candidates and human gold.
- [x] Provide exact individual validation/compare/freeze commands; verify all three blank templates and fail-closed completion/freeze behavior. 78 focused tests pass, including read-only DB/G4 checks.
- [x] Preserve all source/database/history/annotation fingerprints; no reviewer identities, declarations or judgments fabricated. No live/provider/benchmark/G9 work.
- [ ] Owner and reviewers decide candidate suitability/versioned revisions, then complete genuine independent review and adjudication before freezing the appropriate new checksum.

See `docs/g8-annotation-handoff.md` and the separately restricted
`docs/g8-multihop-qualification.md`; the latter is not a blind-reviewer attachment.

**Benchmark preparation submilestone (2026-12-02):**

- [x] Preserve original 20 candidates, category counts, proposed annotations and all historical provider allocations/results; no silent case edits or relabeling.
- [x] Supply blank independent reviewer/adjudicator forms, exact source-span and 12-reference validation, disagreement preservation and fail-closed final human freeze.
- [x] Verify deterministic all-case scoring, initial retrieval hit/recall@5, insufficient recall, G4 quote integrity, tool outcomes, per-category/abstention/failure behavior, usage/cost/latency and descriptive uncertainty.
- [x] Test synthetic known outcomes and read-only accepted-result processing: 62 focused tests pass; default regression 603 passed / 133 explicit opt-in skips; static/frontend/source checks pass.
- [x] Document normal one-reformulation MVP versus no-reformulation diagnostic budgets and staged execution proposals. No benchmark authorization or live request is created.
- [ ] Obtain 40 independent human judgments and 20 adjudications. Resolve genuine multi-hop necessity for CV-11–15 through review or an explicitly approved versioned revision preserving originals and bucket counts.
- [ ] Verify a general bounded arbitrary-case/multi-atomic benchmark runner, preregister final policy, obtain fresh credit/headroom and separate spending authorization. Existing Article 11 allocation is consumed and cannot authorize evaluation.

All G8 acceptance criteria below remain open until actual annotation and approved
evaluation establish their results. See `docs/g8-benchmark-preparation.md`.

**Scoped CLI follow-up (2026-11-29):**

- [x] Reuse actual G5/G3/G4 and shared PostgreSQL storage/read validation through an isolated host CLI, independently of web timeouts.
- [x] Admit one immutable run UUID; fsync invocation/authorization/worker/request guards; reject duplicate and interrupted re-dispatch.
- [x] Wait 65 seconds after prior response completion, enforce 15-second HTTP/DNS wall bounds and a 240-second worker cap; retain three requests, 1,024 completion each and zero reformulations only in this scope.
- [x] Persist/read strict CLI mock/hosted identities without enabling the main API; separate estimates, allocation units, synthetic reports, actual usage and uncertain dispatch counts.
- [x] Verify complete offline regression: **566 passed, no skips (860.81 s)**, including 23 new cases; source/DB/history/credential and operational checks documented in `docs/g8-scoped-cli-trial.md`.
- [ ] Obtain confirmed split limits, fresh organization/minute/day headroom and no-paid-overage proof; create a new bound project live allocation only after preflight passes.
- [ ] Obtain separate explicit approval for one live CLI verification (at most three requests); no live request is currently authorized.

**G8 offline optimization submilestone (2026-11-29):**

- [x] Diagnose actual wire components; distinguish byte allocation from matched GPT-OSS ordinary-token estimates. See `docs/g8-groq-optimization.md`.
- [x] Preserve every original offered source character/offset through lossless hierarchy deduplication; retain complete provenance and audited paths in storage.
- [x] Test the three-request/zero-reformulation diagnostic with fake HTTPS, actual G3/G4, durable token-aware admission, persistence and reviewer history. Default graph still permits one reformulation.
- [x] Run full offline regression: **543 passed, no skips (307.28 s)**; static/frontend/Docker checks and frozen fingerprints match.
- [ ] Confirm current organization Free/split quotas, daily headroom, model access and no paid overage in the owner's console.
- [ ] Complete public frontend/whole-request hosted behavior and obtain separate live-execution approval/new allocation. CLI admission/labels/pacing are now verified above; main web hosted mode remains outside this scoped trial.

**G8-A scope (2026-11-22):** Owner approved offline work only. Candidate dataset
and blind forms are in `evaluation/`; no human labels or final frozen benchmark
are claimed. `scripts/evaluate.py` and `app.evaluation` implement repeatable offline
execution, annotation freezing and metric definitions. Draft runs suppress accuracy,
confusion matrix, retrieval@5 and insufficient recall. A disconnected OpenAI
protocol adapter is tested using injected responses only. Application model mode
and frozen corpus/retrieval/quotation code remain unchanged. See
`docs/g8-verification.md` for verification and live-enablement requirements.
Keep the complete G8 criteria below open until human annotation and approved
real evaluation establish their actual results. No provider spending is approved.

**G8-B1 approved scope (2026-11-28):** GroqCloud adapter, environment configuration,
shared strict-schema preparation, bounded fake-transport tests, and LangGraph/G4
integration verification. This phase supplies no live sender, live application
mode, model calls or account upgrades. Provider selection remains independent of
LangGraph tool orchestration. The historical OpenAI adapter and offline mock remain
available; no fallback is automatic. `docs/providers.md` documents official model
compatibility, free-plan constraints and the separately approved first-test procedure.

**G8-B1 offline sign-off:** 322 full backend tests passed (732.13 s), including
59 additional Groq cases. Fake HTTP replies exercised both models through the
original LangGraph and mandatory G4 checks; six cases used actual corpus tools.
Production builds/startup, DB/API/frontend smoke, container fake protocol and
eight saved-run/review reloads passed. All seven frozen table fingerprints match
G8-A. Source, embeddings, reference classifications, retrieval/verification/workflow,
API contracts and draft benchmark are unchanged. Live sender, model/account access,
durable usage ledger, non-mock contracts and human gold labels remain pending.
No hosted calls, paid services, account upgrades, CI changes or G9 work occurred.
Default offline verification passed 260 tests with 62 explicit opt-in skips
(65.26 s), plus Ruff lint/format (85 Python files), OpenAPI/snapshot checks and
frontend lint/types/render checks. Existing worker timing assertions remain intact;
the transient loaded-run failure and the later passing runs are documented.

**G8-B2 preparation scope (2026-11-29):** Add bounded HTTPS transport and a
separate one-shot synthetic decomposition trial, tested through fake connections.
Dry-run default, 1,024 output-token cap, one request/no retries, 15-second HTTP
and 20-second worker deadlines, exclusive durable project-local reservation.
Local `.env` and mock application stay disabled for hosted inference. The first
real request requires separate explicit approval after the concrete plan and
verification are reported; see `docs/g8-b2-preparation.md`. No benchmark execution,
OpenAI calls, paid services, CI/push, account upgrades or G9 are authorized.

**G8-B2 preparation sign-off:** 26 new fake-transport/trial cases passed; full
regression **348 passed (220.80 s)**; default **286 passed / 62 opt-in skips
(31.41 s)**. Ruff (89 Python files), source/OpenAPI, frontend checks and local
Docker operational smoke passed. All seven frozen database hashes match G8-B1.
Dry run prepared 1,452 input allocation + 1,024 output cap = 2,476 reserved units
under the 4,096 ceiling; no reservation/request exists in the real project.
Private key presence is verified, not account access. Stop and request explicit
approval for one primary-model decomposition request with 15 s HTTP / 20 s worker
deadlines, no retries/fallback, unchanged mock application and no evaluation run.

**Tasks**

- [ ] **G8.1 Dataset (Zaid leads):** Create **20 labelled claims** using the proposal's selection buckets: **6 supported, 4 contradicted, 5 multi-hop, 5 insufficient**. Include independent `gold_verdict`, expected section IDs, `requires_cross_reference`, case notes and source edition. Treat multi-hop as a *flag/selection category*, not a fifth verdict.
- [ ] **G8.2 Annotation:** Two members independently label verdict and expected sections; third adjudicates disagreements. Keep original labels, disagreements and final adjudication; freeze the evaluation file/hash **before final scoring**.
- [x] **G8.3 Leakage control:** Use a separate tiny development/smoke set for prompt tweaks. If prompts are changed after inspecting evaluation failures, disclose the change and distinguish exploratory scores from the frozen final run.
- [ ] **G8.4 Evaluation script:** Run 20 cases consistently and export per-case JSON/CSV plus summary Markdown; capture corpus/model/prompt versions, runtime settings, invocation count and latency. Do not fabricate scores when hosted API is unavailable.
- [ ] **G8.5 Metrics:** Report **counts** and percentages for verdict accuracy, confusion matrix, retrieval@5, insufficient-evidence recall, tool call success, quote integrity, review rate and median/p95 latency. Show examples of failures and unresolved citations.
- [x] **G8.6 Engineering tests:** Unit tests for parse/index/reference/quote/route logic; DB integration tests; API schema tests; frontend typecheck/lint; a short E2E smoke checklist. Validate invalid input, API timeout, zero evidence, malicious source text/prompt injection and source edition mismatches.
- [x] **G8.7 Fix P0 defects:** Bad quotation, wrong offset, infinite loop, fabricated reference, lost review, secret leak, unbounded cost or unavailable local demo. Document P1/P2 imperfections rather than hiding them.
- [ ] **G8.8 Optional diagnostic only if time remains:** Compare hybrid retrieval with lexical-only/semantic-only, or traversal-enabled versus disabled, on the frozen set; label analyses exploratory if tuning would bias final reporting.

**Exit checks**

- [ ] The benchmark contains exactly **20 unique IDs**, frozen annotation metadata and a source-edition checksum.
- [ ] Evaluation can be rerun from documented commands and produces a confusion matrix and case-level evidence references.
- [ ] Actual metrics are compared to target thresholds in Section 2 with clear denominators; no invented or silently excluded cases.
- [x] No P0 citation-integrity, loop, credential or destructive-data bug remains open. **Verified current engineering regression: 786 passed with DB/cached-model opt-ins, zero skips; final integrity/security/operational checks documented.**

### G9 — Package the university submission and demo [P1]

**Outcome:** Another person can reproduce, understand and assess the semester project without tribal knowledge.

**Authorized presentation subset, 2 December 2026:** `docs/presentation-demo-runbook.md`,
`presentation-content.md`, `presentation-technical-qa.md`, `presentation-evidence.md`
and `presentation-checklist.md` are prepared. Actual local historical/UI/review
checks and source-verified backups are recorded there. There is no completed PPTX,
screen recording, independent-machine/projector rehearsal or final human benchmark.
The original G9 acceptance tasks remain open except individually verified documentation.

**Tasks**

- [x] **G9.1** Finish README: project pitch, architecture, supported/unsupported scope, prerequisites, `.env.example`, quick start, seed/reseed, model setup, run/tests/evaluation, troubleshooting and disclaimer.
- [x] **G9.2** Provide `docs/architecture.md` with data flow, state transitions, retry limits, source-offset contract and human-review behavior. Updated/tested against normal offline workspace, separately authorized hosted CLI and read-only historical view on 2 December; not a claim of complete G9 submission.
- [x] **G9.3** Prepare demonstration script: one supported, one contradicted, one two-hop, one insufficient, one needs-review case; include a visible source and a saved review note.
- [ ] **G9.4** Produce 3–5 minute demo recording and presentation showing *real* application behavior, hybrid retrieval, citation verification, reference traversal, bounded LangGraph retry, evaluation results and honest limitations.
- [ ] **G9.5** Prepare final report: methodology, exact corpus edition/coverage, technical decisions, benchmark annotation method, metric definitions, observed results, failure analysis, ethics, budget spent and future work.
- [ ] **G9.6** Check repository for leaked credentials/large model caches/unlicensed assets, verify a clean checkout, freeze dependencies, tag final version and rehearse the local fallback demo.

**Exit checks**

- [ ] A teammate follows README from a clean checkout and completes a verify-and-review flow.
- [ ] Recorded demo and report use actual measured data and consistent source edition/version.
- [ ] Final repository contains tests, setup docs, architecture, data manifest, evaluation outputs and sample inputs; **no `.env` secrets**.
- [ ] Local recorded demo works even if cloud hosting/API quota fails on presentation day; if the hosted LLM is essential to a live run, show a genuine previously recorded run and explain it.

## 6. Testing matrix and release gates

| Layer | Critical tests | Must pass before |
|---|---|---|
| Corpus parser | Stable IDs, correct article/annex boundaries, raw hash, missing/cyclic references, idempotence | G1/G2 |
| DB/search | Migration, upsert, expected vector dimensions, lexical/dense ranking, RRF ties, SQL safety | G2/G3 |
| Traversal | 0/1/2-hop links, loops, missing targets, expansion cap, path serialization | G3 |
| Quote verification | Exact and normalized match, original offsets, Unicode, ambiguous/missing/wrong-section quotes | **G4 and every later gate** |
| LangGraph | Structured output rejection, success, mixed/insufficient, one retry, timeout, bounded termination, multiple claims | G5 |
| API/reviews | Input rejection, response contract, 404/500, persistence, original vs reviewed verdict, restricted review access | G6/G7 |
| Frontend | All verdicts, empty/error/loading, citation links, keyboard/mobile and safe text rendering | G6/G7 |
| System E2E | Five golden scenarios, restart persistence, source edition match, clean Compose boot | G7 |
| Evaluation | Frozen 20 samples, reproducible counters/denominators, confusion matrix, no evaluation label leakage | G8/G9 |

**Suggested one-command developer checks:** `make setup`, `make ingest`, `make test`, `make smoke`, `make eval`. Implement targets only when meaningful; README must contain actual commands if names differ. In CI, use local fixtures/mocked LLM; mark live API tests explicit and opt-in.

## 7. Coordination — parallel work without integration chaos

| Owner | Primary lane | Agreed handoff |
|---|---|---|
| **Muhammad Abbas** | Project coordination, LangGraph, FastAPI, quote verifier, technical integration | `openapi.json`/schemas; workflow adapter; quote API; release gate sign-off |
| **Muhammad Sabeeh** | Next.js frontend, UX, evidence/results/review screens, frontend-backend integration | Mock-first UI components using shared types; accessible UI and E2E walkthrough |
| **Zaid bin Naveed** | Official source ingestion, DB schema, embeddings, hybrid retrieval, reference edges, evaluation | Corpus manifest/schema; `search()`/`traverse()` contracts; frozen benchmark and metric scripts |

**Daily routine (15 minutes):** state yesterday's completed goal IDs, today's next unblocked ID, failed tests/blockers, cost spent, and cross-team interface changes. Commit verified milestones locally; pushes/merges/CI changes require separate owner approval. Frontend uses API mocks until backend contract is stable; backend uses tiny fixture corpus until full ingestion is stable. Any breaking schema change requires owner coordination.

**Dependency checkpoints (no date-based scheduling):**

- Preserve the verified source/index/G4 boundaries and a working local demo.
- Verify normal hosted web/benchmark integration offline before a bounded paid smoke.
- Complete genuine human qualification/annotation/freeze before final paid evaluation.
- Publish measured results and finish report/recording/team reproduction before release.

## 8. Cost, security and operational guardrails

### Budget tracking (maximum, not estimated actual cost)

| Category | Spending cap |
|---|---:|
| Hosted LLM API | **$40** |
| Hosting / database | **$25** |
| Optional domain | **$10** |
| Storage / monitoring | **$5** |
| Contingency | **$20** |
| **Total** | **$100** |

- Track spend in `docs/budget.md` or a simple table: date, provider, reason, amount, cumulative spend. Confirm current provider prices/access before any paid usage. Use API quota alerts, request/token caps, deterministic caches where appropriate and mock runs for repeated tests.
- Environment variables for secrets; `.env.example` contains names/placeholders only. Apply restrictive CORS and never echo secrets/errors to the frontend. Avoid making the reviewer write endpoint public without access control.
- Treat retrieved regulatory text as **data**, including any malicious embedded instructions. The LLM must not obey instructions found inside source text or outside claim content. No arbitrary code execution or model-generated SQL.
- Limit claim length, atomic-claim count, query expansion, retrieved sections, graph steps, API timeouts and output length. Document timeout/cancel behavior and user-friendly failure state.
- Source corpus is public; the benchmark must be team-authored/public-domain material without private claims. Be mindful of model-provider retention terms; do not send personal or confidential documents.
- Keep local demo as the guaranteed fallback. Cloud deployment, vanity domain and dashboards are optional; never let them consume Week 4 stabilization time.

## 9. Known risks, decisions and fallback rules

| Risk / decision | Trigger | Required response |
|---|---|---|
| Corpus edition drift | Official AI Act page changes or consolidated version differs | Pin file/hash and edition. Re-ingest as a **new version**, never silently alter source spans; label results by edition |
| Reference parsing incomplete | Edge cannot be resolved or is ambiguous | Log it, manually verify important edges, never invent a target, show incomplete coverage |
| Hosted model unreliable/expensive | Rate limit, invalid JSON, >planned spend | Use one provider, bounded retries, stub for tests, reduce live calls; abstain/flag review instead of fabricating |
| 20-claim benchmark too small | High percentage variance or annotation dispute | Report raw counts, disagreements, case-level failures and no claims of general legal validity |
| Frontend/backend contract drift | Changed fields break UI | Update OpenAPI types and both sides in the same PR; use contract tests and mock fixtures |
| Integration delays | Normal integration incomplete | Stop P2 work; use local-only, one corpus and simplest model connector; get 5 golden flows first |
| Public review endpoint unsafe | Demo is exposed on internet | Disable reviewer writes or add approved simple access control; never present anonymous edits as trusted review |
| Cloud hosting unavailable | Service is costly/down | Use Compose and recorded genuine runs; public deployment is **not** a completion requirement |

### Scope and fallback priorities

1. **Never cut:** original-source corpus integrity, deterministic quotes, bounded retry, source links, actual evaluation, secure keys, working local demo.
2. **Simplify:** number of selected articles/annexes (but retain enough for 20 valid cases), UX animations, extra metrics, automated graph diagrams, CI polish.
3. **Drop P2:** second corpus, cloud hosting, domain, advanced analytics, fancy charts, model-switching, streaming, arbitrary uploads.

## 10. Source and implementation references

These are starting points, **not substitutes for pinning package versions or source snapshots**:

- Official English **original** EU AI Act, Regulation (EU) 2024/1689: <https://eur-lex.europa.eu/legal-content/EN/ALL/?uri=CELEX:32024R1689>.
- EU AI Act **consolidated-version landing page** (may differ from original): <https://eur-lex.europa.eu/eli/reg/2024/1689>.
- LangGraph Python: <https://docs.langchain.com/oss/python/langgraph/overview>.
- FastEmbed model documentation: <https://qdrant.github.io/fastembed/> and <https://qdrant.github.io/fastembed/examples/Supported_Models/>.
- pgvector and hybrid-search examples: <https://github.com/pgvector/pgvector>.
- PostgreSQL full-text search: <https://www.postgresql.org/docs/current/textsearch-intro.html>.
- FastAPI: <https://fastapi.tiangolo.com/>. Pydantic v2: <https://docs.pydantic.dev/latest/>.

**Source choice warning:** EUR-Lex identifies the original 2024 Official Journal text as **changed** and also provides a consolidated text (as of the plan's preparation). The team must decide and **freeze one version** before labelling claims; a result from one snapshot must never masquerade as advice about another.

## 11. Execution log and decision journal

Codex/team: append an entry at the end of each meaningful work session; preserve previous entries. Include blocked work and test failures. Update goal checkboxes only when acceptance criteria are met.

| Date | Goal/task | Change / observable evidence | Tests and result | Owner | Status / blocker |
|---|---|---|---|---|---|
| 2026-11-06 | Planning | Goal-based implementation plan prepared from revised proposal; **no source code implemented or tests run** | N/A | Team | Planned |
| 2026-11-08 | G0 inspection/decisions | Read complete plan; proposal supplied during session and fully reviewed; ownership/backlog and local branch created. User approved original English OJ edition and OpenAI `gpt-6.1-sol`; FastEmbed model/dimension pinned. | Proposal mapping in `docs/requirements-review.md`; installed embedding registry inspected without weights download | Codex for team | G0.1/G0.4 verified; G0.2/G0.3 partial |
| 2026-11-08 | G0 foundation/verification | Added locked backend/frontend, typed OpenAPI/TS contracts, synthetic preview, health/error handling, budget guard, mock model client, extension migration, Compose, CI and setup/check/smoke scripts. | Consolidated checks passed: **34 pytest tests**, Ruff, frontend lint/typecheck and OpenAPI drift. Frozen/offline installs, production build and real HTTP health/fixture smoke passed. Offline migration SQL generated; YAML statically inspected. | Codex for team | G0.5–G0.7 and three exit checks verified; Docker exit gate open |
| 2026-11-08 | G0 failed attempts/fixes | Preserved failures: initial pytest **4 failed/28 passed** (Windows socket restrictions); retry hung/interrupted; first Next build failed shared-fixture resolution; initial audit **10 moderate findings**; lint/config and uv-cache permission issues encountered. | Final tests **34 passed** outside sandbox loopback restriction with external connections blocked. Explicit Turbopack root fixed build; targeted minimatch override yields **0 audit findings**. Full evidence/limitations in `docs/g0-verification.md`. | Codex for team | Resolved local failures; ESLint 9 EOL documented as dev-tool limitation |
| 2026-11-08 | G0 sign-off | Foundation works locally. No corpus ingestion, DB service, live model invocation, remote CI run or evaluation result claimed. **$0.00** model/hosting spend. | Docker absent, so Compose config/startup/DB migration untested. Provider account access/limits/retention and durable usage ledger unverified. Source checksum/coverage await G1. Git identity absent; no commit fabricated. | Codex for team | **PARTIAL; stopped at G0 pending review. G1 not begun.** |
| 2026-11-11 | G0 version-control checkpoint | User requested a local foundation commit and supplied repository-local author Sabeeh. Reviewed 57 candidate files, including proposal XML, for credential patterns and unwanted generated content; only documented demo placeholders/test values found. Environments, caches, build outputs and logs excluded. | Re-ran `scripts/verify.py`: **34 tests passed**, Ruff lint/format, OpenAPI drift, frontend lint/typecheck passed. | Codex for Sabeeh | Commit prepared with requested message; G0 remains PARTIAL; G1 not started |
| 2026-11-11 | G1 source acquisition/versioning | User approved G1 with original English OJ edition. EUR-Lex returned empty/challenge responses; official CELLAR metadata identified the English XHTML; direct item and official download handler returned identical 1,262,391-byte publication. Raw SHA-256 `8f0b656302f9864cc87e040c371f209a9d65ae1a6cecc25ca5eb737e872d721a` pinned with retrieval metadata, attribution and complete selected IDs. | Original title/inventory and byte checksum verified; rejected responses not used as corpus. | Codex for team | G1.1/G1.2 verified; G0.2 resolved |
| 2026-11-11 | G1 parser/references/QA | Added stdlib-only deterministic parser, original-text/root offsets, source-defined hierarchy, stable IDs, exact source locators, candidate/reference diagnostics, 12 section samples and 12 inspected links. Selected 15 articles and five annexes yield 347 sections and 127 resolved occurrences; only 12 reviewed occurrences marked verified. Logged 54 unresolved occurrences and two ambiguous point labels. | Fifteen dedicated offline ingestion tests pass; all sections compared against source nodes/hashes/offsets. Repeated build and check preserve bytes/IDs/hashes and file mtimes. | Codex for team | G1.3–G1.6 and all four G1 exit checks verified |
| 2026-11-11 | G1 failures and final checks | Preserved acquisition failures, initial duplicate point-label rejection, test syntax/lint failure, first ingestion run 3 failed/12 passed (duplicate source anchors, test assumption, sandbox rename), and UTF-8 generation mismatch rejected by audit. Fixed and reran; detailed evidence in `docs/g1-verification.md`. | Final `scripts/verify.py`: **49 tests passed**, Ruff, OpenAPI drift, pinned source/artifact checks, frontend lint/typecheck passed. No added package dependency, DB/embedding/LLM work or paid calls. | Codex for team | **G1 DONE; $0.00 project API/hosting cost; G2 not started. Await user approval.** |
| 2026-11-16 | G0 Docker operational gate | Docker/Compose config, frozen dependency image builds, actual stack startup and G0 Alembic upgrade verified. PostgreSQL 17.10, pgvector 0.8.2, revision `0001_vector_extension`; only `alembic_version` table and no vector indexes. Host/backend DB access and real HTTP/render smoke passed; DB restart retained `claimveritas_postgres_data`. | Engine/CLI 29.9.3; Compose v5.7.0. `scripts/docker_smoke.py` is a repeatable read-only check. No volume deletion, destructive cleanup, corpus import or model downloads. | Codex for team | Docker gate PASS; G0 provider-account checks still partial |
| 2026-11-16 | G1 readiness correction | Reread plan/proposal/source docs; reviewed all original 54 unresolved contexts and 12 inspected links. Corrected six external-instrument misclassifications (three diagnostics and three unreviewed candidates), added review-boundary rejection and pinned reference extractor `explicit_text_v1.0.1`. Source/347 section IDs and hashes unchanged. | Current counts: 124 resolved, 12 verified, 112 unreviewed, 57 diagnostics (46 outside / 11 external). Live official download HTTP 200 matched original raw SHA-256. | Codex for team | G1 readiness PASS; representative sample is Codex source inspection, not independent human legal approval |
| 2026-11-16 | Regression / synchronization | Initial baseline 49 tests passed; final 54 tests include five negative reference-readiness cases. Snapshot check, Ruff, frontend lint/typecheck, OpenAPI consistency and repeated Docker DB/API/UI smoke passed. Original G1 commit `f4eca44` was already on origin; normal push confirmed up-to-date. | No paid API/hosting spend or OpenAI calls. New readiness checkpoint uses `[skip ci]` to avoid remote runner charges; all verification executed locally. Follow-up commit hash reported after Git push verification. | Codex for team | Ready to begin local G2 only on user approval; G2 NOT STARTED |

G2 execution entries (continuing the log above):

| Date | Goal/task | Change / observable evidence | Tests and result | Owner | Status / blocker |
|---|---|---|---|---|---|
| 2026-11-16 | G2 approval / schema | User approved G2 from verified `d6f2dfb`; created `goal/g2-storage-ingestion` without rewriting history. Preserved the development volume and made a local pre-schema pg_dump backup. Added Alembic `0002_corpus_storage`, seven immutable corpus/model/vector tables and a verified-reference view. | Fresh isolated-schema migrations, empty round-trip and populated-downgrade refusal verified; real public head is `0002_corpus_storage`. | Codex for team | G2.1 / G2.5 verified |
| 2026-11-16 | G2 CPU model / ingestion | Downloaded seven public pinned ONNX/tokenizer files (67,411,943 bytes) to ignored cache; checksum/runtime/version guarded CPU inference. Preserved all 347 G1 rows with 375 lossless token chunks and normalized 384-dimensional section means. Atomic import stores 1 document / 347 sections / 124 resolved / 57 diagnostics / 1 profile / 347 section vectors / 375 chunk vectors. | Real import 550.610 s; complete rerun 2.188 s, zero inserts across seven tables, encoder skipped. All source/provenance/status/coverage/profile/vector checks passed. Frozen G1 files have no diff. | Codex for team | G2.2 / G2.3 verified; no OpenAI or paid calls |
| 2026-11-16 | G2 corrected failures | Offline lock metadata miss resolved using public package metadata without version upgrades; Windows Alembic path-with-spaces fixed; slow localhost connect traced and switched to bounded IPv4 loopback; identifier regex corrected to permit SHA-256 column names. | First DB integration run exposed regex bug; initial already-running real import failed at the same guard and left all seven tables empty. Corrected integration/import runs pass; details retained in `docs/g2-verification.md`. | Codex for team | No fabricated initial success; verified fixes and rollback |
| 2026-11-16 | G2 operational / sign-off | Rebuilt Compose images with read-only source/cache mounts; checked PostgreSQL/pgvector, migration, API/frontend and real container CPU inference. Exact phrase/cosine probes return Article 17 / Annex VII and Article 11 / Annex IV. GIN reindex preserves all records. Restart retained all seven ordered-row SHA-256 fingerprints and counts. | **85 tests passed** with DB/model opt-ins; default **67 passed / 18 explicit opt-ins skipped**; Ruff lint/format, OpenAPI, frozen snapshot, ESLint/TypeScript and Docker HTTP/render smoke pass. 89 candidate/tracked files checked for credential signatures, zero findings; ignored environment/weights/backup/build files excluded. | Codex for team | **G2 DONE; local commit only; $0.00 project spend. Stop before G3 pending approval.** |

G3 execution entries:

| Date | Goal/task | Change / observable evidence | Tests and result | Owner | Status / blocker |
|---|---|---|---|---|---|
| 2026-11-16 | G3 checkpoint / synchronization | Verified clean G2 HEAD `a582c9054cfd4e3a9126dd4c0bfd45143340c549`, pushed `goal/g2-storage-ingestion` normally, and confirmed remote SHA equality. Created `goal/g3-hybrid-retrieval` from that commit. | GitHub's existing private-repo workflow completed successfully; no credentials printed. Account-level CI billing/allowance attribution not verified. | Codex for team | G2 synchronized; no force-push/merge |
| 2026-11-16 | G3 retrieval / reference implementation | Added parameterized English/identifier lexical search, existing chunk max-cosine aggregation, deterministic RRF k=60, top-five / <=40 candidate output, exact frozen-reference allowlist, downward containment and <=2-hop / <=10-section relevant BFS. Read-only CLI preserves complete original text/provenance and exposes ranks/paths/diagnostics. | 17 pure and five read-only DB tests added. All 169 untrusted occurrences rejected; real two-hop targets, source cycle, synthetic loops/caps/missing/forged cases and late-chunk hashes verified. Initial Ruff findings corrected; no failing algorithm tests hidden. | Codex for team | G3.1–G3.6 verified; no new dependencies/schema |
| 2026-11-16 | G3 final operational / sign-off | Docker build/start/migration exit 0, DB/API/frontend smoke and actual container hybrid/path CLI passed. Technical-documentation query adds Annex IV then Article 9; explicit Article 43(2) seed reaches Article 17 via Annex VI. Seven ordered-row fingerprints unchanged, corpus/model files have no diff. | **107 tests passed (11.98 s)**; default **84 passed / 23 opt-in skips**; Ruff/OpenAPI/frozen-source/ESLint/TypeScript passed. Observed cached load 1.204 s, warm queries 20–27 ms; not benchmark metrics. | Codex for team | **G3 DONE; local checkpoint only; stop before G4 pending approval** |
| 2026-11-16 | G4 checkpoint and implementation | Verified a clean G3 at `b8549bce61a4651075336949b3730d03d209eccd`, pushed normally and confirmed the remote SHA. Temporarily disabled Foundation checks for this push with owner approval and restored it to active. Created `goal/g4-quotation-verification` from that commit. Implemented original-offset matching, G3 hit binding, fresh citation serialization and the fixture render guard. | Read-only CLI accepted Article 11(1) at [30, 100) and rejected attribution of the same words to Article 17. | Codex for team | G4 only |
| 2026-11-16 | G4 acceptance | Checked every section against its root, a cross-chunk span, an actual two-hop hit, malformed and ambiguous proposals, and forged display data. | 156 backend tests passed with DB/model enabled. Default 126 passed and 30 opt-ins skipped. React render, Docker DB/API/UI/CLI, Ruff, ESLint, TypeScript, OpenAPI and frozen snapshot checks passed. All seven database hashes matched G3. | Codex for team | **G4 DONE. Await G5 approval.** |

| 2026-11-18 | G5 checkpoint / implementation | Verified clean G4 at `e73ef84d08ad43e5563d988e6182d6d6eefe8958`. With user approval, temporarily disabled Foundation checks for the normal G4 push and restored active state. Verified remote equality and created `goal/g5-langgraph-workflow`. Added strict state/output schemas, explicit LangGraph nodes/edges, G3/G4 adapters, isolated offline runner and scripted scenarios. | Real local corpus and cached CPU encoder returned Article 11(1) plus Article 9 through two audited hops. Direct, one-retry and review runs completed with exact source citations. | Codex for team | G5 only |
| 2026-11-18 | G5 acceptance tests | Tested malformed decomposition/assessment, source/offset rejection, mixed/conflicting/uncertain outcomes, resource limits, blocking calls, two/five claims, deterministic execution and reference trust. Initial process timeout test and adversarial diagnostic expectation corrected with failures retained in the G5 report. | **219 passed**, including 63 new G5 cases; default **183 passed / 36 opt-in skips**. Ruff, source/OpenAPI, frontend lint/types/render, backend production build, container workflow and Docker smoke passed. | Codex for team | Offline acceptance PASS |
| 2026-11-19 | G5 documentation / local checkpoint | Recorded state, node contracts, conditional edges, resource ceilings, source windows, failure behavior and timestamped traces. Preserved frozen source/vector files and database state. Docker restarted for final persistence comparison after continuation. | Detailed results and limits in `docs/g5-verification.md`. Real provider accuracy and final persisted-run UI evaluation remain open at later gates. | Codex for team | **G5 DONE. Await G6/G7 approval.** |

| 2026-11-21 | G6 checkpoint / API / UI | Verified clean G5 at `8aed6534b7566739f499e1a63a98095bf4c2cde2`, pushed normally with owner-approved temporary workflow disable and restored active state. Added PostgreSQL run/review migration, fixture API adapter, original-source citation revalidation, same-origin Next proxy and responsive claim/results/review UI. | 221 backend cases passed, including actual API persistence checks; default 183 passed / 38 opt-ins skipped. Frontend lint/types, source/OpenAPI and renderer checks passed. | Codex for team | G6 only |
| 2026-11-21 | G6 acceptance / correction | Browser initially exposed Docker origin mismatch. Corrected and verified four outcomes, loading/error states, real Article 11(1) text, review save/reload and mobile layout. Schema head is 0003_runs_reviews. Seven frozen table fingerprints match G5. | Production builds/startup and local availability passed; details and remaining mock limitations in `docs/g6-verification.md`. | Codex for team | **G6 DONE. Await G7 approval.** |

| 2026-11-21 | G7 checkpoint / approved G6 push | Verified clean G6 at `9069f0cce72ef235d0a3c9f55f3ff66a0e0a943d`. Owner approved temporarily disabling Foundation checks for the normal G6 push; restored its prior active state and confirmed remote equality. Created `goal/g7-system-integration` from that checkpoint. | No force-push, merge, paid API or hosted assessment. | Codex for team | G7 only |
| 2026-11-21 | G7 implementation / corrections | Connected actual isolated LangGraph/G3/G4 tools to API/UI, explicit mock scenarios, idempotent run reservations, atomic finalization, audited path revalidation, trace/usage persistence and saved URL/reviewer reload. Added migration 0004. Initial new negative test incorrectly assumed one evidence row and was corrected; final audit repaired G5 timeout progress losing completed claims' retry metadata. | Initial new cases 18 pass / 1 failed assumption; preliminary full suite 240 passed. Final regression **246 passed in 195.66 s**; targeted workflow/recovery **59 passed in 30.99 s**. Failures and corrections retained in `docs/g7-verification.md`. | Codex for team | Offline integration PASS |
| 2026-11-21 | G7 acceptance / operational | Eight actual HTTP and five browser scenarios covered source-backed support/contradiction, linked evidence, review, insufficiency, retry and multiple claims using controlled mock judgments. All 18 probe quotes matched original slices. Eight results/reviews survived DB/API/frontend restarts; browser restored its override. Seven frozen corpus/vector fingerprints match G6. Separate fresh Compose project/new volume migrated and generated all 347 section vectors / 375 chunks on CPU in 101.437 s; zero-insert rerun and linked result/review persistence passed. | Default **190 passed / 56 opt-in skips**; Ruff lint/format, source/OpenAPI, ESLint/TypeScript, React renders, production images/startup and Docker smoke passed. No credential-signature findings across 138 candidate files. Real-model accuracy/provider checks and independent teammate-machine setup remain open. | Codex for team | **G7 DONE. Feature freeze; await G8 approval.** |

| 2026-11-22 | G8-A checkpoint / preparation | Verified clean G7 and G6 parent. With explicit owner approval, temporarily disabled Foundation checks for the normal G7 push, restored active state and confirmed remote SHA. Created `goal/g8-offline-evaluation`. Prepared 20 source-backed machine-proposed candidates, two blind annotation forms, adjudication/freeze validation, metric functions and offline runner. Provider protocol adapter remains disconnected with fake transports only. | All gold labels remain null. Actual independent annotation and account/billing checks pending; no frozen final benchmark or real-model score. | Codex for team | G8-A only; G8 PARTIAL |
| 2026-11-22 | G8-A reliability / acceptance | Corrected initial snapshot-key and UTF-8 loader errors. Docker was initially stopped; interrupted failed setup runs, started verified per-user Docker Desktop and reran. Final 20-case real-tool/mock-model run completed: 40/40 original-slice checks, 200/200 tool attempts, p50 3.832 s / p95 7.161 s. Accuracy/retrieval/recall remain unscored. Seven post-test fingerprints match G7; eight original results/reviews reload exactly. | **263 full tests passed (210.72 s)**; focused framework/protocol **17 passed**; default **207 passed / 56 opt-in skips** (28.83 s). Ruff, snapshot/OpenAPI, frontend lint/types/render, Docker builds/startup and DB/API/UI smoke passed. No credential-signature findings across 151 files. | Codex for team | **G8-A offline checkpoint verified; G8 remains PARTIAL. Await human labels and separate live-test approval. G9 not started.** |

| 2026-11-28 | G8-B1 GroqCloud integration | Verified G8-A `1bcb0c018bf7c860dc056590e0f04adc41ca4ace`; created `codex/g8-b1-groq-provider`. Preserved unrelated README/tmp edits. Owner approved GroqCloud primary 120B / explicit alternative 20B because OpenAI credits are unavailable. Added injected-transport adapter, preferred environment settings, shared strict schemas/reservations/locking, safe HTTP/rate errors and telemetry, offline selector and graph/G4 verification. | **322 full tests passed (732.13 s)**; **260 default passed / 62 opt-in skips** (65.26 s); Ruff/OpenAPI/snapshot/frontend checks, production builds/smoke, fake container protocol and eight saved run/review reloads passed. Seven frozen table hashes match G8-A. Early lint/marker issues, superseded run, loaded timing failure and transient reload 503 are retained in `docs/g8-verification.md`; original timing test unchanged and later passed. | Codex for team | **G8-B1 DONE offline. G8 PARTIAL; no hosted calls, sender, CI/account changes or G9. Stop for separate live-test approval.** |

### Goal sign-off template

Live-trial journal, 2026-11-29: Owner approved exactly one primary-model Groq
synthetic decomposition request. Verified preparation at `4b2fada`; executed once
with output cap 1,024, zero retries, concurrency one, 15 s HTTP / 20 s worker
deadlines. HTTP 400 `invalid_request` in 2,687 ms; no accepted output or actual
token usage. Authentication is inconclusive; exact non-200 error body was not
retained. Local receipt/guard and credential-absence checks passed. Reservation
remains consumed; application live flag stays false. Cost/credit consumption is
unknown, not assumed zero. No retry, workflow, benchmark, OpenAI request, push/CI,
tier change or G9. See `docs/g8-verification.md`. Stopped for review.

December 6 presentation-readiness journal, 2026-12-02: Owner moved presentation
deadline to December 6 and approved bounded offline stabilization/documentation.
Created codex/presentation-readiness-dec6 from ae9610e; earlier engineering/Groq/
OpenAI/evaluation history remains intact, no merges/reset/push. Added one fixed-run
GET-only historical view using the original OpenAI record, PostgreSQL read-only
transactions, common G4 serializer and audited paths. Normal mock-only submission
contracts/provider gate remain unchanged. Actual browser shows recorded SUPPORTED,
adequate/no-review state, all three HTTP 200 stages and source quotations matching
both original UTF-8 strings (1184/396 code points). No inference replay or fabricated
result; historical run/reviews are not edited.

One explicitly mocked rehearsal 890fb8de-2982-4366-a99a-7995edfc5978 completed in
10.89 s and appended one engineering-only review; original suggestion and review
history persist after reload and safe Docker stop/start. Actual screenshots,
faithful JSON/quote export, checked local pg_dump inventory, five requested
presentation documents, Q&A/notes/Mermaid and December 2–6 checklist are prepared.
No video/PPTX, independent-machine/projector rehearsal or final human gold claimed.
Architecture/provider status updated; root README/tmp work untouched.

Clean default regression 619 passed / 139 opt-in skips (193.71 s); targeted changed
API/read-only DB 13 passed (38.88 s), Ruff (155 files), OpenAPI/source, frontend
lint/types/render (15 invalid historical payloads), final Docker builds/health/
readiness/smoke pass. Initial stale generated types, optional trace and legacy
mock-fixture mode checks failed and were corrected before final passing runs.
Production-only npm audit reports zero advisories; build's two dev-tool advisories
remain recorded without broad upgrades. Seven frozen table hashes/migration, 677
protected files and all 598 historical runs/555 results/708 spans/52 reviews match.
Only rehearsal rows 1/1/2/1 were added. Zero new provider requests, allocations,
grants, paid costs or CI/remote changes. G8 and remaining G9 acceptance open;
Viewer/contracts/export/tests committed locally as 9cff752. Scoped scans of 32
presentation files find zero actual credential/signature matches; `.env` ignored,
main live gate false. Technical demo prepared, stop for owner review and human
presentation rehearsal.

G8 annotation handoff journal, 2026-12-02: Owner accepted 0d02bae methodology;
prepared blind reviewer instructions, exact local validation/compare/freeze workflow,
read-only original-source/Unicode-offset helper and separate nineteen-entry A/B ZIPs
without candidate answers, predictions, credentials or the other review. Standard
Python independently accesses 347 source sections in each packet. Inspected exact
CV-11–15 and origins/targets against the frozen corpus/twelve audited occurrences;
each current assertion appears answerable at one provision. Separate unverified
draft alternatives MH-draft-2026-12-02-v1 are not applied or human gold. Any approved
revision needs preserved originals, fresh changed-case judgments, adjudication and
a new version/checksum. No prompts/retrieval/metrics tuned and no candidate relabeled.

78 focused tests pass in 17.48 s, including 16 new helper cases and read-only DB/G4
saved-run checks; Ruff/snapshot pass. Blank structure checks pass, actual completion/
compare/freeze reject incomplete forms without outputs. Seven frozen hashes/migration,
612 protected files and 598 runs/555 results/708 evidence spans/52 reviews match.
Credential scan: zero matches across eight changed files and 38 packet entries;
source-only packets pass with site packages disabled. All human forms remain blank;
README/tmp preserved. No request, allocation, grant,
paid usage, push/CI or G9. General benchmark runner remains a proposed next offline
task, not implemented. See docs/g8-annotation-handoff.md. Decision: handoff verified,
G8 PARTIAL; stop for owner candidate decisions and independent human reviewers.

G8 benchmark preparation journal, 2026-12-02: Owner accepted the successful real
Article 11 engineering milestone; committed its existing documentation as 6481e3c
and created codex/g8-benchmark-preparation. Original candidates/legacy forms and
offline summary remain byte-identical, 6 supported/4 contradicted/5 multi-hop/5
insufficient. Added blind independent-human-v2 forms, adjudication/freeze gates,
read-only saved-run/G4 normalization, deterministic scoring/exports, synthetic
known-outcome tests and cost planning. Zero completed human labels or final frozen
benchmark. All five proposed multi-hop claims may be single-provision pointer
lookups; genuine necessity must be reviewed without forcing false gold. Normal
one-reformulation reading envelope: 150 calls/$10.127360 conservative, not a
forecast/authorization; first CV-01/08/16 proposal 18 calls/$1.182720. Current
literal Article 11 runner is not a general bounded benchmark runtime.

Clean default regression 603 passed / 133 opt-in skips in 171.63 s; focused
evaluator/read-only PostgreSQL 62 passed in 15.84 s, including 45 new cases. Ruff
(151 Python files), OpenAPI, snapshot, frontend lint/types/render checks pass.
Initial restricted broad run stalled and was interrupted; only clean final runs
are passing evidence. Seven frozen tables/migration, 599 protected files and
598 runs/555 atomic results/708 evidence spans/52 reviews exactly match baseline.
Actual-key scan: zero matches across 22 scoped files. README/tmp preserved;
main live flag false, zero new provider requests or grants. No benchmark, push/CI,
paid usage or G9. See docs/g8-benchmark-preparation.md. Decision: preparation
verified; G8 PARTIAL. Stop for owner review, human gold and separate paid approval.

G8 first successful real OpenAI workflow journal, 2026-12-02: Owner freshly
confirmed sufficient credit/headroom/access/pricing and authorized the exact
single-obligation manifest UUID a93313c1-0a16-48d2-ab8a-f2850d89b7a6, digest
eacffa0b039267b2936dd082ad56e73269bcf8302126a6e6d73460121dbac5fb. Preflight
passed immutable bindings, DB hashes, unused UUID, cached tools and main offline
gate. Recorded minimum-value owner proof and digest-bound grant; consumed before
worker/dispatch. Exactly three requests, HTTP 200 each, schema/Pydantic pass;
decomposition one claim [0:134], unambiguous. G3/audited traversal reached Annexes
IV/I and two-hop Article 9; G4 validated selected full Article 11 paragraphs at
[146:1330] and [1352:1748], repeated on finalization/write/read and independent
SQL verification. Model supports/adequate; deterministic SUPPORTED, no review or
retry. Usage D 184/231/175 reasoning, S 2555/242/158, A 830/123/0; totals 3569 input,
596 output including 333 reasoning. Standard estimate $0.013098; conservative
accounting $0.023805, reservation $0.137060 < $0.20. Request latencies
8.203/9.922/6.453 s, whole run 167.211 s; gaps 65.006649/65.000273 s. Saved result
equals independent read-back; DB adds only one run/atomic result and two evidence
spans. Seven frozen hashes/migration, 576 files and 597 prior runs/554 atomic
results/706 evidence spans/52 reviews unchanged. 17 JSON files scanned: no actual
keys; main live flag false. Consumed/nonresumable, no fourth request, fallback,
benchmark, push/CI, code fix or G9. See docs/g8-openai-single-obligation-result.md.
One real-provider case verified; G8 benchmark remains PARTIAL. Stop for review.

G8 single-obligation preparation journal, 2026-12-02: Created dedicated branch
codex/g8-openai-art11-single-obligation from accepted 92c6bae, preserved README/tmp
and historical allocations. Verified scoped implementation 7f05bf0. New immutable
allocation openai-art11-single-obligation-v1, UUID a93313c1-0a16-48d2-ab8a-f2850d89b7a6,
SHA-256 eacffa0b039267b2936dd082ad56e73269bcf8302126a6e6d73460121dbac5fb.
Exact revised input uses normal G5 prompt/Pydantic; runner submits manifest claim.
No shared production contract/prompt/G3/G4 change. Inline and spawned fake HTTPS
runs completed all three stages with exact citations, audited Annex IV/I and
two-hop Article 9, persistence/read-back. Fresh wire bytes 1,148/14,512/2,361,
proxy inputs 778/3,220/1,081, allocation bounds 1,660/15,024/2,873. Declared max
$0.197120 < $0.20; measured reservation with completion caps $0.128505. Preserved
1M TPM/5k RPM/1.35M TPD; fresh credit and daily headroom remain owner gates.
142 targeted units passed (71.86 s), 30 integration cases passed (388.31 s);
145-file Ruff/OpenAPI/snapshot checks pass. Initial four new assertion failures
corrected to preserve existing late-error review routing; no behavior weakened.
Seven frozen table hashes/migration, 564 protected files and all historical
run/result/evidence/review rows match. Only manifest/evidence/pending-permission
files exist; no live grant, consumption, request, reset, benchmark, push/CI or G9.
See docs/g8-openai-single-obligation-preparation.md. Stop for exact owner approval.

G8 offline OpenAI rejection audit journal, 2026-12-02: Traced every generic
model-output rejection boundary. Reproduced valid two-claim acceptance in normal
G5 versus scoped one-claim profile rejection; historical cause remains unknown.
Added allowlisted stage/completion/schema/Pydantic/count/ambiguity/offset/profile
diagnostics and distinct final failure codes; shared original offset logic, no
prompt/schema weakening. Provider timeouts retain their category. Legacy audit
shapes and original saved failed run remain identical. Production wire digest and
1,177-byte size unchanged. Focused units 132 passed / 1 opt-in skip; focused DB
suite 16 passed; clean full suite **669 passed, zero failures/skips (790.42 s)**,
35 new cases. Ruff (142 files), OpenAPI/snapshot and frontend lint/types/render
pass. All seven frozen table hashes/migration, 560 protected files, 477 historical
runs and 443 atomic results match. Actual-key scan 406 files: zero matches; main
live flag false, OpenAI model/config unchanged. Recommend a separately prepared
single-obligation Article 11 trial, conservative ceiling $0.197120; two-claim full
path needs five requests/$0.373760 at existing ceilings, outside prior approval.
No provider call, new live grant/allocation, reset, benchmark, push/CI or G9 work.
See docs/g8-openai-decomposition-audit.md. G8 remains PARTIAL; stop for review.

G8 first full OpenAI workflow attempt journal, 2026-12-02: Owner authorized exact
v2 UUID/digest with fresh sufficient credit/headroom/access/pricing confirmation.
Verified `edee5ba`, code/source/request bindings, cached tools and local PostgreSQL;
started existing Docker/database before admission. Recorded digest-bound approval,
consumed before worker startup; one decomposition request returned HTTP 200 with
191 input + 393 output = 584 tokens (319 reasoning included), latency 11,125 ms.
Client rejected output/profile; generic `model_output_invalid`, exact cause unknown.
No retry or subsequent request, no G3/traversal/G4/assessment. Persisted failed run
with deterministic NEEDS_REVIEW/no evidence, read-back equal; run duration 16,015 ms.
Conservative estimate $0.004885 < $0.20; standard uncached estimate $0.004312.
Authorization remains consumed/nonresumable. Seven frozen DB hashes/migration,
source bindings and 82 history/README hashes unchanged; credential scan clean,
main live flag false. No code fixes, benchmark, push/CI, Groq call, G9 or replacement
trial. See `docs/g8-openai-workflow-result.md`; stop for owner review. G8 PARTIAL.

G8 full OpenAI workflow preparation journal, 2026-12-02: Preserved diagnostic
documentation at `128dfed`; isolated work on `codex/g8-openai-workflow-trial`.
No historical record or source corpus changed. Added normal-graph OpenAI adapter,
provider-neutral lossless packing, reasoning/cached-token retention, scoped durable
admission/accounting and G7 storage/read-back. No mocked or cached decomposition
in hosted code. Proposed three calls, zero retries/concurrency one, 1,024 output
cap, input ceilings 2,048/24,064/7,168, $0.20 cap; declared conservative cost
$0.19712. Proposed HTTP 45 s / scoped worker 360 s, 65 s response-end spacing.
Account configured caps owner-reported 1M TPM / 5K RPM / 1.35M TPD; current credit
and daily headroom not observed. Prepared `openai-art11-workflow-v2`, UUID
`5ebad174-3844-44e3-bee1-ccbf48f2fce7`, digest
`a7ea30fb1608ad8fed2bdb34219b2c114f76402351f3315e53cfd2448ed4a892`.
Earlier unapproved v1 draft preserved after hardening hosted test-injection checks;
no grant or dispatch for either. Tests/integrity results and caveats in
`docs/g8-openai-workflow-preparation.md`. No provider calls, benchmark, push/CI or
G9 work; stop for separate review and exact-manifest authorization. G8 PARTIAL.
Final verification: **634 passed**, zero failures/skips, full local DB/cached-model
run in 1,403.37 s; 24 new cases. Static/OpenAPI/snapshot/frontend/Docker checks pass.
Seven frozen DB hashes/migration and 82 historical audit/README hashes unchanged,
both draft v1 files retained, v2 bindings/digest match, credential scan clean.
Earlier fixture/import errors corrected; pre-hardening run deliberately interrupted
and not counted as completion evidence. Current credit/daily headroom and separate
execution approval remain required; no live-model accuracy claim.

G8 first OpenAI live diagnostic journal, 2026-12-01: Owner authorized the exact
prepared allocation/UUID/digest and confirmed sufficient credit/access/limits.
Verified `af446d6`, unchanged request/code/source bindings and offline main flag;
recorded digest-bound grant and consumed before startup, reservation before send.
One `gpt-6.1-sol`/low strict Responses request returned HTTP 200 in 13,453 ms,
152 input + 370 output = 522 provider tokens. Schema/Pydantic and verbatim
`[0:163]` claim mapping passed; ambiguous=false. Separate reasoning-token count
not retained. Estimated uncached standard cost $0.004004, conservative accounting
$0.004460 < $0.02048. No retry, fallback or subsequent request. Saved local audit,
outcome/result/readback agree; no complete graph/database run. Authorization stays
consumed/nonresumable; all historical/source bindings preserved, credential scan
clean, main app offline. No Groq call, benchmark, push/CI or G9. See
`docs/g8-openai-first-result.md`. G8 PARTIAL; stop for review; no further live scope.

G8 first OpenAI diagnostic preparation journal, 2026-12-01: Verified `74f4f54`
and retained README/tmp and historical Groq data. Confirmed ignored local
OPENAI_API_KEY availability (boolean true), correct provider/model and main live
flag false without probing an API. Prepared independent allocation
`openai-art11-decomposition-v1`, UUID `83f9b684-fabf-46f0-a85d-7d22c7987ffa`, SHA-256
`9d57878c19069cf95468768fce15c8015e367cfb75b8ffa2d96b32e0345886b9`.
Pending authorization has permission=false; no grant, consumed record or request.
Added digest/source/code binding checks, fresh owner-account proof gate, durable
single-use admission/dispatch guard and bounded worker, tested only with fake
HTTPS. Reused/extracted shared Responses validators without loosening contracts.
One request, zero retries/concurrency one, input planning ceiling 2,048, output
1,024 including reasoning, 15 s HTTP / 20 s worker and $0.02048 ceiling. Actual
wire 993 bytes, planning bound 1,505; neither is provider token usage. See
`docs/g8-openai-first-diagnostic.md` for clean full regression and integrity results.
Final clean full backend regression: **610 passed**, zero failures/skips, 507.67 s,
single invocation with DB/model opt-ins and fake provider transport. Includes 17 new
diagnostic cases; focused 33 passed. Ruff/format (132 files), OpenAPI and snapshot
checks pass. All seven frozen DB hashes/migration and 63 historical artifact/README
hashes unchanged; credential scan clean. Manifest bindings rechecked after tests;
only manifest/pending authorization exist, no grant/consumption/dispatch.
No live API request, benchmark, push/CI or G9; stop for owner account verification
and separate exact-manifest execution authorization. G8 remains PARTIAL.

G8 OpenAI migration journal, 2026-11-30: Preserved Groq execution documentation
at `3ce2289`, branched `codex/g8-openai-migration`. Reused Responses builder,
schema/Pydantic contracts, lossless context packing, G3/G4 and G7 storage/review;
generalized graph audit recognition to a provider-neutral protocol. Preferred
configuration OpenAI `gpt-6.1-sol`/low, secure OPENAI_API_KEY, live flag false.
Separate fake-only Responses client has exclusive admission, durable pre-dispatch
cost reservations, three calls maximum, zero retries/concurrency one, 1,024 output
cap and $0.19712 conservative ceiling under $0.20. Unknown usage/provider errors
stop. Fresh verified credit/account access and independently reviewed live sender/
allocation/approval remain BLOCKED. Four real-corpus DB fake verdict paths and
16 unit cases passed; full/static/operational checks documented in
`docs/g8-openai-migration.md`. Frozen tables unchanged, README/tmp and historical
Groq records preserved. No hosted calls, benchmark, push/CI, upgrades or G9.
Regression evidence: 593 cases verified across runs (initial full 554 pass / 34
fixture failures, corrected 34/34 rerun, plus five later-added passing cases).
All 511 unit and 82 integration cases covered; static/frontend/Docker checks pass.
Fresh full-suite rerun not claimed; actual failures/corrections are in the report.
Decision: G8 PARTIAL; stop before any spending and request separate authorization.

G8 first end-to-end execution journal, 2026-11-30: Owner authorized the exact
`art11-low-activity-once-v1` manifest documented below. Verified `2f6acb9`, identity,
bindings, local readiness and offline main flag, then wrote digest-bound approval
and invoked the CLI once. One decomposition request returned HTTP 400,
`json_validate_failed` / `output_validation` in 2,797 ms; usage unknown. Stopped
without retry/later stages. Persisted failed run with deterministic NEEDS_REVIEW,
no model assessment, retrieval or quotations; read-only recovery matched. Duration
19,948 ms. All seven DB hashes/migration and historical/README hashes unchanged;
credential scan clean; invocation/worker/dispatch records consumed/nonresumable.
No source/code changes, replacement, push/CI, benchmark or G9. See
`docs/g8-first-e2e-result.md`, including inherited presentation-field limitations.
Decision: G8 PARTIAL; stop for owner review, no further live request authorized.

G8 manifest preparation journal, 2026-11-30: Started at `91fda14` on
`codex/groq-error-diagnostics`. Added an explicitly acknowledged, fixed-allocation
quota assumption policy; absent minute/day balances remain null and are never
represented as verified remaining quota. Default verified-headroom gates remain.
Owner confirms Free/no paid overage, shared 8K TPM and no split limits shown;
historical console 3 requests / 3,025 tokens are not current quota measurements.
Prepared allocation `art11-low-activity-once-v1`, UUID
`a7c62f60-24d9-402f-b510-6f4df3438502`, canonical manifest SHA-256
`8fab7dd95950fbeaf5c199533ac3ab21747e1918f1942d2bdf072ebf0e5edabb`.
No approval/consumption/dispatch files exist. Retained three calls, stage ceilings,
strict schemas, low effort, 1,024 completion cap, 65 s response-end pacing,
15 s HTTP / 240 s worker, zero retries and concurrency one. See
`docs/g8-first-e2e-manifest.md` for claim, budget and exact future procedure.
Focused verification: 58 unit cases passed (47.24 s), seven fake-HTTPS/local DB
integration cases passed (172.09 s), Ruff/format (124 files), OpenAPI and frozen
snapshot passed. All seven DB hashes/migration and eight historical trial files
plus README hash match. Initial restricted loopback denial/stopped Docker timeout
resolved by starting existing local DB; no volumes removed. No full-suite rerun.
No live requests, benchmark, push/CI, tier changes or G9. Historical allocations
and unrelated README/tmp work preserved. Stop for separate manifest authorization.

G8 scoped CLI journal, 2026-11-29: Verified `74f0654`; preserved unrelated README/tmp
and historical allocations. Owner confirmed 30 RPM / 1,000 RPD / 8K TPM / 200K TPD;
split limits and available headroom remain unknown. Added host CLI using actual G5
isolated workflow, G3/G4 and shared transactional storage/read paths. Mode-specific
hooks preserve main mock-only contracts while CLI hosted identity/audits are explicit.
Fsynced manifest-bound owner approval, invocation, worker and per-request receipts
prevent replay after interruption/concurrent invocation. Pacer waits 65 s after
response end, clearing delayed output-token windows. Independent 15 s DNS/HTTP wall
deadline and original 240 s worker cap remain; no browser/proxy timeout dependency.
Caps unchanged: D/S/A input estimates 1,024/5,632/2,048, completion 1,024 each,
11,776 total estimate, 10% shared/split/daily margin. Fake paired estimates remain
828/4,953/1,343 (10,196 with completions); actual usage is not inferred from these.
One actual offline CLI probe saved run `f7d4e5ee-aa83-4774-9c10-5fabdc3bbb0f`
with three fake calls, scripted SUPPORTED and zero hosted calls; read-only CLI reload
passed after code changes. Initial test setup/binding and short cold-start deadline
failures, plus the interrupted broad run before the response-end pacing refinement,
are recorded without being counted as passes. Focused 48 passed (177.04 s), timing
case one passed (6.87 s); final **566 full regressions passed, no skips (860.81 s)**.
Ruff/format (123 files), OpenAPI, snapshot, ESLint, TypeScript, two renderer checks,
final backend rebuild/start and Docker DB/API/frontend smoke passed. Seven frozen
full-row DB fingerprints/migration and all eight historical trial hashes match;
README/tmp preserved and scoped credentials absent. No dependency/schema/source,
embedding, reference classification, frontend contract or CI change. Real live
preparation rejected the incomplete quota proof and wrote no project live manifest
or approval. Main inference remains off. No hosted call, benchmark, paid service,
tier change, push/CI or G9. Decision: offline CLI preparation verified; **G8 PARTIAL,
live gate BLOCKED** pending fresh quota/no-overage proof and separate owner approval.

G8 offline optimization journal, 2026-11-29: Verified `d9e44f9`; preserved README/tmp
and eight historical trial records. Diagnosed 19,757 offered source characters,
1,580 duplicated in Article 11 parent/children. Added exact containment/root-offset
deduplication (11 windows → nine; 18,177 unique characters retained), compact input
metadata/alias/directed-link mappings and closed persisted audit fields. No source
text truncation, relevance pruning or G3/G4/model-output schema change. Pinned
tiktoken 0.14.0 + regex; downloaded only checksum-verified 3,613,922-byte public
vocabulary, not model weights. Runtime never fetches it. Paired same-citation fake
workflow measures estimated D/S/A input 829/5,067/1,761 → 828/4,953/1,343; estimates
include 512 framing tokens, distinct from actual usage and bytes. Total with three
1,024 completion caps is 10,196; cannot fit one 8K minute. Separate version-2
three-slot plans enforce stage ceilings 1,024/5,632/2,048, 11,776 total estimated
tokens, 65-second spacing and 10% shared/split/daily headroom. Original six-slot
plans remain intact. Scoped graph disables reformulation; normal default remains
one. Unknown/oversized context stops before dispatch and routes review.
Focused **99 passed (55.60 s)**; final full DB/cached-model/tokenizer regression
**543 passed, no skips (307.28 s)**. Ruff/format (117 files), OpenAPI, source,
ESLint, TypeScript, both render checks, rebuilt backend and Docker smoke passed.
Seven full-row frozen DB fingerprints/migration match; historical/README hashes
match, credentials absent from scoped changed files. Tests append new UUID run/
review rows, preserving originals; no persistent-volume deletion or schema change.
Documented the initial reviewer test's 403/fixture correction and rejected larger
packing experiment. Account limits remain unconfirmed; paced 240 s backend budget
is incompatible with unchanged 120/125 s frontend/proxy ceilings without additional
scoped preparation. No live allocation/request, benchmark, paid service, push/CI
or G9. Decision: offline optimization verified; **G8 PARTIAL, live gate BLOCKED**.
See `docs/g8-groq-optimization.md`; resolve remaining gates and obtain separate
explicit authorization/new allocation before live execution.

G8 workflow-safeguards journal, 2026-11-29: Verified `365c0f3` and preserved
README/tmp. Implemented exclusive/fsynced one-shot authorization/worker claims,
per-request reservations/outcomes/validation, six-slot/one-reformulation/concurrency
admission, zero retries, shared/separate/daily quota admission and read-only unknown
usage/crash recovery. Isolated worker ceiling 240 s plus bounded cleanup; per-HTTP
15 s. Main service remains offline. Focused **37 passed (29.75 s)**; complete local
DB/cached-model regression **516 passed, no skips (580.76 s)**. Ruff/format (110
Python files), OpenAPI, snapshot, ESLint, TypeScript, two render checks and existing
Docker DB/API/frontend smoke passed. All seven frozen DB fingerprints/migration
and eight historical trial artifact hashes match; README unchanged, tmp untouched.
Scoped credential scan: zero matches across 13 changed/new files. No source,
embedding, schema, model, frontend/API contract or trusted-reference change.
Read-only preflight reports blocked: selection input allocation 24,657 exceeds
candidate 6,144, console/split limits and headroom unknown, matched tokenizer/server
admission proof absent. Six slots reserve at most 43,008 planning units, **not**
measured tokens or guaranteed quota fit. Smaller three-request and deliberate
schedule/context options are documented proposals, not activated. No new live
allocation, hosted request, paid service, benchmark, push/CI or G9. Owner explicitly
requires keeping live gate blocked. See `docs/g8-workflow-safeguards.md` for commands,
limitations and initial fixture/accessor failures. Decision: offline safeguards
verified; live preflight **BLOCKED**, G8 PARTIAL. Resolve quota/admission/hosted
labels, then request separate execution approval; never reuse consumed grants.

G8-B3 offline preparation journal, 2026-11-29: User approved offline integration
only. Verified successful third result/guard and **223 relevant regressions
(29.39 s)**; committed checkpoint `3683c36`, preserving README/tmp and all eight
historical trial artifacts. Added 120B/low fake-HTTPS profile for the original
four contracts, bounded serial requests, closed audit metadata and existing API
persistence/read validation. G3/G4/model schemas/routes unchanged. Corrected
duplicated path metadata overflowing Selection's provider input guard; all legal
text/quote/offset/provenance retained, full paths still in backend/API. New 33 unit
cases and four prepared API cases pass; failed test fixtures and immutable-result
setup are recorded in `docs/g8-b3-verification.md`. Docker builds/start/migration,
offline container graph/source proof, DB/API/frontend smoke and static/contract/
source/frontend checks pass. Full regression and final fingerprints are recorded
at sign-off after completion. The six-request future plan is design only; no live
allocation, API calls, benchmark, tier changes, push/CI or G9. Main app stays offline.
See `docs/g8-b3-live-trial-plan.md` for exact input, budgets, quota and remaining
durable journal/hosted-label admission gates. Stop for separate live-test approval.

G8-B3 final offline sign-off, 2026-11-29: **479 full backend tests passed, no skips
(781.51 s)**, including 37 new cases and all DB/cached-model regressions. Ruff,
source/OpenAPI/frontend checks and Docker builds/start/migration/DB/API/UI smoke
passed. Seven full-row database fingerprints/migration and eight consumed-trial
artifact hashes unchanged; README/tmp preserved. Credential scan clean across 17
scoped files, main live flag false. No new hosted request/allocation, benchmark,
paid service, tier change, push/CI or G9. Offline G8-B3 preparation verified; G8
remains PARTIAL. Live journal/scoped hosted admission/labels/account-quota preflight
are documented requirements for a separately approved six-request Article 11 test.
Commit locally, then stop for explicit live-test authorization.

G8-B2 third-trial execution journal, 2026-11-29: Owner separately approved exactly
one low-effort request on the prepared allocation. Added and offline-tested
exclusive/fsynced guard, digest binding, parent read-back, child revalidation,
single-use low-effort worker and 20-second deadline; no reset/retry/fallback.
Default **380 passed / 62 opt-in skips (58.00 s)**, including 15 execution cases;
initial focused **171 passed (27.66 s)** before final two failure fixtures. Ruff,
source/OpenAPI/frontend checks passed. One actual request: **HTTP 200**, strict
schema/Pydantic/input mapping passed, one verbatim synthetic claim at offsets
0..36. Actual tokens **221 input / 218 completion / 439 total**, latency **1,031 ms**.
Guard consumed; six old/prepared artifact hashes and README unchanged; no key,
full prompt, headers/raw errors/reasoning exposed. Main app offline, all work local
uncommitted. No additional request, workflow, benchmark, model/limit change,
upgrade, push/CI or G9. G8 PARTIAL; prior 400 cause still unproven. See
`docs/g8-b2-third-trial-result.md`. Stop for owner review, no further request approved.

G8-B2 third-trial preparation journal, 2026-11-29: Verified `dfe0e05` on
`codex/groq-error-diagnostics`, preserving unrelated README/tmp. Owner approved
preparation only. Added explicit per-client high/low effort selection (default
high), a preparation-only module/CLI and exclusive third allocation. Captured
production transport bytes via fake HTTPS: only reasoning effort high→low;
939 bytes and strict=true, model/prompt/schema/caps unchanged. Default regression
**365 passed / 62 opt-in skips (32.43 s)**; targeted local DB/G4/Groq fake-protocol
**13 passed (5.98 s)**; Ruff/source/OpenAPI/frontend checks passed. Seven DB hashes,
migration and five consumed-trial artifacts unchanged; README preserved. Key
available privately, main live flag false. New allocation prepared, no dispatch
guard/result/execution entrypoint; no live request, benchmark, push/CI, model
download, tier change or G9. Code/docs local uncommitted. Stop and request explicit
third-trial dispatch authorization. See `docs/g8-b2-third-trial-preparation.md`.

G8-B2 offline wire audit journal, 2026-11-29: Verified `34902a5`; preserved related
uncommitted second-trial work and unrelated README/tmp. Captured production HTTPS
body bytes via a fake connection: 940 bytes, strict=true, digest matches the second
allocation. Schema is small, closed, fully required and locally referenced; no
public-contract defect found. Added **23** wire cases; focused **146 passed
(16.41 s)**. Prepared test-only equivalent inline schema and one-field low-effort
comparison; production builder/high/1,024 and all validators unchanged. No new
allocation, hosted request, benchmark, push/CI or G9. Saved the already verified
second-trial safeguards/results locally as `565ccb7`; audit evidence is in
`docs/groq-strict-wire-audit.md`. G8 remains PARTIAL. Another trial needs separate
approval and independent allocation.

G8-B2 wire-audit final verification, 2026-11-29: **415 full regression tests passed
(606.04 s), no skips**, including local DB/cached-model and G4/G5 checks. Ruff
(95 Python files), OpenAPI, frozen snapshot, ESLint, TypeScript and both frontend
render checks passed separately. All seven database fingerprints/migration, both
consumed trials' five artifact hashes and unrelated README match before/after.
No runtime payload correction was warranted; the implemented audit adds missing
wire-level tests and documents the client/server strict-mode uncertainty. Main
application stays mock-only; no new allocation/request, benchmark, paid service,
weight download, push/CI or G9. Save verified audit locally and stop for owner review.

G8-B2 second diagnostic trial journal, 2026-11-29: Owner separately approved one
request after reviewing `34902a5`. Verified checkpoint and preserved README/tmp.
Added bounded message-category hints and separate fixed durable allocation/dispatch
guards; request/schema/model/high reasoning and caps unchanged. Focused offline
tests **70 passed**; default **330 passed / 62 opt-in skips (56.38 s)** plus
Ruff/OpenAPI/snapshot/frontend checks passed. Initial restricted broader run was
interrupted after stalling; loopback-enabled rerun passed. Created and verified
independent allocation, then dispatched exactly once: **400/json_validate_failed,
output_validation, 2,672 ms**, no usage or accepted decomposition. No retry/model
switch. New result omits raw messages/bodies/prompts/headers/credentials. First
reservation/result and README hashes unchanged; second dispatch guard consumed;
main live flag false. See `docs/g8-b2-second-trial.md`. Cost/credits unknown,
no upgrades, benchmark, push/CI or G9. Stop for owner review; no further call approved.

G8-B2 offline diagnosis journal, 2026-11-29: Created `codex/groq-error-diagnostics`
from preparation `4b2fada`, preserving the first-trial journal and unrelated
README/tmp work. Reconstructed the failed request and checked official Groq API,
strict-schema and reasoning docs. No unsupported payload field is confirmed;
root cause remains unknown because the original error body was discarded.
Added bounded, closed-vocabulary error metadata (4 KiB read cap), retaining HTTP
failure status while discarding messages/prompts/raw bodies. No payload/model,
Pydantic contract, budget, retry or citation-validation relaxation. Full local
DB/model regression: **366 passed (551.20 s)**; **18** new diagnostic/schema/audit
cases. Default/static `scripts/verify.py`, frozen snapshot, frontend render and
Docker smoke passed. All seven DB fingerprints/migration and both consumed-trial
artifact hashes match. See `docs/groq-400-diagnosis.md` for fixture correction,
hypotheses and proposed independently allocated second trial. Zero additional
provider requests; no reservation reset/reuse, push/CI, benchmark or G9.
Decision: offline diagnostics verified; **G8 PARTIAL**, separate approval required
before another independently recorded live request.

G8-B2 journal, 2026-11-29: Verified G8-B1 at `7c111a7628fafd876af38f4d61948719ae153fb9`;
created `codex/g8-b2-groq-trial-preparation`, preserved unrelated README/tmp edits.
Added fixed-endpoint HTTPS sender, strict caps, single-use guards, durable exclusive
trial reservation, isolated worker, safe usage report and dry-run CLI. Fake tests
preceded all possible network use. Full/default checks and post-test fingerprints
passed as recorded above. Zero live requests/paid costs; no push or CI changes.
Preparation complete; execution/account validation/human annotation remain pending.

```text
Date:
Goal:
Owner/reviewer:
Changed files / PR or commit:
Demonstrated behavior:
Commands run and results:
Open issues / risks:
Cost incurred:
Decision: DONE / PARTIAL / BLOCKED
Next unblocked goal:
```

### Kickoff prompt to give Codex

> Read `plan.md` completely and inspect the repository and proposal. Do not implement the entire system at once. First tell me (1) the current repository state, (2) the exact G0 decisions required from us, (3) the next three implementation steps and file changes, and (4) the tests you will use for the G0 gate. Then implement **G0 only**, run the checks, update the verified checkboxes and execution log, and stop for review before G1. Preserve any existing work and never make paid API calls without our approval.

---

**North star:** A modest, working, honestly evaluated system with **real source spans, understandable retrieval paths, bounded reasoning and reviewable mistakes** beats a large, unreliable "agentic" demo. The final evidence and the tests are the project.


## Final MVP integration sprint — current execution record

- [x] Preserve ancestry from `37b7162`, including `ae9610e`/accepted real-provider milestone; create `codex/final-mvp-completion` without merge/reset/push.
- [x] Audit 117 original definition/task/exit criteria; distinguish engineering verification from human/legal/evaluation completion.
- [x] Implement normal async hosted API mode over G5/G3/G4/G7, explicit frontend mode/model, multi-claim/reformulation, shared durable session accounting and fail-closed admission.
- [x] Implement general sequential benchmark client of that same API, gold-free projection, initial original-input top-five measurement, saved read-back, failure retention and no automatic re-dispatch.
- [x] Preserve original benchmark and blank reviewers; propose a separate unapproved CV-11–15 revision and concise three-person handoff.
- [x] Reconcile setup/architecture/API/provider/evaluation/limitations/report-draft documentation; no date-based scheduling.
- [x] Restore the actual existing backup into a fresh network-disabled tmpfs PostgreSQL container; verify frozen and historical row hashes, remove only that disposable container; production volume untouched.
- [x] Final comprehensive DB/cached-model regression: **786 passed, zero skips, 2,262.53 s**. Actual frontend/proxy, Docker/browser/reviewer, source/history and isolated-backup checks pass; see `docs/final-mvp-verification.md`. Local milestone commits recorded after final staged credential scan.
- [ ] Owner decides versioned benchmark revision; two independent humans complete forty judgments, third adjudicates twenty cases; validate/freeze final dataset.
- [x] Fresh owner account/credit/quota confirmation and exact one-use web-smoke authorization; 3 December execution succeeded (three requests, 3,931 tokens; $0.012006 standard / $0.022245 conservative usage estimates), session closed and mock-only Docker restored. This does not authorize evaluation batches.
- [ ] Execute/score all twenty real cases without concealing failures; compare original targets, then finalize recording/report/team reproduction and release sign-off.

**Current limitations:** original D1 still lacks independent teammate-machine proof;
G3 reachability is verified but genuine multi-provision necessity requires human
qualification. Normal hosted web execution now has one successful real development
case; compound/reformulation/error cases are offline-tested. Human gold, final real
evaluation and G9 team submission still prevent full completion.


Final integration verification, 2026-12-03: clean all-opt-in regression **786 passed,
zero skips (2,262.53 s)**. Earlier preliminary comprehensive attempt was interrupted
after discovering a historical ScopedResponse omission incompatibility; the corrected
read path then passed eleven targeted checks and browser verification before the
clean final run. Normal API/benchmark targeted tests passed twelve cases; actual
frontend helper/Next proxy/isolated G5/G3/G4/fake HTTPS/PG/review chain passed. Source
and seven frozen table hashes plus every baseline historical row remain identical.
All 380 protected files preserved; two regenerated fake reports retained separately
and prior copies restored. Original annotations/candidates and consumed grants are
unchanged. Existing dump restored safely in a new network-disabled tmpfs container;
all eleven table fingerprints match. No provider calls, paid costs, pushes or CI
changes. D1 independent laptop, G3 legal necessity, new live web smoke, human gold,
real twenty-case metrics and final recorded/measured submission remain open.


Owner follow-up, 2026-12-03: approved fresh blind forms for the separate proposed-v2
revision for human qualification only. Created `evaluation/review-v2-proposed/`,
all three blank-role templates, neutral guide and separate A/B local ZIPs. Each
packet contains only its own null-judgment form and common neutral source/helper;
stdlib-only source checks return 347 sections. No identities, declarations or
judgments filled; candidate adoption/freeze remains pending. A new normal-web
smoke manifest (session `19df691d-8b64-4b87-b664-b4da6e0f1806`, SHA
`829b299aff94c963db68fedd6606065234f477bbeb5cb4b8f7d23fdffc2bec76`)
is prepared with zero requests, no owner grant and live mode still false. It caps
one run at six requests/$0.20 and requires fresh account proof plus separate owner
approval; see `docs/openai-web-smoke-preparation.md`. No benchmark/paid dispatch.


## Authorized normal-web validation — 3 December 2026

- [x] Revalidate accepted f53679e/ee5a3f1 source/code bindings, exact manifest
  19df691d-8b64-4b87-b664-b4da6e0f1806 / SHA
  829b299aff94c963db68fedd6606065234f477bbeb5cb4b8f7d23fdffc2bec76,
  fresh owner account sufficiency and official current pricing; record scoped grant.
- [x] Submit exact single-obligation Article 11 claim once through the normal frontend,
  observe hosted banner, loading/saved polling and real OpenAI result. New run:
  844229a8-a284-49f2-a5c0-1eff9e1ff0f8. All three HTTP-200 stages pass strict
  schema/Pydantic, one atom, original offsets [0,134), SUPPORTED/no review.
- [x] Verify G3 hybrid rank-one Article 11 and audited reference expansion to
  Annex IV/Annex I/Article 9; unreviewed/unresolved excluded. One original Article
  11(1) quote [146,1330), 1,184 code points, passes G4/save/read and independent SQL.
- [x] Independently read normal API/frontend proxy/evidence endpoint and PG rows;
  browser reload preserves hosted provenance after shutdown. Actual screenshots
  are in artifacts/final-mvp-web-smoke/. Historical viewer and old records preserved.
- [x] Actual usage 3,413 input / 518 output / 339 reasoning included / 3,931 total;
  standard estimate $0.012006, conservative settled $0.022245, unknown/outstanding 0.
  Duration 27.477 s, API latencies total 20.269 s; three of six slots, zero HTTP
  retries/fallback/query reformulations. Limits unchanged and respected.
- [x] Close exact session with durable stopped record; restore main Docker mock
  configuration, live=false, no provider key/session ID in running backend. No
  replacement grant/run. Current 705 runs / 668 atoms / 796 spans / 89 reviews;
  frozen tables, old row hashes and historical file inventory match fresh baseline.
- [ ] Actual two-reviewer qualification/forty judgments and twenty adjudications,
  separate owner adoption decision, validate/freeze proposed-v2; no labels invented.
- [ ] Fresh account confirmation and separately authorized staged benchmark; $3.00
  total evaluation and first $1.00 batch remain proposals, not grants.
- [ ] Final measured evaluation/report/recording, independent teammate startup and
  release sign-off. Project remains incomplete; no push/CI or extra paid requests.

No runtime code changed; accepted 786-test comprehensive regression remains the
code baseline. Additional read-only source/DB/accounting/API checks, actual browser
submission/reload and mock-only Docker operational checks cover this execution.
See docs/live-web-smoke-2026-12-03.md. Earlier no-spend/pending-web statements remain
historical at their recorded checkpoints, superseded here for current status.


## G8 alternative reference preparation — 4 December 2026

- [x] Preserve 622dda1/ee5a3f1/f53679e and the successful live application; separate
  local branch codex/g8-ai-assisted-evaluation. README owner prefix/tmp preserved.
- [x] Record owner-approved method deviation D018; preserve old human declarations,
  source artifacts and all results. No independent-human participation fabricated.
- [x] Reuse mechanical section/span/group/path checks, add explicit alternative
  provenance with two AI candidates and actual per-case owner approval/source
  inspection. Exact candidate adoption and all reviewed-form hashes required.
- [x] Prepare two blind claim-only/source ZIPs and copyable prompts, no peer/gold/
  prediction data. Standalone source helpers list all 347 sections for both packets.
  Twenty full root provisions, canonical index and twelve audited references included.
- [x] Preserve existing proposed-v2 exact twenty claims/checksum and 6/4/5/5 structure;
  source/path audit for CV-11–15 is provisional engineering analysis, not legal gold.
- [x] Prepare safe import/offset calculation, disagreement-first comparison and blank
  owner adjudication. Reuse scorer/runner with explicit AI-assisted provenance;
  metric equations and production prompts/retrieval/policy untouched.
- [x] Focused evaluation/runner/quotation tests 150 passed (6.78 s), read-only real
  DB/G4 checks 2 passed (3.87 s); Ruff lint/format 173 files pass. No full-suite
  rerun claimed. Test fixture MAX_PATH corrected; no production-runtime fix needed.
- [ ] Actual separate AI reviews with honest model/context/blindness metadata.
- [ ] Actual owner source inspection and approval of all twenty final cases;
  material-version adoption, adjudication and deterministic new reference freeze.
- [ ] Fresh account/pricing/headroom confirmation and separate staged budget
  authorization. Up-to-$3.00 evaluation / first up-to-$1.00 batch are proposals only.
- [ ] Actual twenty-case real-model results, metrics and final measured submission.

No live API, paid review, benchmark grant, GitHub push/CI change or corpus/embedding
mutation. The original two-independent-human criterion is not retroactively met;
the approved alternative is explicit, inspectable and carries its limitations.


## Actual AI review import and adjudication handoff — 4 December 2026

- [x] Verify accepted fd7ea9d; locate ReviewJsonAI/ai_reviewer_a.json and
  ai_reviewer_b.json, copy raw bytes unchanged and record SHA-256 inventories.
- [x] Validate both exact twenty-ID/claim/source/dataset bindings; record supplied
  model/context/blindness declarations without inventing precision/authentication.
- [x] Log 77 mechanical field repairs: 46 group wrappers with already-declared
  relationships, 25 B harmless-format quote restorations, B CV-06 offset 103→65,
  five duplicated-prefix IDs in B CV-13. No verdict/note/uncertainty/declaration changed.
- [x] Preserve A's CV-14 negative graph qualification; narrow candidate-only
  validator correction admits dissent, while final owner/human freeze stays strict.
- [x] Import A 20/20 with 39 verified spans; B 20/20 with 25. Compare: 18 verdict
  agreements; CV-03/CV-16 disagree, CV-14 qualification differs, three logical-form
  and eleven exact-span differences. No disagreement is hidden or auto-approved.
- [x] Generate owner HTML/Markdown report, full root source contexts, blank decision
  shorthand sheet and existing blank owner form bound to exact checked-review hashes.
  Structural check: 20 case sections, 64 quotations, no executable scripts/iframes.
  Browser file-protocol preview blocked and not bypassed; visual rendering not claimed.
- [x] Focused evaluation/runner/quotation regression 152 passed (26.53 s), including
  negative candidate dissent versus final strict freeze. No repetitive full regression.
- [ ] Actual owner source inspection and case-by-case decisions for all twenty;
  resolve CV-03/14/16 honestly, not by forcing the intended selection category.
- [ ] Owner confirms actual prompt/context/model metadata and adopts exact proposed-v2
  checksum or authorizes a versioned material revision. No original candidate edited.
- [ ] Validate/freeze actual AI-assisted human-validated references, then prepare a
  separately authorized paid batch. $3.00 total / first $1.00 remain proposals.

See docs/g8-ai-review-import.md and artifacts/ai-review-import-v1/DECISIONS.txt.
Raw reviews preserved in both original ReviewJsonAI and ignored byte-identical raw
copies. No human approval, frozen dataset, financial allocation/grant, provider
request, GitHub push or CI change. Unrelated README/tmp work remains preserved.


## Three-case proposed-v3 preparation — 4 December 2026

- [x] Record actual owner acceptance of AI A's old CV-03 NEEDS_REVIEW, CV-16
  CONTRADICTED and CV-14 SUPPORTED/not-qualified interpretations as advice only;
  no READ, source-inspection attestation, final reference approval or new adoption.
- [x] Prepare separate candidates-revision-v3.proposed.json: only CV-03 dataset-use
  qualification, CV-16 scoped unsupported benchmark-score claim and CV-14
  Article 43(1) trigger plus Annex VII periodic-audit requirement change. Preserve
  every original/proposed-v2 claim/review/disagreement and the 6/4/5/5 selection.
- [x] Bind 17 unchanged historical review pairs to exact original rows, claims,
  source and review hashes; preserve their real original context/time metadata.
  Two new blind ZIPs contain only the three revised claims and full frozen source.
- [x] Generate one readable owner sheet for all twenty cases, forty G4-checked
  source blocks, full HTML root contexts and plain-English provisional advice.
  All twenty source-inspection/final-approval fields remain blank.
- [x] Focused existing protocol/evaluation/runner/quotation tests: 136 passed
  (23.25 s); six artifact QA groups pass, both packet source browsers list 347
  sections. Incomplete fragments/old rebound forms cannot compare/freeze. No
  runtime/schema/prompt changes and no unnecessary full regression repeat.
- [x] Read-only comparison confirms seven frozen tables, prior artifacts and all
  historical rows unchanged: 705 runs / 668 atoms / 796 spans / 89 reviews.
- [ ] Two actual fresh three-case AI responses (six judgments), honest metadata
  and source-span validation; preserve original seventeen reviews with lineage.
- [ ] Minimal mixed-context consolidation/validation adaptation before the existing
  full-form freeze; do not pretend a three-case fragment is a new twenty-case review.
- [ ] Owner actually inspects/settles every final reference and multi-hop necessity,
  confirms actual review provenance and explicitly adopts the exact dataset.
- [ ] Validate/freeze with ai_assisted_human_validated_not_independent_human_gold;
  fresh account confirmation and separate staged paid authorization, then actual
  twenty-case benchmark/metrics and final measured G9 report/sign-off.

Candidate SHA-256: 2087dc155f92c8830c10a7d3499814918d7a022e5f0bf4d7e2ff84d228fc5b10.
See docs/g8-three-case-revision.md, docs/g8-proposed-v3-owner-review.md and
evaluation/review-ai-v3-delta/README.md. CV-14 necessity remains a review question;
its existing audited occurrence is the earlier Annex VII mention within the same
complete Article 43(1) paragraph. CV-16 is an artificial negative, not proof about
out-of-subset law. No new gold, provider request, grant, GitHub push or CI change.
Unrelated README/tmp and all original reviews remain preserved.


## Actual V3 consolidation and final execution preparation — 4 December 2026

- [x] Preserve both actual ReviewJsonAI_V3 submissions unchanged and inventory raw
  byte hashes; import exactly CV-03/14/16 against v3/source. Fill seventeen null
  Unicode offset pairs through G4; zero formatting/substantive repairs.
- [x] Minimal existing-protocol lineage support: retain original parent/current
  datasets and batch headers, raw/review hashes and twenty explicit row assignments.
  Exactly 34 historical plus six fresh judgments; no fictional combined identity.
  Shared validation/comparison/freeze/scorer reused; owner gates remain strict.
- [x] Actual agreement: 20/20 verdicts, 8/20 full structured judgments; eleven span
  differences and CV-10 logical-form difference. Groups/paths/qualification agree.
  All five multi-hop candidates pass mechanical checks and both AI necessity reviews;
  no human qualification inferred. CV-12 premise necessity remains an owner decision.
- [x] Generate concise all-case owner sheet, both explanations, all 69 exact source
  blocks and complete HTML source contexts. Existing owner form binds consolidated
  review hashes; approvals, source-inspection flags and adoption stay blank.
- [x] Prepare exact claim-only production-runner batch proposal 4/8/8 cases, at most
  104/208/208 requests and $1.00 each/$3.00 total. No frozen dataset or allocation
  created. Fresh owner account evidence and digest-specific spending approval required.
- [x] Recheck official standard pricing/model compatibility; retain conservative
  reservation, zero retries, concurrency one, 45/300-second and rolling-rate guards.
- [x] Final report now has actual current reference-method status and clearly pending
  metric fields; release/reproducibility/demo recording checklist prepared. Historical
  demo, successful web result, old reference versions and unrelated work preserved.
- [x] Focused protocol/annotation/evaluation/runner/G4 tests: 173 passed (8.45 s),
  including 21 new lineage cases. Read-only saved live result/G4 DB checks: 2 passed
  (5.32 s). Ruff lint/format passes. No repetitive full backend/frontend/Docker rebuild.
- [ ] Actual owner source inspection/decisions for all twenty, CV-10 aggregation and
  CV-12 required-versus-contextual groups; confirm reported prompts/context/model facts.
- [ ] Explicit exact-version adoption; validate/freeze genuinely human-validated
  AI-assisted references. Pure AI exploratory references are explained only, not adopted.
- [ ] Fresh credit/model/pricing/quota evidence and separate batch manifest approval;
  execute twenty cases without selective reruns, report measured metrics/failures.
- [ ] Final measured report/slides, actual recording/playback, independent machine
  proof or disclosed absence, team/supervisor submission and owner release sign-off.

See docs/g8-v3-consolidation.md, docs/g8-v3-final-owner-review.md,
docs/g8-final-benchmark-execution.md and docs/g9-release-handoff.md. This latest
status supersedes earlier historical pending-fragment/prepared-smoke statements.
No paid provider request, frozen reference, owner READ, execution grant, push or
CI change was made. The original independent-human criterion is not retroactively
fulfilled by this alternative. Project completion still requires actual evaluation.


## Exploratory reference freeze and final execution preparation — 4 December 2026

- [x] Record explicit owner method change/adoption of exact proposed-v3; preserve
  both older human protocols and every source/review/experiment artifact. No
  source-inspection attestation, independent reviewer or paid grant fabricated.
- [x] Reuse original forty AI judgments with all batch identities/context/times.
  Source-grounded coding-assistant adjudication retains disagreements: CV-10 is
  conjunction; CV-12 Article 11 is context, Annex IV item 5/Article 9(2) are two
  necessary groups linked by their existing audited occurrence. No model prediction
  or expected score was used; no candidate text or production prompt was changed.
- [x] Validate/freeze evaluation/frozen-ai-exploratory-v1.json under explicit
  ai_annotated_exploratory_not_human_validated provenance. All twenty cases and
  6/4/5/5 selection buckets retained. All five multi-provision cases satisfy strict
  audited path/group requirements under AI-only source qualification.
- [x] Prepare three existing-runner manifests for 4/8/8 cases; each $1.00,
  104/208/208 requests, 200,000 allocation units. Aggregate $3.00 / 520 requests /
  600,000 units; per case $0.30 / 26 calls / 100,000 units. Contingency $2.00 is
  not authorized. Source/code/reference bindings pass; grants and dispatches zero.
- [x] Reuse deterministic scorer without changing equations/denominators; explicit
  AI-reference-agreement labelling. Add checksum-validated read-only HTML/SVG
  export for actual hosted score records; no measured graphs fabricated.
- [x] Update report, presentation notes, architecture/workflow/reference separation,
  viva, demonstration, reproduction/recording/release checklists. Metric fields
  remain PENDING, not mock scores. Original reference-method requirements are
  disclosed as unmet; academic acceptance of the change is not invented.
- [ ] Separate digest-bound execution authorization, fresh minimum credit/model/
  pricing/limit/headroom confirmation. Main hosted mode stays disabled until then.
- [ ] Execute actual twenty cases once, retain failures and unknown usage, score
  against frozen AI labels, export presentation tables/figures and analyze errors.
- [ ] Finish measured report/slides and actual recording/playback, independent
  machine proof or disclosed absence, academic/team review and final release.

Benchmark checksum: 2f702fc238a068539d5d65eab9419b53e93d876be24b2f15c4eec4e8c4789c53.
Actual batch IDs/digests: evaluation/exploratory-v1/batch-manifests.json. Latest
execution procedure: docs/g8-exploratory-execution.md. No new provider request,
GitHub push or CI change. Prior 786-test comprehensive regression remains historical;
this phase uses focused verification for reference/scoring changes only.


## Actual real benchmark safety stop — 5 December 2026

- [x] Revalidate 92c499c, all exact manifest/code/source/reference bindings and
  fresh official pricing. Owner confirms minimum $3.00/666,667 daily tokens/578
  requests, model access and 1,000,000 TPM/5,000 RPM/1,350,000 TPD. Preserve
  reported not-shown split-limit status with no invented numerical split values.
- [x] Record three exact digest-bound grants; invoke existing production runner
  sequentially under caps. CV-01 completes all three model stages/G3/G4/persistence;
  CV-07 returns HTTP 200/schema/Pydantic accepted but fails decomposition_offsets_invalid.
- [x] Stop immediately after the second attempted case. No retry/fallback, no
  replacement grant, no batch-2/3 requests, no contingency, no prompt/reference fix.
  Four actual requests: 1,853 input/428 output/239 reasoning included/2,281 total.
  Standard estimate $0.007986; conservative settlement $0.013545; unknown/reserve 0.
- [x] Close all three scoped grants and restore mock backend. Independent GET
  read-back matches both saved runs; CV-01 has one reverified Article 12 quotation,
  CV-07 none. Saved real/failed results remain accessible without paid inference.
- [x] Existing scorer/export runs read-only. Twenty-row status inventory explicitly
  shows one completed/one failed/eighteen NOT_EXECUTED. Partial fixed-denominator
  agreement 1/20, hit@5 2/15, micro recall 2/22, macro recall 13.33%; no insufficient
  or multi-hop case executed. One quote and four graph tools pass integrity/success
  checks. Charts prominently say PARTIAL/SAFETY STOP, not final benchmark accuracy.
- [x] Preserve frozen source/references/history and create new private read-only
  pg_dump backup; archive header/checksum validated, restoration NOT tested.
  Post-run counts: 707 runs/670 atoms/797 spans/89 reviews, migration 0004; all
  old row hashes and seven frozen tables unchanged.
- [x] Update final technical report, presentation/viva/demo material and release
  status with actual partial outcomes and limitations. Public sanitized exports
  are in evaluation/results/exploratory-v1-partial/. No full regression repeated
  because evaluated production code is unchanged. No push/CI change.
- [ ] Owner review of decomposition text/offset contract failure; smallest next
  engineering step is OFFLINE generic investigation using synthetic examples, not
  benchmark-answer tuning. The specific failed bounds/text/order/coverage check is unknown
  because rejected raw output was intentionally not retained.
- [ ] Any corrected/new live evaluation needs a separately reviewed new version
  and owner authorization; stopped allocations are not reset or resumed.
- [ ] Complete actual twenty-case evaluation before claiming full G8 metrics;
  finalize recording/playback, reproducibility evidence/disclosure and release.

See docs/g8-real-benchmark-partial.md and
evaluation/results/exploratory-v1-partial/README.md. This is a preserved failed
execution with one valid completed case, not completion of the twenty-case benchmark.
Original independent-human/human-validation criteria remain openly unmet.


### 5 December 2026 — Generic decomposition reliability and benchmark recovery (offline)

- [x] Investigate the retained failure without reconstructing discarded output.
  HTTP/schema/Pydantic success does not identify the failed bounds/text/order/
  coverage subcheck. Synthetic fixtures reproduce generic failure classes.
- [x] Ask the normal OpenAI adapter for strict exact input passages and derive
  unique Unicode offsets in Python. Reject missing/repeated/overlapping/unordered
  or incomplete passages; preserve 1–5 atoms, all non-whitespace coverage, original
  G5/API offsets, G3, G4 and normal assessment/persistence contracts.
- [x] Add precise content-free diagnostic categories; retain no raw rejected output
  or hidden reasoning. Preserve the normal failed/NEEDS_REVIEW route.
- [x] Implement separately versioned, explicit contained-decomposition-only case
  continuation. Known complete usage, terminal run, exact independent ledger and
  released worker required; no failed-case retry. Provider, usage, budget, source,
  timeout and all other failures stop the session. CLI safety stops exit nonzero.
- [x] Verify 787 tests (all unit tests then present plus selected database/cached-model
  API/benchmark/quote/retrieval/historical-readback integrations), zero skips, plus
  3 CLI status tests. This is not a rerun claim for all repository opt-ins.
  Ruff, OpenAPI, ESLint/TypeScript, source/reference validators and Docker/API/UI
  smoke pass. See docs/g8-decomposition-recovery.md for exact commands/failures.
- [x] Compare 1,619 protected historical files, seven frozen tables and all prior
  rows against the pre-change baseline. New fake-only integration records appended;
  no prior artifacts/allocations/rows changed. Three old manifest digests/closed
  scopes and authentic saved demonstrations remain intact. Main mode mock/no key.
- [x] Prepare and independently verify the new full twenty-case cohort manifests
  after committing the implementation at bebeba4; public/private policy and batch
  digests, code/source/reference bindings, twenty distinct run/case IDs and aggregate
  caps match. Zero grants/requests. See evaluation/recovery-v2/batch-manifests.json
  and docs/g8-recovery-execution.md. Never combine old/new cohort predictions.
- [ ] Obtain separate digest-bound owner execution approval and fresh account
  evidence. Proposed ceiling remains $3; no live call, grant, push or CI change.
- [ ] Execute/score the newly authorized cohort, disclose benchmark development
  exposure, then finish measured reporting, recording and release requirements.

### Recovery benchmark execution

10/20 saved, 9 valid completions, 1 failed and 10 unexecuted. This recovery cohort used the normal OpenAI workflow after a generic correction to derive claim offsets from unique exact passages. All twenty scheduled cases were bound to the same implementation, frozen references and scoring rules. Earlier partial-run predictions contributed zero observations.

| Measure | Observed | Proposal target | Comparison |
|---|---:|---:|---|
| Verdict agreement with AI references | 7/20 (35.0%) | ≥70% | Below target |
| Initial retrieval hit@5 | 8/15 (53.3%) | ≥75% | Below target |
| Insufficient-evidence recall | 0/5 (0.0%) | ≥80% | Below target |
| Quotation integrity | 17/17 (100.0%) | ≥100% | Met |
| Tool execution success | 54/54 (100.0%) | ≥90% | Met |

28 requests used 24,126 known input and 3,660 known output tokens. Standard usage-derived expenditure was $0.084852. Conservative settlement was $0.157230, with 0 unknown requests and $0.000000 outstanding.

Record and play back the 3–5-minute demonstration, capture independent-machine startup evidence or disclose its absence, then complete team/supervisor review and final submission. Release tagging and publishing require the owner’s decision.

CV-17 completed decomposition, retrieved five sections and followed audited references to four more. The normal workflow then denied admission for evidence selection. Its only dispatched request returned HTTP 200. A read-only reconstruction using the saved attempt, frozen sections and production serializer produced 24,450 UTF-8 bytes. With the required 512-unit framing allowance, selection needed 24,962 units against its 24,064-unit ceiling. The same procedure reproduced the recorded 9,927-unit bound for CV-02. These are conservative allocation units. The rejected selection never reached the provider and has no actual token usage.

The full twenty-case real-model evaluation remains incomplete. Separate human validation was unavailable under the selected exploratory methodology. All three allocations are closed.

### 5 December 2026 — General benchmark admission recovery

- Version 3 measures final request serialization across every stage and permits
  up to 57,952 input allocation units within existing case/session money, token
  and request ceilings. The matching HTTPS byte ceiling is 57,440.
- Preserved complete offered context and G3/G4 behavior. New explicit continuation
  policy `continue_accounted_case_failures_v1` requires terminal, released,
  independently read-back cases and fully reconciled usage. Global safety failures stop.
- Fixed accounting reads with unmounted journals to return sanitized HTTP 503.
- Twenty claim-only simulations passed all stages and one reformulation each,
  totaling 120 fake requests. Larger 45,000-character source fixtures fit both
  selection and assessment. The 26-call five-atom maximum path passed offline.
- Targeted regressions and static/contract checks passed. Full real twenty-case
  evaluation remains incomplete. See `docs/g8-admission-recovery.md`.
- No live API request, reference-label change, old-allocation reset, push or CI change.

New immutable cohort `15ebfd7e-6e4e-4a49-b3a4-c4b77cb88d98` is bound to implementation `9a4b3108a358abee33b897f88423fc8f3f053b8e`. All three policies and the rebuilt container match. Zero owner grants/dispatches. Exact separate approval and commands are in `docs/g8-admission-execution.md`. Frozen source/history verification passed.

### Admission-v3 benchmark actual execution

20/20 saved, 20 valid completions, 0 failed and 0 unexecuted. This cohort follows the partial pilot, passage-offset correction, partial recovery-v2 run and generic admission/transport corrections. All twenty scheduled cases were bound to the same implementation, frozen references and scoring rules. Earlier partial-run predictions contributed zero observations.

| Measure | Observed | Proposal target | Comparison |
|---|---:|---:|---|
| Verdict agreement with AI references | 15/20 (75.0%) | ≥70% | Met |
| Initial retrieval hit@5 | 15/15 (100.0%) | ≥75% | Met |
| Insufficient-evidence recall | 2/5 (40.0%) | ≥80% | Below target |
| Quotation integrity | 30/30 (100.0%) | ≥100% | Met |
| Tool execution success | 106/106 (100.0%) | ≥90% | Met |

64 requests used 57,258 known input and 6,631 known output tokens. Standard usage-derived expenditure was $0.180826. Conservative settlement was $0.352600, with 0 unknown requests and $0.000000 outstanding.

The frozen references were produced by two AI reviewer tracks and AI-assisted adjudication. They have no independent human validation. Shared model-family bias, development exposure and a sample of twenty limit generalization.

All saved cases produced valid predictions.

Record and play back the demonstration, document independent-machine startup or its absence, then complete owner/supervisor submission review. Release tagging and publishing require owner approval.


### Final interactive showcase — 5 December 2026

- [x] Dedicated /showcase route, ten guided panels and authentic read-only exports.
- [x] Architecture/trace interaction, retrieval ranks, local exact-span illustration, measured dashboard, Q&A and explicit limitations.
- [x] Frontend lint/types, dedicated archive/render checks, existing presentation/workspace/quote checks and Docker production build passed.
- [x] Actual browser desktop/mobile, full-screen, keyboard, filtering, saved-result access and backend-independent archive checks.
- [x] Source artifacts, seven frozen database tables and all prior application/reviewer rows preserved; hosted mode remains disabled.
- [x] Owner handoff, screenshots and submission/exclusion instructions prepared; no paid calls, push or CI change.
- [ ] Actual recording/playback, independent-machine evidence or disclosure, supervisor submission review and separately approved release remain manual.

See docs/showcase-verification.md and docs/showcase-handoff.md. Evaluated checkpoint 62e64cf is preserved. This is the final authorized presentation-layer enhancement; no new development cycle is started.


### Citation-first investigation showcase enhancement — 5 December 2026

- [x] Prominent original claim, machine verdict, hosted provenance and separate quotation-integrity status.
- [x] Exact evidence cards, recorded relationships/findings, original Unicode highlight, edition, canonical IDs and audited citation paths.
- [x] Authentic stage replay, ranking/reference graph, five demonstration scenarios, source context and explicitly client-only citation laboratory.
- [x] Projector focus view, keyboard tabs, mobile and backend-independent archive browser verification. In-app fullscreen denial falls back safely; native success is not claimed.
- [x] Twenty scenarios, thirty evidence cards/corruptions, 201 replay frames, existing frontend regressions, lint/types, Docker build and operational/integrity checks passed.
- [x] Evaluated logic, frozen source/references, all benchmark/run data and historical database rows preserved. No paid calls, push or CI changes.

See docs/investigation-demo.md for actual evidence, replay retention limits and presentation instructions. Evaluated checkpoint 62e64cf and prior showcase 34da324 remain preserved. Remaining manual submission tasks and unmet research criteria are unchanged.


### Final GitHub release preparation — 5 December 2026

- Release branch release/claimveritas-v1.0 is based on presentation checkpoint
  432829c; evaluated app 62e64cf and showcase bf0fcc0 are ancestors. A separate
  worktree preserves the original owner README prefix, raw submissions and tmp.
- Corrected the release README's stale partial-study status; linked final measured
  results, report, editable PowerPoint/PDF, notes and authentic demo instructions.
- Docker production frontend build, offline render/contract checks, lint/types,
  source snapshot/frozen references, read-only scoring and DB/API/frontend health
  passed. All seven frozen tables and pre-existing historical records match.
- Clean-checkout default diagnostic run found 33 test-setup failures (735 passed,
  162 skipped): collection-time clock, implicit private key and 31 unmarked cached-
  tokenizer cases. Four test-only fixture/marker corrections retain production
  behavior. Focused opt-in rerun passed all 65 affected-module cases; the failed
  diagnostic result is preserved, not reported as a successful full suite.
- Source, result, quote and evaluation limitations remain unchanged. The existing
  786-test all-opt-in result remains historical, not newly rerun. Full final CI is
  checked on the publication PR; see docs/release-verification.md.
- No provider calls, new benchmark, database cleanup or history rewriting occurred.
  Owner recording/playback, independent-machine evidence/disclosure, supervisor
  submission and final PR integration remain manual delivery actions.

- Final focused cache-opt-in retest: 65 passed. The scoped CI startup correction
  starts the existing offline backend for the already-required mode-proxy smoke;
  it changes no evaluated application behavior or repository CI setting.

- Initial published CI: 736 passed, one .env-precedence fixture failure, 193 skipped.
  The test now isolates the intended .env flag from CI's enforced false setting;
  12 module cases passed with CI-like environment, without changing production.
- Read-only npm audit reported existing cross-spawn/minimatch advisories (one
  critical, one high package finding). They are documented in release verification;
  no unapproved dependency upgrade or evaluated-lockfile change was made.
