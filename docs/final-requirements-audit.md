# Original definition-of-done audit

## Current completion status after admission-v3

All twenty scheduled cases completed, were saved and passed independent read-back.
The benchmark produced 75% agreement with AI references, 100% retrieval case
hit@5, 40% insufficient-evidence recall, 100% quotation integrity and 100% tool
success. Strict multi-hop necessary-evidence coverage was 0/5. The insufficient
recall target remains unmet. Original independent-human annotation requirements
remain unmet under the owner-selected exploratory amendment.

The application, general runner, fixed scorer, reports, figures and local
presentation are delivered. Scoring from exported case archives reproduced
the measured metrics and normalized-record digest without inference.
No automatic new paid experiment or engineering cycle is authorized.

Remaining manual submission work is recording/playback, independent-machine
startup evidence or explicit disclosure, and owner/supervisor review of the
methodology, target shortfall and final submission. A release tag or GitHub push
requires the owner's decision.

## Admission-v3 measured evaluation

20/20 saved, 20 valid completions, 0 failed and 0 unexecuted. This cohort follows the partial pilot, passage-offset correction, partial recovery-v2 run and generic admission/transport corrections. All twenty scheduled cases were bound to the same implementation, frozen references and scoring rules. Earlier partial-run predictions contributed zero observations.

| Measure | Observed | Proposal target | Comparison |
|---|---:|---:|---|
| Verdict agreement with AI references | 15/20 (75.0%) | ≥70% | Met |
| Initial retrieval hit@5 | 15/15 (100.0%) | ≥75% | Met |
| Insufficient-evidence recall | 2/5 (40.0%) | ≥80% | Below target |
| Quotation integrity | 30/30 (100.0%) | ≥100% | Met |
| Tool execution success | 106/106 (100.0%) | ≥90% | Met |

Micro retrieval recall@5 was 17/22 (77.3%), with macro recall 85.6%. Multi-hop necessary-evidence coverage was 0/5 (0.0%). The review rate was 3/20 (15.0%) and abstention was 5/20 (25.0%). Measured worker latency was 25.371 seconds at p50 and 35.993 seconds at p95.

64 requests used 57,258 known input and 6,631 known output tokens. Standard usage-derived expenditure was $0.180826. Conservative settlement was $0.352600, with 0 unknown requests and $0.000000 outstanding.

The frozen references were produced by two AI reviewer tracks and AI-assisted adjudication. They have no independent human validation. Shared model-family bias, development exposure and a sample of twenty limit generalization.

[Actual case outcomes and charts](../evaluation/results/admission-v3/README.md)



**Recovery cohort.** Nine verdicts, one failed case and ten unexecuted. The scopes are closed. Use the [measured recovery results](../evaluation/results/recovery-v2/README.md) and [local presentation](../evaluation/results/recovery-v2/presentation.html) for delivery. Full G8 evaluation remains incomplete.

**Earlier pilot, 5 December 2026:** the owner authorized all three exact manifests
and supplied fresh account confirmation. Execution stopped safely in batch 1:
CV-01 completed; CV-07 failed decomposition input-offset validation. Eighteen cases
were not executed. Four HTTP-200 calls used 2,281 tokens ($0.007986 standard
estimate; $0.013545 conservative settlement). All scopes are closed/nonresumable,
mock mode is restored and no further paid request is authorized. See
`g8-real-benchmark-partial.md` and `evaluation/results/exploratory-v1-partial/`.
Prepared-manifest approval instructions below are historical: do NOT rerun them
for these stopped allocations. Full G8 evaluation remains incomplete.

**Current selected method, 4 December 2026:** exploratory AI-only references are
adopted/frozen with explicit non-human-validated provenance. Original human methods
and their unmet criteria remain historical, not falsely fulfilled. No more READ
attestations or human annotation cycle is required for this selected exploratory
benchmark. Three exact unapproved manifests and current commands are in
`docs/g8-exploratory-execution.md` (from docs: `g8-exploratory-execution.md`).
Paid execution/results are still pending. Earlier human-freeze or draft-manifest
instructions below are preserved checkpoint context, superseded for this study.

