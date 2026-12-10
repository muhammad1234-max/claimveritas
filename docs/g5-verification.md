# G5 LangGraph workflow verification

Verification date is 18 November 2026. Development branch is
`goal/g5-langgraph-workflow`, based directly on the clean G4 commit
`e73ef84d08ad43e5563d988e6182d6d6eefe8958`. The normal G4 push was verified
against the remote branch. The owner approved temporarily disabling Foundation
checks for this push. Its initial `active` state was restored and verified.

G5 connects the existing retrieval, audited traversal and quotation services in
a bounded LangGraph. Every assessment in this phase uses the G0
`MockModelClient`. The CLI requires explicit scripted responses, labels the
output `assessment_mode=mock` and identifies the model as
`offline-scripted-mock`. Results demonstrate orchestration and source integrity.
Evaluating model judgments requires the later approved provider/evaluation work.

The implementation uses the installed, pinned LangGraph 1.2.20 and Pydantic
packages. StateGraph defines the nodes and conditional edges, with a recursion
limit alongside application resource bounds. Node inputs and outputs receive
explicit validation because graph state propagation alone is insufficient to
validate every intermediate mutation. [LangGraph Graph API documentation](https://docs.langchain.com/oss/python/langgraph/graph-api)

```mermaid
flowchart TD
  Start --> decompose
  decompose --> retrieve
  retrieve --> follow_references
  follow_references --> select_and_verify_spans
  select_and_verify_spans --> assess_evidence
  assess_evidence --> decide
  decide -->|adequate supporting or contradicting evidence| finish_claim
  decide -->|insufficient, retry count zero| reformulate
  reformulate --> retrieve
  decide -->|insufficient after retry| finish_claim
  decide -->|uncertain or conflicting| mark_review
  mark_review --> finish_claim
  finish_claim -->|another atomic claim| retrieve
  finish_claim -->|all claims processed| finalize
  finalize --> End
  Failure[Malformed model output or tool failure] --> mark_review
  Fatal[Decomposition failure, resource cap, worker failure or stale final citation] --> Failed[Failed run with review results]
```

The internal `State` schema preserves the original input, ordered atomic claims
and their input offsets, current claim index, phase, queries, retry count, initial
and linked hits, attempt metadata, verified evidence, assessment, verdict, errors,
results, trace and resource counters. Model schemas forbid extra fields and use
strict scalar types. The runner accepts input text and trusted dependencies.
Callers cannot submit arbitrary restored graph state through the CLI.

| Node | Contract and responsibility |
|---|---|
| `decompose` | Validate 1–5 nonblank atomic claims with exact input spans, source order and complete non-whitespace coverage. Ambiguous, reordered, omitted or invented wording fails conservatively. |
| `retrieve` | Use G3 hybrid search with top five results and its existing 20-per-method candidate limits. Preserve returned ranks, scores and diagnostics. |
| `follow_references` | Use G3 audited traversal from the initial IDs, at most two legal hops and ten additional sections. Preserve containment moves, occurrence provenance and diagnostics. |
| `select_and_verify_spans` | Ask for section IDs and integer spans within supplied source windows. Verify every selection through G4. Deduplicate identical selections. Any invalid selection routes the claim to review. |
| `assess_evidence` | Supply only verified evidence. Require one judgment per evidence ID and a bounded explanation. Accept supporting, contradicting, context, mixed and insufficient assessments through strict schemas. |
| `decide` | Map an adequate assessment to a verdict. Conflicting relations, mixed evidence or uncertainty require review. Insufficient evidence alone permits the one retry. |
| `reformulate` | Generate one bounded alternative query for the original atomic claim. Reset candidates, quotations and assessment before the second search. |
| `mark_review` | Record NEEDS_REVIEW. Invalid tool/model output clears partial evidence and assessment. Valid uncertain/conflicting assessments retain their checked evidence for inspection. |
| `finish_claim` | Record a separate result with input mapping, attempts, queries, retry count, evidence and errors. Reset per-claim state before the next claim. |
| `finalize` | Recheck every emitted citation through G4 serialization before releasing the final report. A stale citation fails the run safely. |

Decomposition deliberately requires verbatim contiguous input fragments. This
preserves an inspectable mapping and prevents invented obligations. Semantic
rewriting, resolving pronouns and proving that a fragment is atomic require model
judgment. The present mocks exercise the schema and routing, and ambiguous
decomposition returns the original statement for review.

The `CorpusTools` adapter reuses `RetrievalService.search`,
`follow_references`, `QuoteVerifier.verify_hit` and `serialize`.
Complete G3 hits remain internal. Public attempt summaries preserve source IDs,
rankings, method scores, winning chunk metadata, diagnostics and full traversal
paths. A citation retains the full G4 proof and its separate G3 retrieval metadata.
The HTTP contract remains at its existing stage. Mapping these internal results
into persisted API responses belongs to the later integration work.

The selector receives a window of up to 3,000 code points per candidate, starting
up to 200 characters before the winning chunk, or at the section start when there
is no chunk. It sees absolute section offsets and the full section length. This
keeps prompts bounded and makes omissions explicit. Each selected quote is at most
3,000 code points. G4 checks the complete original section in PostgreSQL. Windows
can cross chunk boundaries. A needed qualification beyond a supplied window can
be missed, so adequate quote integrity alone cannot establish sufficient context.

Assessment output identifies every supplied evidence ID exactly once. Unknown
IDs, duplicate IDs and unsupported conclusion tokens are rejected. An asserted
supporting/contradicting conclusion requires a corresponding relation. Conflicting
supporting and contradicting relations override a confident conclusion and route
to review. Empty evidence produces an insufficient assessment deterministically.
Short explanations remain model judgments linked to evidence IDs. Semantic
correctness and completeness of those explanations require separate evaluation.

| Resource | Default hard ceiling |
|---|---:|
| User input | 1,500 Unicode code points |
| Atomic claims | 5 |
| Searches per atomic claim | 2 |
| Reformulations per atomic claim | 1 |
| Initial / additional linked sections per attempt | 5 / 10 |
| Legal reference hops | 2 |
| Selected spans per attempt | 15 |
| Graph node executions | 80 |
| Tool invocations per run | 500 |
| Model invocations per run | 26 |
| Conservative allocation per model invocation | 64,000 |
| Conservative allocation over the run | 1,500,000 |
| Model output allocation | 8,192 |
| Isolated process runtime | 90 seconds |
| PostgreSQL statement / connection timeout | 5 seconds / 5 seconds |

Offline model allocation counts UTF-8 prompt bytes, the serialized schema and an
output allowance before each attempted call. Failed attempts consume the
allocation. Output serialized byte size is also bounded. These are conservative
offline limits, rather than measured provider token usage. The existing disabled
provider configuration and `CallBudget` guard retain their separate purpose.
A future hosted adapter must additionally enforce the approved provider limits,
transport timeout and durable spend accounting.

`run_workflow` is the in-process library interface. It checks time before and
after calls and nodes, and bounds graph execution. A blocking synchronous tool
cannot be preempted in that interface. The supported CLI uses `run_isolated`,
which creates dependencies and executes the graph in a disposable spawned process.
Its parent enforces the wall deadline including dependency setup, terminates
blocked work and reaps the child. Cleanup has bounded waits of up to 2.2 seconds
beyond the deadline, plus operating-system scheduling overhead. Database work is
read-only. On a timeout, the parent returns a failed run and review results with
empty evidence. Use this isolated boundary for future request integration.

Individual tool/model failures produce sanitized error codes and a review result
for that claim. Subsequent claims can proceed within the remaining budget.
Decomposition, global resource, worker and final citation failures mark the run
`failed`. Model/provider errors never trigger reformulation. An insufficient
second assessment yields INSUFFICIENT_EVIDENCE. Source unavailability yields
review/failure through the tool boundary.

Events record sequence, UTC timestamp, node, operation, status, claim index, retry
count and selected source/path metadata. Attempts preserve retrieval diagnostics.
Prompts, proposed quote text, raw exception messages, credentials and private
reasoning are excluded from traces. The result contains the original submitted
statement as required for claim mapping. LangSmith tracing is explicitly disabled
inside execution even if enabled in the surrounding environment.

From the repository root, the reproducible examples use the existing imported
database and cached model files. Each JSON fixture supplies all mock responses.

```powershell
.\backend\.venv\Scripts\python.exe scripts/run_workflow.py scripts/fixtures/g5-direct.json
.\backend\.venv\Scripts\python.exe scripts/run_workflow.py scripts/fixtures/g5-retry.json
.\backend\.venv\Scripts\python.exe scripts/run_workflow.py scripts/fixtures/g5-review.json
# After rebuilding the existing backend image
docker compose exec -T backend python scripts/run_workflow.py scripts/fixtures/g5-direct.json
.\backend\.venv\Scripts\python.exe scripts/verify.py
Set-Location backend
.\.venv\Scripts\python.exe -m pytest --run-db --run-model
```

The local engine was initially stopped. The first database probe timed out, and
the system-wide Docker executable path was absent. Starting the installed per-user
Docker Desktop and the existing Compose services restored connectivity. Fingerprints
then matched the G4 baseline before integration tests.

The first workflow suite passed 51 tests and failed one successful-process test
that used a five-second timeout during concurrent Docker startup. That case passed
alone. It now allows 20 seconds for successful process startup, while a separate
10-second blocked-tool test verifies that the tool was reached, the deadline
fired and the child was reaped. Both outcomes remain explicitly tested.

The first integration run passed 60 of 61 cases. Its adversarial edge test injected
diagnostic rows into the G3 repository's resolved-edge interface and expected
success. Those rows intentionally have no target ID. The actual workflow correctly
returned review after the tool rejected them. The corrected test checks that
failure explicitly, while a separate test injects all 112 unreviewed candidates
and verifies their exclusion during successful traversal.

The completed regression run on 18 November passed **219 tests in 105.39 seconds**,
including 63 new G5 cases (57 offline cases and six database/model cases).
The default offline run passed **183 tests**, with 36 explicit database/model
opt-ins skipped. Ruff lint and format, OpenAPI consistency, frozen snapshot
validation, ESLint, TypeScript and the synthetic quotation render checks passed.
Backend production image build/startup and the container workflow passed.
Docker smoke verified PostgreSQL 17.10, pgvector 0.8.2, migration
`0002_corpus_storage`, backend database connectivity, API health and frontend
rendering. Live model calls were disabled.

The maximum-size synthetic run processed five atomic claims with one retry each,
ten searches, 26 mock calls and 62 node executions. Blocking-tool tests reached
the tool, returned a deadline failure and reaped their worker. Controlled fixtures
covered support, contradiction, insufficiency, conflict, uncertainty, malformed
JSON, missing or invented source IDs, invalid spans, stale citations, tool errors,
resource caps, multiple claims and deterministic repeated execution.

These are excerpts from actual local JSON reports. The input in all three
development scenarios was `technical documentation prepared before placing a
system on the market`. Fixture selections and assessments are scripted.

| Scenario | Recorded UTC start | Node sequence | Observed result |
|---|---|---|---|
| Direct | 2026-11-18 11:28:10.340583 | decompose → retrieve → follow_references → select_and_verify_spans → assess_evidence → decide → finish_claim → finalize | Completed, SUPPORTED, zero retries, eight nodes, six tool invocations, three mock calls |
| Retry | 2026-11-18 11:24:40.855865 | decompose → retrieve → follow_references → select_and_verify_spans → assess_evidence → decide → reformulate → retrieve → follow_references → select_and_verify_spans → assess_evidence → decide → finish_claim → finalize | Completed, SUPPORTED, one retry, 14 nodes, six tool invocations, five mock calls |
| Review | 2026-11-18 11:28:10.390631 | decompose → retrieve → follow_references → select_and_verify_spans → assess_evidence → decide → mark_review → finish_claim → finalize | Completed, NEEDS_REVIEW, zero retries, nine nodes, six tool invocations, three mock calls |

Direct/review runs returned Article 11(1) at **[30, 193)** and Article 9's heading
at **[78, 100)**. The second citation followed two audited reference occurrences,
`a38e7bfaa12d24e5807409b681dc80b9b869a2f94f72fe2bac9fab11198dcdc2`
and `021fe349a2cf582848f04d94be41d1b8c41b4b36f568c636c612143875a8373f`,
with separate containment moves retained in its full path. The retry run used
an empty first selection, then the query `Article 11(1) technical documentation`
and the Article 11(1) span. The uncertain scripted assessment entered mark_review.
The container direct scenario returned the same two citations and usage counts.

Full local reports, including event timestamps, statuses, source hashes and
paths, are available in the ignored `artifacts/g5-direct.json`,
`artifacts/g5-retry.json`, `artifacts/g5-review.json` and
`artifacts/g5-container.json`. The committed scenario fixtures and commands
above reproduce them with fresh timestamps.

Known limits include verbatim decomposition, bounded selection windows,
uncalibrated model judgments and the existing subset/reference coverage.
The HTTP submission workflow and persistent results/reviews still await their
approved integration goals. G0 provider-account checks remain open.
Final persistence verification on 19 November matched all seven complete-row
fingerprints and counts to the G4 baseline documented in
[G4 verification](g4-verification.md). The database retains one document, 347
sections, 347 section vectors, 375 chunks, one embedding profile, 124 resolved
references and 57 diagnostics at migration `0002_corpus_storage`. The frozen
source, model pin, ingestion and retrieval files have no changes from G4.

The G5 completion gate concerns offline orchestration. Separate approval is
required to begin G6 or G7.
