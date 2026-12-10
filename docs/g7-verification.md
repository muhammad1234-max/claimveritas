# G7 integrated application verification

Implementation date is 21 November 2026. Branch
`goal/g7-system-integration` starts at the clean approved G6 checkpoint
`9069f0cce72ef235d0a3c9f55f3ff66a0e0a943d`. The normal G6 push was verified
against the remote SHA. With the owner's explicit approval, Foundation checks
was disabled for that push and restored to its previous active state.

## Integrated data flow

The production submission endpoint now constructs `WorkflowService`.
Its new requests use the G5 isolated-process runner with actual
`CorpusRepository`, `RetrievalService`, `CorpusTools`, cached
`FastEmbedCPU` and `QuoteVerifier`. Shared dependency construction in
`workflow.offline.corpus_dependencies` is also used by the G5 CLI.
The inherited G6 storage/review methods preserve historical fixture runs.
The G6 statement-to-verdict fixture adapter is retained for historical regression
tests and supplies no new production submissions.

```mermaid
flowchart TD
  UI[Next.js claim and explicit mock scenario] --> Proxy[Same-origin proxy]
  Proxy --> API[FastAPI validation and request ID reservation]
  API --> Worker[Isolated G5 LangGraph worker]
  Worker --> Decompose[Validated decomposition]
  Decompose --> Search[G3 hybrid search]
  Search --> Follow[12 audited references / max two legal hops]
  Follow --> Select[Mock model selects offsets from actual tool windows]
  Select --> Verify[G4 checks original PostgreSQL section]
  Verify --> Assess[Controlled mock assessment]
  Assess --> Decide[Decision / review / one retry]
  Decide -->|insufficient and retry count zero| Search
  Decide --> Output[G4 final serialization]
  Output --> Persist[Parent rechecks source and paths / atomic persistence]
  Persist --> Read[Saved run read revalidates citations and paths]
  Read --> UI
  UI --> Review[Append-only reviewer decision]
```

Every claim still passes through the actual graph, source store, hybrid retrieval,
audited traversal and deterministic quotation checks. Only the hosted model is
substituted. No source ID, quotation or offset is predetermined in the HTTP
submission path.

## Explicit mock behavior and limits

The UI and request schema expose an offline mock assessment scenario. Default
`insufficient` conservatively exercises one retry and abstention. Support,
contradiction, mixed review, linked-evidence selection, retry-success and
retry-abstention scenarios are controlled demonstrations. Their labels are
chosen by the user. They do not measure entailment or legal accuracy.
The model ID is `offline-scripted-mock` and `assessment_mode` is `mock`.

`OfflineWorkflowModel` reuses G0's validating mock client. It splits lines or
sentence boundaries into verbatim input spans, selects lines from the actual
G5 source windows and returns structured judgments over the resulting evidence IDs.
Selection favors lines containing “shall”, then input-word overlap and length.
It selects up to two windows, with a linked target preferred in the linked case.
Lines are trimmed through explicit offsets and capped at 800 code points.
They can end inside a word. The returned quotation remains the exact original slice.
The model neither supplies quotation text nor bypasses G4.

This is a deliberately limited model substitute. Selected text can be irrelevant,
overlapping or missing a necessary qualification. A chosen support/contradiction
scenario assigns that relation to available evidence without proving it.
Empty evidence still produces insufficiency through G5. Sentence splitting can
be ambiguous. Existing G5 limits remain in force, including five atomic claims,
one reformulation per claim, two legal hops, ten linked sections, 80 graph steps,
26 mock calls, bounded prompt/output allocations and a 90-second worker deadline.

## Persistence and recovery

Alembic `0004_workflow_runs` extends the G6 tables. Existing runs receive completed
status and legacy fixture metadata. New runs are reserved as `running` with
their UUID, original input, source edition/hash, model ID, scenario and start time.
Atomic results remain relational and add retry count plus structured workflow
metadata containing claim offsets, queries, attempts, judgments and errors.
Evidence stores the complete G4 proof and separate G3 ranking/path provenance.
Runs retain trace events, usage counters, errors and terminal status/time.

Finalization is one database transaction. The parent independently validates G5
results, original input mapping, resource counters, source version, every G4 proof
and every reference path before committing results/evidence and terminal status.
An invalid output rolls back all partial results and marks the reserved run failed.
The database permits only a running-to-completed/failed run transition.
Terminal runs, atomic suggestions, evidence and reviews retain mutation guards.