**4 December methodology amendment:** owner approved a separately versioned
AI-assisted, human-validated reference process because original human staffing is
unavailable. The original G8.2 wording is retained as history, not falsely claimed
satisfied. Its replacement path requires two actual AI reviews, one actual owner
inspecting/approving every case, candidate adoption, freeze and explicit provenance.
See `g8-ai-assisted-protocol.md`. No final annotations/metrics exist yet.

3 December 2026. The original proposal and goal cards remain the definition of
done. The previous presentation deadline is superseded. This audit separates
verified engineering from legal accuracy and human/project sign-off. Historical
checkboxes are evidence at their dates, not proof of later hosted/evaluation gates.

No source edition, corpus, embeddings, labels or accepted live result is replaced.
The later exact web-smoke authorization was consumed once and closed; no further
paid call, benchmark or repository push is authorized. See `live-web-smoke-2026-12-03.md`.

## Dependency-ordered remaining work

1. **Verified offline:** normal hosted web mode and shared benchmark client,
   compound inputs, reformulation, failure accounting and read-back.
2. **Verified:** 786 tests, zero skips with DB/model opt-ins; Docker/proxy/browser,
   exact source/history preservation and private-backup restoration. Demo remains usable.
3. Both actual proposed-v3 AI bundles now contain forty judgments (34 retained,
   six fresh), with full batch lineage. Owner must actually inspect/settle all
   twenty references, adopt the exact candidate version and validate/freeze.
   Original independent-human staffing remains unmet; the explicitly approved
   AI-assisted human-validated alternative is not yet completed.
4. **Verified live web smoke:** new normal frontend/OpenAI/G3/G4/PG execution passed;
   its session is closed. Fresh account evidence and separate small benchmark
   allocations are still required after human gold is frozen.
5. Run the frozen twenty cases sequentially, retaining failures; score all targets
   and report uncertainty, costs and failure examples without tuning on gold.
6. Teammate independently follows setup; finalize measured report, actual 3–5
   minute recording/presentation and release/tag only after remaining gates pass.

## Acceptance inventory

All 117 original D1–D12 items, numbered G0–G9 tasks and goal exit checks are listed below.
The duplicated G0.5 line in the inherited roadmap is counted once. G8.8 is optional.
This inventory does not count later experimental sub-checklists as new proposal
requirements. See individual G0–G8 reports for original measured evidence.

