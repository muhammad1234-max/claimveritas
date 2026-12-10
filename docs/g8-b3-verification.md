# G8-B3 offline Groq workflow integration preparation

29 November 2026. **No hosted calls, new live allocation, benchmark, push/CI or G9.**
G8 remains PARTIAL; human benchmark annotation and real workflow accuracy are open.

## Preserved third-trial checkpoint

Rechecked the consumed third guard, original successful HTTP 200 result,
schema/Pydantic/input mapping and one recorded request. Historical actual usage
remains 221 input / 218 completion / 439 total tokens, latency 1,031 ms.
Before further edits, **223 relevant provider/quotation/budget cases passed
(29.39 s)** and scoped credential checks passed. Committed the verified third-trial
implementation and reports locally as `3683c362af85ce77dcdbd6e68e5befb8829cf519`.
README/tmp remain excluded; all eight historical trial artifacts are hash-protected.

## Implementation

`PreparedGroqModel` implements the existing ModelClient interface at low effort
for fixed `openai/gpt-oss-120b`. It supports the original Decomposition,
Selection, Assessment and Reformulation Pydantic schemas. No model schema, source,
embedding, G3 algorithm, G4 verifier, graph route or reference policy was replaced.
Its settings discard both hosted keys and reject live configuration, another
provider or alternative model instead of falling back.

`OfflineGroqHTTPS` supplies in-memory connections to the **production** HTTPS
serializer/parser. The scripted callback receives JSON bytes only, never a key or
headers. Each exchange gets a fresh single-use sender, under a shared serial lock,
six-call cap and the existing client budget/failure blocking. Strict=true,
low/1,024, 15-second HTTP and response/error parsing bounds remain enforced.
No real HTTP connection factory is available through this adapter. Historical
trial senders still default to 4,096 request bytes. An explicit bounded option,
up to 32,768 bytes, permits the offline workflow's 28,160-byte request cap.

The graph adds safe provider telemetry only for this trusted prepared adapter.
Validated closed audit contracts constrain operation/model/mode/status/usage/error
metadata and reject arbitrary text. G7 persistence saves the audit in existing
workflow_metadata JSON, without a migration or public-contract change. Writes
and reads revalidate audits; existing G4 and retrieval provenance checks are still
mandatory. UI/API results stay clearly mock-labelled. No raw prompts, headers,
source windows, private credentials, hidden reasoning or raw errors enter audits.
Per-request values in these audits are **fixture usage**, never actual hosted usage.

## Verified compatibility issue and correction

The first actual-corpus API case reached NEEDS_REVIEW because the Selection
request required **33,919** input allocation units. Repeated legal-reference path
metadata expanded a 30,989-byte prompt beyond the configured provider ceiling.
The adapter now explicitly removes repeated Selection window paths and retains
only origin/hop-depth from Assessment retrieval metadata. It preserves every
offered legal-text character, quote, offset, ID and citation field. Full paths,
scores/ranks and source provenance remain in the unchanged graph/API evidence.

The direct container fixture then used input bounds **1,753 / 24,657 / 4,669**
for Decomposition/Selection/Assessment, all under 28,672. No text truncation, corpus
change, weak validation, schema simplification or model switch was used. G5's
separate original-context graph budget still applies before this provider policy.

The proposed live test, caps, four-operation accounting, quota checks, deadline,
partial-run recovery and missing durable/hosted-mode admission gates are specified
in [the controlled trial design](g8-b3-live-trial-plan.md). No grant or dispatch
authorization was created. A single successful decomposition is not evidence of
real-model assessment accuracy or a reason to run the unlabelled benchmark.

## Tests and operational evidence

Initial new unit suite: two failures because test fixtures supplied non-JSON
prompts to a scripted server expecting the graph envelope. Fixed those fixtures;
32 cases passed, then 33 passed after a source-preservation policy case was added.
The actual-corpus input overflow above was a verified integration defect and was
corrected explicitly. Evidence-route assertions initially named nonexistent
result endpoints; corrected to the existing `/api/v1/runs/{run_id}/evidence`.
No production endpoint was added for that test error.