The browser creates its request UUID before submission and displays it in the
saved-run field. The run ID is also retained in the URL. Reloading the page restores that saved
result without issuing another model call. Repeating the same input/scenario uses
the existing UUID. The API reuses
an existing reservation/result. Reusing its UUID for different input/scenario
returns 409. Concurrent duplicate requests observe the running reservation and
perform one execution. A process-local semaphore admits one new workflow at a
time and returns a recoverable 503 when occupied.

If an API worker is interrupted before finalization, its reserved run remains
running. Reads beyond the 90-second execution ceiling plus a 30-second recovery
margin mark it failed with `interrupted_or_expired`. The recovery is read-triggered.
Partial database writes roll back, and empty failed results display safely.
A normal client timeout can be recovered by loading the known run ID.
The API can finish a request after the browser stops waiting.
The parent's progress channel retains completed claims' retry/attempt metadata
while withholding evidence and assessment text. A final audit found that the G5
progress channel previously omitted completed results entirely. That could erase
earlier retry counts if a later claim hit the hard deadline. G7 corrects this and
adds a regression that reconstructs the failed run from sanitized progress.

## Citation and reference integrity

G4 checks occur in the graph, during graph finalization, in parent persistence
and on every saved-run/evidence read. Section text, original offsets, edition,
source identifiers, hashes and original quotation are retained. Rejected proposals
produce no displayable quotation. Role judgments remain separate from quote proof.

The API path contract now represents explicit `reference` and `containment`
steps. It checks two **legal reference** hops while retaining structural moves.
Persisted paths are revalidated against the frozen 12-occurrence allowlist,
including complete occurrence metadata. Containment must follow the actual
parent-child relation. Direction, seed, endpoint and contiguity must agree.
All 112 unreviewed candidates and 57 diagnostics remain excluded.

The client validates edition/section binding, original code-point span length,
official URL shape, lifecycle state and path continuity. It displays backend
quotations through React escaping. API-level source checks remain authoritative.
Historical G6 direct fixture evidence remains readable with its original model
and provenance labels.

## Readiness and errors

Readiness validates the source pin, existing CPU cache, migration revision and
complete corpus inventory. Missing source/cache, unavailable/unprepared database
and a mistakenly enabled provider setting return sanitized remedies.
Offline mode requires no API key. No hosted transport is enabled.
The UI checks readiness on load and displays the same safe remedies.
Readiness is separate from process liveness and is rechecked before new execution.

The worker keeps G5's hard deadline, graph bounds and controlled failure/review
routes. The proxy waits at most 120 seconds and the client at most 125 seconds,
leaving room for the 90-second worker and bounded persistence/cleanup.
Tool/model exceptions and malformed outputs are sanitized. Run ID, status,
duration and mock call count appear in application logs. Prompts, credentials,
submitted claim text and private reasoning are excluded from those log messages.
Saved run metadata contains the submitted input as required for review.

## Actual development probes

The following HTTP probes went through the running Next.js proxy, FastAPI,
LangGraph, actual cached CPU retrieval, G4 and PostgreSQL. Each also passed
idempotent resubmission, review append and saved-result reload. Full JSON traces
are retained locally in ignored `artifacts/g7-smoke.json`. They are reproducible
with `scripts/g7_smoke.py`.

| Scenario | Run ID | HTTP seconds | Nodes / mock calls |
|---|---|---:|---|
| Support | 22eca546-4af8-497f-b127-23cab65ddca2 | 8.844 | 8 / 3 |
| Contradiction | 967b6ddd-8ab5-4bef-9575-94458f7f3724 | 8.482 | 8 / 3 |
| Linked support | 232c2021-8c4f-4132-ad1f-58ebd79e429d | 8.429 | 8 / 3 |
| Mixed review | 9b2ab425-7fcf-43a3-8e50-0d23efe0a36f | 9.543 | 9 / 3 |
| Insufficient after retry | 2a9d86ae-83b9-4a6f-94f5-529690afbbc7 | 6.873 | 14 / 6 |
| Retry then support | 601922b7-e76e-4bba-b3d9-dd8d71a8b8da | 6.850 | 14 / 5 |
| Retry then abstention | ca10787a-82c4-4177-9cc4-ec095c2cb19c | 6.844 | 14 / 5 |
| Two atomic claims | b332cd6d-808f-47b6-b86a-a6c897af09d1 | 6.872 | 14 / 5 |