| Criterion | Requirement | Status | Evidence / remaining gap |
|---|---|---|---|
| D1 | `docker compose up --build` (or one documented equivalent) starts Postgres/pgvector, FastAPI and frontend on a clean team laptop with a configured `.env`. | **PARTIALLY COMPLETE** | This Windows laptop and isolated Docker project verified; second teammate laptop untested. |
| D2 | An idempotent ingestion command creates a versioned EU AI Act subset, stable section IDs, raw text, embeddings and checked reference edges; re-running it does not duplicate records. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| D3 | A query returns ranked lexical, semantic and fused results, with stable section IDs and inspectable reference paths. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| D4 | Tests demonstrate 100% integrity of all displayed quotations: each output quote equals `raw_text[start:end]` for its section, with matching source metadata; invalid proposals never reach the UI. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| D5 | LangGraph demonstrably decomposes, retrieves, traverses, verifies, assesses, optionally retries once, and terminates, including timeout/failure cases. | **VERIFIED COMPLETE** | Actual normal-web hosted smoke completed all three OpenAI stages, G3/audited traversal/G4, PostgreSQL and saved read-back; compound/reformulation/failure paths verified offline. One case is not benchmark accuracy.
| D6 | The web UI supports input, loading/errors, individual claim results, source evidence, provenance paths, and a reviewer decision/note. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| D7 | Results and reviews are persisted without changing the original machine verdict; review access is appropriate for a local/student demo. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| D8 | Automated tests and a manual end-to-end smoke run pass without exposing secrets. | **VERIFIED COMPLETE** | 786-test comprehensive DB/cached-model regression, final static/proxy/Docker/browser/preservation checks; no known open P0 found. |
| D9 | A frozen 20-claim benchmark and evaluation script produce real counts, confusion matrix, retrieval@5, insufficient-evidence recall, quote integrity, tool success, review rate and latency. | **BLOCKED BY HUMAN ACTION** | Approved AI-assisted path: actual separate AI reviews, owner source inspection/adjudication of every case, version adoption/freeze and separately authorized real benchmark remain pending.
| D10 | Measured results are compared honestly with proposal targets; misses and limitations are documented, not edited out. | **BLOCKED BY HUMAN ACTION** | Approved AI-assisted path: actual separate AI reviews, owner source inspection/adjudication of every case, version adoption/freeze and separately authorized real benchmark remain pending.
| D11 | README, setup steps, environment template, architecture diagram, sample claims, known limitations and budget record are complete. | **VERIFIED COMPLETE** | Reconciled setup/README, environment, architecture, provider/API/evaluation guides, budget and limitations; final results explicitly pending. |
| D12 | A reliable local demo, short screen recording and final university presentation/report are prepared for final submission. Demo/assets/content are prepared in the sprint; recording, final slide/report assembly and team rehearsal remain explicit human tasks. | **BLOCKED BY HUMAN ACTION** | Team reproduction/rehearsal; actual recording and final measured report/presentation pending. |
| G0.1 | Inspect existing repository and proposal, create issues/branches/ownership map and define the MVP backlog. Do not erase existing content. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G0.2 | Agree on source edition. Recommended for reproducibility: the English original Official Journal edition of Regulation (EU) 2024/1689, rather than silently fetching a changed consolidated text. Record ELI/CELEX, edition URL, date accessed, checksum and precise selected sections. If the team prefers the current consolidated edition, explicitly approve and p... | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G0.3 | Select one hosted model provider and model ID, check present access/rate limits/pricing, set a project-side call/token budget and usage logging. Keep a mock client for offline work; never check API keys into git. | **VERIFIED COMPLETE** | Owner confirmed provider access, rate/pricing/credit evidence. Live authenticated execution and durable safeguards verified. |
| G0.4 | Choose and pin one FastEmbed model; determine embedding dimension and compatibility with pgvector; document first model download size and offline/cache handling. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G0.5 | Create repository skeleton, Python environment lockfile, frontend package lockfile, `.gitignore`, `.env.example`, Compose services, DB migrations, Makefile or documented scripts, CI lint/test basics. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G0.6 | Freeze initial request/result/error schemas and hand mock JSON fixtures to the frontend owner. Clarify input size and max atomic-claim count. Default: 1,500 characters / max five claims, with friendly validation errors; adjust only with team agreement. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G0.7 | Create a source-selection and baseline test document (`docs/decisions.md`); put an API-call budget guard in development settings, with live-provider tests opt-in. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G0-exit-1 | `docker compose config` passes; services start; `/api/v1/health` responds. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G0-exit-2 | A team member can install frontend/backend dependencies from lockfiles and run a no-network unit test. | **PARTIALLY COMPLETE** | This Windows laptop and isolated Docker project verified; second teammate laptop untested. |
| G0-exit-3 | `docs/decisions.md` contains selected corpus edition, model/provider, embedding ID/dimension and constraints. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G0-exit-4 | An API mock response renders in frontend without a live database or model call. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G1.1 | Download the official chosen EUR-Lex English edition using the most structured available source (HTML/XML preferred over PDF). Save retrieval metadata, raw content hash, source link, and license/attribution note in `data/source_manifest.json`. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G1.2 | Define a useful bounded subset of articles, paragraphs, definitions and annexes with enough cross-reference coverage to support 20 varied claims. Suggested starting inspection: definitions, high-risk classification, provider obligations, conformity assessment, and their referenced annexes. Confirm the actual identifiers in the chosen source before hard-co... | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G1.3 | Parse exact section boundaries and hierarchy; create stable canonical labels such as `ART_6_P1` or `ANNEX_III_ITEM_...` only where the official structure supports them. Preserve raw section text, ordering, parent label and official location. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G1.4 | Extract explicit references to other included articles/annexes; store unresolved links separately rather than inventing target nodes. Manually check a sample and mark edge provenance/verification. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G1.5 | Make parsing deterministic and idempotent; add fixtures covering headings, nested paragraphs, unusual whitespace, punctuation and cross-reference syntax. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G1.6 | Document corpus coverage and omissions (selected versus excluded sections); never claim a verdict about a part of law not indexed. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G1-exit-1 | Source manifest includes edition, URL, retrieval date, selected IDs, raw checksum and parser version. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G1-exit-2 | Parsed section order/labels match at least 10 manually inspected source samples, including articles and annexes. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G1-exit-3 | At least 10 reference links are manually checked where available; report the true count if the selected corpus contains fewer. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G1-exit-4 | Re-ingestion of the same source produces identical IDs and text hashes; malformed and unresolved edges are logged. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G2.1 | Implement migrations for documents, sections and references first; later add runs/evidence/reviews without breaking schema contracts. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G2.2 | Build a seeded import command with transaction boundaries and `ON CONFLICT`/upsert rules; avoid duplicates and partial corrupt imports. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G2.3 | Generate embeddings locally using the exact pinned FastEmbed model; store `model_id`, vector dimension and corpus hash so indexes cannot silently mix embeddings from different models. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G2.4 | Enable pgvector; implement cosine-distance retrieval and a PostgreSQL full-text `tsvector` index with appropriate English text configuration. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G2.5 | Add DB indexes and source/section integrity constraints. Start with exact pgvector search if the corpus is tiny; add an HNSW index only when justified and correctly configured for the chosen distance metric. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G2.6 | Add inspect/rebuild/check commands (document count, section count, vector nulls, unresolved references, source checksum). | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G2-exit-1 | Fresh migration + ingestion + embedding commands succeed on a clean DB. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G2-exit-2 | A second run adds zero duplicate sections or edges. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G2-exit-3 | All selected sections have nonempty raw text and embeddings of the expected dimension. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G2-exit-4 | Known phrase and known semantic queries return plausible canonical section IDs, with SQL parameterization and no raw LLM SQL. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G3.1 | Implement independent `lexical_search(query, limit=20)` using PostgreSQL full-text ranking and `semantic_search(query, limit=20)` using pgvector cosine distance. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G3.2 | Implement deterministic RRF using `score(d) = sum(1 / (k + rank_i(d)))` with a documented starting constant k=60; deduplicate by section ID and tie-break consistently. Return rank/score/method metadata; do not pretend RRF is a probability. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G3.3 | Return a default top five fused sections for the primary retrieval view; keep a separate bounded candidate pool for traversal/assessment. Preserve source-coverage filters. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G3.4 | Traverse | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G3.5 | Score/prioritize referenced sections against the claim; don't attach every reachable section as if it were supporting evidence. Track `initial_search` versus `reference_hop` origin and hop depth. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G3.6 | Add diagnostics for empty lexical hits, dense-only hits, duplicate hits, missing links, and out-of-scope queries. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G3-exit-1 | Tests cover keyword-only, semantic-only, overlapping results, stable RRF order, no-result cases, cycles and two-hop cap. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G3-exit-2 | One seeded claim retrieves a relevant direct passage and one seeded claim reaches a needed target through an explicit checked edge. | **PARTIALLY COMPLETE** | Audited target reachability verified; genuine legal evidence necessity needs human qualification. |
| G3-exit-3 | No path in a result contains an unindexed or fabricated section ID. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G3-exit-4 | The returned result exposes the exact path and ranks so UI/evaluation can inspect them. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G4.1 | Implement `verify_quote(section_id, candidate_text_or_span)` in pure Python. It may normalize repeated spaces, line breaks and typographic quote variants for matching only; keep a character-index map back to original `raw_text`. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G4.2 | For successful matches, return actual original substring, `(start, end)`, section ID, source URL, edition and `verified=true`; for failure return a typed rejection with no displayable quote. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G4.3 | Prefer evidence extraction by source span/offset over accepting freeform LLM quotes. LLM may identify section and relevant phrase; final quote must come from DB text. If multiple matches are ambiguous, require disambiguation or return multiple candidates safely. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G4.4 | Re-check all persisted/rendered evidence against its immutable section on serialization or read; if a source edition changes, invalidate/rebuild previous offsets rather than displaying mismatched text. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G4.5 | Cover exact, substring, repeated whitespace, Unicode punctuation, line breaks, duplicate phrases, off-by-one, wrong-section, nonexistent quote, manipulated offsets, and empty input tests. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G4-exit-1 | All accepted spans satisfy `quote == raw_text[start:end]`. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G4-exit-2 | All malicious/incorrect candidate quotations are rejected and do not reach the UI. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G4-exit-3 | Quote verifier works without network/API keys and contains edge-case regression tests. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G4-exit-4 | The frontend contract displays only `verified` spans from the backend, not LLM narrative copied into a quote block. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G5.1 | Define typed graph state: input, atomic claims, current index, queries, retrieved/linked section IDs, verified spans, assessment, retry count, verdict, review flag, errors and tool-event trace. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G5.2 | Implement nodes with narrow responsibilities: `decompose` → `retrieve` → `follow_references` → `select_and_verify_spans` → `assess_evidence` → `decide`; optional `reformulate` back to retrieval once, then finish or mark review. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G5.3 | Validate model output through Pydantic. Reject unsupported references, unknown verdict tokens, ungrounded spans or hallucinated section IDs. Never require a model to output its private reasoning. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G5.4 | Use a compact evidence-based critic prompt which can say insufficient or mixed. Only verified evidence can be cited in the final response. Ask it to consider exceptions/definitions found by traversal. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G5.5 | Add retry policy: retry only when search/evidence is inadequate and `retry_count==0`; ensure no more than two searches total per atomic claim and an overall graph step/time cap. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G5.6 | Route conflicting evidence, unresolvable citations, low-confidence judgment or provider failure to `NEEDS_REVIEW`/controlled failure; no confident fabricated answer. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G5.7 | Run separate atomic results for multi-claim input; preserve original text and decomposition order. Handle bad decomposition conservatively (review/clear error, no invented extra obligations). | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G5.8 | Record compact trace metadata: node names, timestamps, tool status, section IDs, hop paths and retry count. Do not log credentials, hidden chain-of-thought or sensitive input beyond the defined prototype policy. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G5-exit-1 | Mock-LLM tests prove direct success, contradiction, insufficient evidence, mixed review, one retry, provider timeout, invalid JSON, empty retrieval and two atomic claims. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G5-exit-2 | No graph test exceeds one reformulation per atomic claim or two reference hops. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G5-exit-3 | Every citation in all graph outputs passes G4; no LLM generated quote is directly rendered. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G5-exit-4 | Workflow terminates predictably; run status is recorded even when a tool fails. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G6.1 | Backend (Abbas): Implement typed FastAPI routes from Section 3, input validation, stable error codes, DB session management, health/readiness and a mock workflow adapter. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G6.2 | Frontend (Sabeeh): Build a clean submission page with examples, character/claim limit guidance, validation, loading, timeout, empty and error states. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G6.3 | Frontend: Build per-atomic-claim verdict cards and a clear distinct badge for `SUPPORTED`, `CONTRADICTED`, `INSUFFICIENT_EVIDENCE`, `NEEDS_REVIEW`. Avoid confidence percentages not backed by calibration. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G6.4 | Frontend: Build evidence panels with original quoted text, article/paragraph/annex identifier, official link, corpus edition, retrieved-via method, and expandable reference path/hop count. Visually separate quote verified from claim verdict. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G6.5 | Backend + frontend: Build a simple local reviewer form with allowed verdict choice, a short note (e.g., ≤1,000 chars), submission status and stored review history/effective outcome. Keep machine verdict immutable. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G6.6 | Frontend: Make keyboard interactions, focus, contrast, mobile layout, copyable citation and no-result states usable; use semantic labels and accessible status text. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G6.7 | Integration: Generate/maintain TS types from OpenAPI, configure same-origin/restricted CORS, avoid raw HTML rendering of untrusted legal/model text, and map backend errors to friendly messages. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G6.8 | Deployment safety: For a local single-reviewer demo, clearly label review controls. If remotely hosted without authentication, make reviewer mutations unavailable or restrict access; do not expose an anonymous public override endpoint. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G6-exit-1 | Frontend lint/typecheck pass; component tests or equivalent smoke checks cover all four verdicts and no evidence. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G6-exit-2 | Mock API yields all required UI states including verified citations and review notes. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G6-exit-3 | A real local API run renders exact DB source text and saves a review without rewriting the original verdict. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G6-exit-4 | A reviewer can trace the result back to the precise official section in two clicks or fewer from the result panel. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G7.1 | Replace mock workflow adapter with LangGraph service; align request/response schemas with frontend types. New production submissions use actual G5/G3/G4 tools; only hosted model behavior is mocked. OpenAPI and generated frontend types match. | **PARTIALLY COMPLETE** | Normal hosted integration verified offline; separately authorized live web smoke pending. |
| G7.2 | Apply migrations and ingest pinned corpus in Docker; confirm CPU embedding works from a clean environment. Separate Compose project/new volume automatically migrated to 0004 and imported all 347 sections / 375 actual CPU chunks in 101.437 s; zero-insert rerun. Existing cache restored read-only; second physical machine remains untested. | **PARTIALLY COMPLETE** | This Windows laptop and isolated Docker project verified; second teammate laptop untested. |
| G7.3 | Verify five golden scenarios through the UI: directly supported, contradicted, requires a linked section, out of corpus, conflicting/needs review. Actual browser runs are recorded in `docs/g7-verification.md`; labels are controlled mock assessments, not real-model accuracy. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G7.4 | Add graceful startup validation (missing API key, missing corpus, DB down), timeout error UI, and human-readable setup remedies. Offline mode needs no API key and refuses enabled live calls. Source, cache, database/migration, malformed output, timeout and interrupted-run cases pass. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G7.5 | Resolve contract/drift issues, run integration tests, and record five demo run IDs/screenshots if useful to the team (do not embed secrets). Eight HTTP traces and five browser run IDs documented; 246 full backend tests and frontend/static checks pass. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G7-exit-1 | The entire flow works in fresh Compose, without manual DB fiddling or hardcoded demo-only outputs. Separate production-container project/new volume used normal migrations and ingestion; real G3/G4 evidence and audited two-hop result persisted through the frontend HTTP proxy. Only hosted model behavior is explicitly mocked, as authorized. Five browser scen... | **VERIFIED COMPLETE** | Actual normal-web hosted smoke completed all three OpenAI stages, G3/audited traversal/G4, PostgreSQL and saved read-back; compound/reformulation/failure paths verified offline. One case is not benchmark accuracy.
| G7-exit-2 | All visible quotes in golden runs pass offset validation; each citation link opens the correct official source edition/location. G4 proof and official link/anchor binding are rechecked at persistence/read boundaries; all 18 development-probe quotations match original text. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G7-exit-3 | Reviewer decisions persist after refresh; errors are survivable; latency and model call count are visible in logs. Eight recorded results/reviews survived all three container restarts; browser restored its saved override from the run URL; sanitized production timing log observed. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G7-exit-4 | Freeze new feature development after this gate unless a P0 defect blocks correctness. G8/G9 remain unstarted and require separate approval. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G8.1 | Dataset (Zaid leads): Create 20 labelled claims using the proposal's selection buckets: 6 supported, 4 contradicted, 5 multi-hop, 5 insufficient. Include independent `gold_verdict`, expected section IDs, `requires_cross_reference`, case notes and source edition. Treat multi-hop as a *flag/selection category*, not a fifth verdict. | **BLOCKED BY HUMAN ACTION** | Approved AI-assisted path: actual separate AI reviews, owner source inspection/adjudication of every case, version adoption/freeze and separately authorized real benchmark remain pending.
| G8.2 | Annotation: Two members independently label verdict and expected sections; third adjudicates disagreements. Keep original labels, disagreements and final adjudication; freeze the evaluation file/hash before final scoring. | **PARTIALLY COMPLETE** | Original staffing not performed; owner-approved AI-assisted alternative implemented/tested, with all actual AI reviews and owner source validation still pending.
| G8.3 | Leakage control: Use a separate tiny development/smoke set for prompt tweaks. If prompts are changed after inspecting evaluation failures, disclose the change and distinguish exploratory scores from the frozen final run. | **VERIFIED COMPLETE** | Separate development smoke claim; gold-free API projection/wire tests; no tuning on frozen answers. |
| G8.4 | Evaluation script: Run 20 cases consistently and export per-case JSON/CSV plus summary Markdown; capture corpus/model/prompt versions, runtime settings, invocation count and latency. Do not fabricate scores when hosted API is unavailable. | **VERIFIED COMPLETE** | Twenty actual hosted cases exported with source/model/code bindings, usage and latency. |
| G8.5 | Metrics: Report counts and percentages for verdict accuracy, confusion matrix, retrieval@5, insufficient-evidence recall, tool call success, quote integrity, review rate and median/p95 latency. Show examples of failures and unresolved citations. | **VERIFIED COMPLETE** | Measured counts, denominators, target comparisons, error analysis and figures exported. |
| G8.6 | Engineering tests: Unit tests for parse/index/reference/quote/route logic; DB integration tests; API schema tests; frontend typecheck/lint; a short E2E smoke checklist. Validate invalid input, API timeout, zero evidence, malicious source text/prompt injection and source edition mismatches. | **VERIFIED COMPLETE** | 786-test comprehensive DB/cached-model regression, final static/proxy/Docker/browser/preservation checks; no known open P0 found. |
| G8.7 | Fix P0 defects: Bad quotation, wrong offset, infinite loop, fabricated reference, lost review, secret leak, unbounded cost or unavailable local demo. Document P1/P2 imperfections rather than hiding them. | **VERIFIED COMPLETE** | 786-test comprehensive DB/cached-model regression, final static/proxy/Docker/browser/preservation checks; no known open P0 found. |
| G8.8 | Optional diagnostic only if time remains: Compare hybrid retrieval with lexical-only/semantic-only, or traversal-enabled versus disabled, on the frozen set; label analyses exploratory if tuning would bias final reporting. | **NOT IMPLEMENTED** | Explicitly optional diagnostic; not required for MVP completion. |
| G8-exit-1 | The benchmark contains exactly 20 unique IDs, frozen annotation metadata and a source-edition checksum. | **BLOCKED BY HUMAN ACTION** | Approved AI-assisted path: actual separate AI reviews, owner source inspection/adjudication of every case, version adoption/freeze and separately authorized real benchmark remain pending.
| G8-exit-2 | Evaluation can be rerun from documented commands and produces a confusion matrix and case-level evidence references. | **BLOCKED BY HUMAN ACTION** | Approved AI-assisted path: actual separate AI reviews, owner source inspection/adjudication of every case, version adoption/freeze and separately authorized real benchmark remain pending.
| G8-exit-3 | Actual metrics are compared to target thresholds in Section 2 with clear denominators; no invented or silently excluded cases. | **BLOCKED BY HUMAN ACTION** | Approved AI-assisted path: actual separate AI reviews, owner source inspection/adjudication of every case, version adoption/freeze and separately authorized real benchmark remain pending.
| G8-exit-4 | No P0 citation-integrity, loop, credential or destructive-data bug remains open. | **VERIFIED COMPLETE** | 786-test comprehensive DB/cached-model regression, final static/proxy/Docker/browser/preservation checks; no known open P0 found. |
| G9.1 | Finish README: project pitch, architecture, supported/unsupported scope, prerequisites, `.env.example`, quick start, seed/reseed, model setup, run/tests/evaluation, troubleshooting and disclaimer. | **VERIFIED COMPLETE** | Reconciled setup/README, environment, architecture, provider/API/evaluation guides, budget and limitations; final results explicitly pending. |
| G9.2 | Provide `docs/architecture.md` with data flow, state transitions, retry limits, source-offset contract and human-review behavior. Updated/tested against normal offline workspace, separately authorized hosted CLI and read-only historical view on 2 December; not a claim of complete G9 submission. | **VERIFIED COMPLETE** | Existing goal report and regression; engineering behavior, not verdict accuracy. |
| G9.3 | Prepare demonstration script: one supported, one contradicted, one two-hop, one insufficient, one needs-review case; include a visible source and a saved review note. | **VERIFIED COMPLETE** | Existing five-scenario offline runbook and authentic saved OpenAI result/assets; no inference required. |
| G9.4 | Produce 3–5 minute demo recording and presentation showing *real* application behavior, hybrid retrieval, citation verification, reference traversal, bounded LangGraph retry, evaluation results and honest limitations. | **BLOCKED BY HUMAN ACTION** | Team reproduction/rehearsal; actual recording and final measured report/presentation pending. |
| G9.5 | Prepare final report: methodology, exact corpus edition/coverage, technical decisions, benchmark annotation method, metric definitions, observed results, failure analysis, ethics, budget spent and future work. | **VERIFIED COMPLETE** | Final technical report contains actual measurements, limitations, source scope and reproducibility evidence. |
| G9.6 | Check repository for leaked credentials/large model caches/unlicensed assets, verify a clean checkout, freeze dependencies, tag final version and rehearse the local fallback demo. | **PARTIALLY COMPLETE** | Report draft and release preparation available; measured evaluation/final release pending. |
| G9-exit-1 | A teammate follows README from a clean checkout and completes a verify-and-review flow. | **BLOCKED BY HUMAN ACTION** | Team reproduction/rehearsal; actual recording and final measured report/presentation pending. |
| G9-exit-2 | Recorded demo and report use actual measured data and consistent source edition/version. | **BLOCKED BY HUMAN ACTION** | Team reproduction/rehearsal; actual recording and final measured report/presentation pending. |
| G9-exit-3 | Final repository contains tests, setup docs, architecture, data manifest, evaluation outputs and sample inputs; no `.env` secrets. | **VERIFIED COMPLETE** | Local repository contains source/tests/setup/architecture/manifest, measured outputs and examples. Staged credential scan passed across 59 files with zero matching findings. |
| G9-exit-4 | Local recorded demo works even if cloud hosting/API quota fails on presentation day; if the hosted LLM is essential to a live run, show a genuine previously recorded run and explain it. | **VERIFIED COMPLETE** | Existing five-scenario offline runbook and authentic saved OpenAI result/assets; no inference required. |

## Proposal deliverables not hidden by a checkbox

The proposal additionally requires AI-assistance disclosure, no legal certification,
a local fallback, original-source licensing/provenance, a budget record, practical
startup commands and a final university report/recording. Existing disclaimers,
source attribution and local fallback are verified; the final report draft records
AI assistance and the limits of the development-only real-provider observations.
Final measured evaluation and genuinely independent review remain open. Optional
public hosting/domain purchase is not required and has not been introduced.