An initial broad run showed a failure and was interrupted before a full report;
the exact failure details were not captured. The targeted fake-provider failure
case subsequently passed (23.86 s). The final complete run uses immediate failure
reporting so any recurrence is retained. These aborted/failed runs are not counted
as passing acceptance checks. Formatting findings were corrected before sign-off.

The next stop-at-first run retained a concrete failure: the adversarial test tried
to UPDATE immutable atomic results, and the database correctly rejected it. No
trigger was disabled and no existing row was rewritten. The corrected test first
asserts that UPDATE rejection, then injects corrupt metadata into the application
read validator without changing stored data. All **four** prepared API/database
cases subsequently passed (**75.06 s**), including forged output rejection before
atomic-result persistence. The corrected complete regression is run only after
these focused checks pass. These were test setup issues, not reasons to loosen
database immutability or quotation validation.

Docker backend/frontend images built successfully and Compose reached healthy
state with no volume deletion. Added `tmp/` to `.dockerignore` so unrelated local
browser/generated files are not sent to the build context; their contents remain
untouched. PostgreSQL 17.10, pgvector 0.8.2 and migration 0004 passed smoke checks.
Inventory remains 347 sections/embeddings, 375 384-dimensional chunks, 12 trusted,
112 unreviewed and 57 diagnostic occurrences, with no approximate vector index.
Backend live calls and model budget remain disabled in Compose. FastAPI health
and Next.js labelled form/disclaimer/accessibility-oriented render checks passed.

The production-container offline probe completed with 3 fake HTTPS requests,
real cached CPU retrieval, audited references, G4 and exact original text. It
returned scripted SUPPORTED in 5.515 s. Verified evidence included ART_11
offsets [171,339) and ART_11_P2 [25,374). This is a workflow observation, not a
latency benchmark or live-model/legal accuracy measurement. Main application
factory remains the original offline model; the prepared adapter is injected only
by trusted offline tests/probes.

Ruff lint/format (104 Python files), frozen snapshot, OpenAPI, ESLint, TypeScript
and both frontend render scripts passed. Original HTTP/frontend types need no
change for the offline metadata addition. Full regression and final fingerprint/
credential checks are recorded below only once complete.

## Final sign-off

**G8-B3 offline preparation verified.** Final complete backend regression:
**479 passed, no skips, in 781.51 s (13:01)** with local DB/cached-model opt-ins.
This includes all 37 new cases (33 unit, four prepared API/database), original
G1–G8 regressions and the fresh-schema CPU ingestion check. Source/model caches
were reused; no embedding weights were downloaded or production vectors rewritten.
The earlier failures and interruptions above remain part of the record.

All seven complete-row database fingerprints match before/after; migration remains
`0004_workflow_runs`. Counts remain one document, 347 sections/section embeddings,
375 chunks, one embedding profile, 124 reference rows and 57 diagnostics. All eight
historical trial allocation/guard/result hashes and unrelated README match. Main
live flag remains false. Scoped credential scan across 17 files found no local
key or matching credential signatures. No README/tmp data is staged or modified.

Ruff/source/OpenAPI/frontend checks and Docker build/start/migration/health/source
inventory/frontend smoke passed as recorded above. G3/G4, model-output schemas,
database migrations, frozen data, frontend/API types and dependency locks have no
diff. New audit data uses existing metadata JSON; no schema migration is needed.

No hosted request or new live allocation was made in G8-B3. No benchmark, paid
service/account upgrade, push/CI or G9 work occurred. The proposed six-request
Article 11 experiment is reviewable but not dispatch-ready: its durable journal,
one-shot hosted admission/labels and current account-quota checks are explicit
preflight requirements, not claimed implementations. Save verified work locally
and stop for separate owner authorization; G8 as a whole remains PARTIAL.