These timings are development observations during concurrent testing, including
HTTP overhead and fresh worker/cache loading. They are not benchmark latency or
model accuracy. Stored duration starts after readiness and ends at persistence.

Actual browser submissions independently verified the five required UI scenarios.
Browser-created support run `01ce2ad1-25c6-4e5f-a9f0-71835db54a54` showed the
Article 11 timing passage. Contradiction run
`d731cdc8-137b-483a-a4c3-c8a8c93217bd` showed controlled contradiction.
Linked run `c70dbb43-994e-4332-bf26-6ea944858b3d` displayed the substantive
Article 9 risk-management passage at [365,613).
Its path retained Article 11 → Article 11(1) containment, the audited reference
to Annex IV, containment into Annex IV item 5 and the audited reference to Article 9.
The two occurrence IDs match the G5 audit.

Browser review run `8ee3afe9-bed8-4af1-8fa0-dabad65ff31f` kept its original
NEEDS_REVIEW suggestion after an INSUFFICIENT_EVIDENCE override and note were
saved and reloaded. Out-of-corpus development input run
`0fb91079-d4f7-4b4d-9d5b-3cf768405188` showed one retry and insufficiency.
The mock controls these judgments. Source existence is independently verified.
Browser results exposed runtime, model-call count, retry count and expanded path.

Example execution summaries from the stored HTTP traces:

```text
linked 232c2021-8c4f-4132-ad1f-58ebd79e429d
  decomposition -> hybrid_search -> audited traversal -> span selection
  -> G4 verification -> mock assessment -> decision -> final verification
  8 graph steps, 3 mock calls, 0 retries, controlled SUPPORTED
  Article 11 -> Article 11(1) -> Annex IV -> Annex IV item 5 -> Article 9
  2 audited reference hops; intervening steps are explicit containment

retry_success 601922b7-e76e-4bba-b3d9-dd8d71a8b8da
  first selection empty -> decision -> one reformulation -> fresh retrieval
  -> verified source spans -> mock assessment -> final verification
  14 graph steps, 5 mock calls, 1 retry, controlled SUPPORTED

insufficient 2a9d86ae-83b9-4a6f-94f5-529690afbbc7
  initial retrieval/verification -> mock insufficient -> one reformulation
  -> fresh retrieval/verification -> mock insufficient -> bounded termination
  14 graph steps, 6 mock calls, 1 retry, INSUFFICIENT_EVIDENCE
```

These summaries describe recorded operations rather than hidden reasoning.
Each persisted attempt retains its G3 query, ranking and trust diagnostics.

## Verification and reproduction

The first new G7 test run passed 18 cases and failed a negative test that assumed
one evidence row when two legitimate retrieved candidates existed. Restricting the
test's selected row to ordinal zero corrected that assumption. No algorithm
failure was suppressed. The browser automation initially used an exact label
locator that included option text; a combobox-role locator correctly selected
the visible scenario. Preliminary full regression passed 240 tests.

Fresh-schema verification applied all migrations in a disposable UUID schema,
generated the actual 384-dimensional vectors locally with the pinned CPU model,
imported all 347 sections / 375 chunks and passed a repeated zero-insert import.
It preserved the development database and volume. The additional concurrency
and missing-source/cache tests passed in the same targeted run
(four passed in 102.55 seconds). Production-container workflow execution also
uses the actual CPU cache and source mounts.

```powershell
docker compose up -d --build --wait
# Idempotent preparation on a clean migrated database, with the already prepared cache
docker compose exec -T backend python scripts/corpus_db.py ingest
.\backend\.venv\Scripts\python.exe scripts/g7_smoke.py
.\backend\.venv\Scripts\python.exe scripts/g7_smoke.py --reload
.\backend\.venv\Scripts\python.exe scripts/docker_smoke.py
.\backend\.venv\Scripts\python.exe scripts/verify.py
Set-Location backend
.\.venv\Scripts\python.exe -m pytest --run-db --run-model
```

The cache must be restored/prepared explicitly before first offline use. Nothing
in graph execution downloads weights.

### Fresh Compose installation check

A separate Compose project, `claimveritas-g7-clean`, was created from the existing
production images with a new named database volume and isolated loopback ports
15432/18000/13000. The normal development project and its volume were preserved.
Only port/image overrides were needed; application environment, source/cache
mounts and migration service were unchanged. Cached images were used with
`--no-build --pull never` after the production builds had passed.

First startup automatically applied all four migrations, ending at
`0004_workflow_runs`. The documented container ingestion command generated the
actual pinned CPU embeddings and inserted the complete frozen inventory:
one document, 347 sections, 347 section vectors, 375 chunks, one profile,
124 references and 57 diagnostics. Observed import time was **101.437 seconds**.
A second import inserted zero rows, skipped encoder loading and took 0.328 seconds.
No SQL repair, model download or corpus change was needed.

Through this stack's Next.js HTTP proxy, run
`3b41bd94-76ca-4fff-ad3a-b50c9d5df60d` completed with two original-text quotations,
including the audited two-hop path, eight graph steps and three mock model calls.
Stored execution duration was 3,926 ms. Its original SUPPORTED mock suggestion
remained intact after a NEEDS_REVIEW reviewer decision was saved.
This alternate-port probe used the local HTTP client without an Origin header;
the actual browser scenarios used the documented port 3000 and its approved
origin checks. A second physical teammate machine remains untested.
After restarting this fresh project's database, backend and frontend, its saved
result and review matched the recorded JSON exactly. The validation project's
containers were then stopped; its named volume was retained. The normal
development application remains running at `http://localhost:3000`.

The final operational checks passed production image builds and Compose startup,
PostgreSQL 17.10 with pgvector 0.8.2, migration head `0004_workflow_runs`, backend
DB connectivity, API health and frontend HTTP rendering. The container import
command inserted zero rows across all seven corpus tables and skipped encoder
loading on reuse (observed 0.212 seconds).

PostgreSQL, backend and frontend containers were restarted with their existing
volume. All eight recorded workflow results and their reviews matched the saved
JSON on reload. A fresh browser navigation to the reviewer run URL restored its
original NEEDS_REVIEW suggestion and saved INSUFFICIENT_EVIDENCE override.
A production request logged only its run ID, completed status, 3,732 ms duration
and three mock model calls. That request is
`ead37638-b825-4efc-817a-01a5b15a449d`.

Before/after complete-row fingerprints matched for all seven frozen corpus
tables, including vectors. Counts remain one document, 347 sections, 347 section
vectors, 375 chunks, one model profile, 124 resolved references (12 inspected and
112 unreviewed) and 57 diagnostics. The raw source checksum remains
`8f0b656302f9864cc87e040c371f209a9d65ae1a6cecc25ca5eb737e872d721a`.
The exact table fingerprints/method are documented in the G4 report.
The committed source snapshot, encoder pin, G3 retrieval and G4 verifier have
no source diff from G6. G7 adds execution metadata and appends development runs.

The final full regression after the timeout-metadata correction passed
**246 tests in 195.66 seconds**, including actual database/model opt-ins.
The focused workflow/recovery checks passed **59 tests in 30.99 seconds**.
The final offline verification passed
**190 tests / 56 explicit opt-in skips in 19.40 seconds** plus Ruff lint/format
(73 Python files), frozen-source and OpenAPI validation, ESLint, TypeScript and
both React renderer suites.
Frontend regressions include failed/running lifecycle display, malformed trace
and source metadata, response errors, readiness remedies and refresh-loading
state. All **18/18 evidence quotations** in the eight HTTP development probes
matched their frozen original section slices and metadata. This is a development
integrity check, not the G8 benchmark or a measure of verdict accuracy.
Final credential-signature review found no matches across 138 candidate repository
files. Environment secrets, model weights, local artifacts and build/dependency
directories remain ignored. G7 is committed locally; pushing G7 is a separate step.

## Remaining boundaries

Real-model access, rate limits and durable provider spend accounting remain open
G0 work. All assessment results here use the explicit mock and establish workflow
behavior only. No live API or hosting costs were incurred. G8 owns the frozen
benchmark, independent labels and measured accuracy. This phase neither creates
nor tunes that evaluation set. Full assistive-technology auditing and deployment
on a second teammate machine remain unperformed.

Fresh ingestion was verified both in an isolated schema and in a separate Compose
project with a new PostgreSQL volume. Initial dependency installation and model
preparation on a second physical machine remain untested.
Local reviewers remain unauthenticated and restricted to the intended loopback
demo configuration. Future remote hosting must disable reviewer writes or add
approved access controls. After this gate, freeze feature development except for
confirmed P0 fixes. G8 requires separate approval.
