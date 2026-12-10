# G6 API and frontend verification

Date of implementation and verification is 21 November 2026. The dedicated branch
is `goal/g6-api-frontend`, created from clean G5 commit
`8aed6534b7566739f499e1a63a98095bf4c2cde2`. The owner approved temporarily
disabling Foundation checks for the normal G5 push. The push succeeded, its remote
SHA matched, and the workflow's previous active state was restored.

## Scope and offline behavior

G6 supplies a Next.js submission/results/review workspace and FastAPI's mock
workflow adapter. It uses real PostgreSQL source text and persists runs and
reviews. Replacing the adapter with the LangGraph workflow remains G7.

The input is limited to 1,500 Unicode code points and five nonempty lines, one
atomic claim per line. The three exact example statements in `api.service.EXAMPLES`
have scripted supported, contradicted and review outcomes. All other statements
receive the insufficient-evidence fixture outcome. That outcome describes the
adapter's available fixtures. It establishes no legal conclusion or retrieval
coverage. The page labels this behavior before submission and on saved results.
Every run uses model ID `offline-g6-fixture`.

Source-backed examples use Article 11(1), offsets [30,193), from the pinned
original English Official Journal edition. G4 verifies the span on write and
serializes it again on every read. A quotation mismatch fails the response
without returning the rejected text. Evidence is marked as context and uses
`retrieval_method=fixture`, avoiding an invented retrieval history. The UI also
supports the existing typed reference path contract for later integration.

## API and persistence

| Endpoint | Behavior |
|---|---|
| POST /api/v1/verify | Validate the input, create a transactional offline run with ordered atomic results and verified evidence, then return its saved representation |
| GET /api/v1/runs/{run_id} | Load the run, recheck source edition/hash and every citation, return review history and latest review |
| GET /api/v1/runs/{run_id}/evidence | Return the same checked evidence independently |
| POST /api/v1/results/{result_id}/reviews | Append a validated reviewer verdict and note of at most 1,000 characters, preserving the original suggestion |
| GET /api/v1/health | Existing process liveness |
| GET /api/v1/ready | Database connection and run-table availability probe |

Alembic `0003_runs_reviews` adds four relational tables with run/result/section
foreign keys and an ordered review sequence. Original suggestions, saved proof
records and reviewer decisions have immutable-row triggers. Updates/deletes are
rejected. Evidence stores the complete G4 proof as versioned citation metadata.
Run and result fields remain relational. Review writes copy the stored original
verdict, rather than accepting it from the client. Queries use bound parameters.
Multiple reviews append independently and are returned in sequence order.

Provider calls remain disabled. Review mutations default to disabled through
`LOCAL_REVIEW_ENABLED=false`. The local loopback-bound Compose demo explicitly
enables them. Browser write requests must have an approved localhost origin.
Remote deployments must leave review writes disabled. This is a single-reviewer
local demonstration with no user accounts. It supplies no remote authentication.

The browser sends same-origin requests to a bounded Next.js proxy. The upstream
is server-side `BACKEND_URL`, supplied as `http://backend:8000` in Compose and
defaulting to host loopback for development. No CORS wildcard or credential is
exposed to the client. The proxy restricts routes and request size, bounds upstream
waits to 20 seconds and disables caching. The client bounds waits to 25 seconds
and validates result/claim/evidence shapes before display. Unknown IDs, invalid
input, unavailable services and malformed responses produce controlled messages.
FastAPI's exception envelope excludes private exception messages and input text.

## Frontend

The responsive workspace has a labelled claim field, character count, examples,
loading and error messages, an empty state and saved-run loading. Each atomic
claim gets an individual verdict badge, explanation and evidence panel. Source
quotations occupy a separate blockquote with the official link immediately below.
Edition, section offsets and retrieval method are available under citation details.
A source is one click from the result. Citation copy is supported.

Reviewer controls preserve the original verdict, append a decision and note,
display save status and list history. Refreshing the saved result retains review
history. Labels, native form controls, visible focus rings, live status/alert
regions and a mobile single-column breakpoint support keyboard and small-screen
use. All text uses React escaping. The prior synthetic preview component and
its source-rejection regression test remain available.

The API schema adds optional review_history and a fixture retrieval-method value.
OpenAPI and generated TypeScript were updated together.

## Actual verification

The first complete backend run passed **221 tests**, including two new G6
database tests with multiple assertions covering real HTTP submission, all four
outcomes, original source slices, retrieval, saved review history, new service
instances, mutation rejection, invalid input, unknown IDs, origin rejection,
disabled writes and altered citation rejection.

The offline suite passed **183 tests**, with 38 database/model opt-ins skipped.
Ruff lint/format, OpenAPI consistency, frozen snapshot validation, ESLint and
TypeScript passed. The new React server-render test covers all four badges,
empty results, labelled controls and seven malformed response cases.
Loading and error render states and five client failures (404, 500, 503,
connection failure and timeout) are also exercised without live network access.
The existing G4 renderer still accepts its exact synthetic source slice and suppresses all
11 altered variants.

Actual browser checks observed empty, loading, failure and success states,
four simultaneous atomic results, exact Article 11(1) quotation, an official
section link and a successful review save/reload. Browser-created example run
`5a81767d-731a-4b99-85e9-457a128af335` retains a note beginning
`G6 browser smoke review.` and its original NEEDS_REVIEW suggestion.
At a 390-by-844 viewport, measured document width was 375 pixels. The temporary
viewport override was reset afterward. Mobile checks were a development smoke
inspection. A complete assistive-technology audit remains future hardening.

The first browser submission failed because the proxy compared the external
origin to Docker's internal origin. A direct request without Origin succeeded
while the localhost Origin request returned 403, isolating the defect. The proxy
now validates explicit loopback origins. Browser resubmission and review passed.
Initial Ruff line-length and fixture-import findings were corrected. All actual
failures are recorded here without inventing success for the initial attempts.

Docker production frontend/backend builds, migration and service startup passed.
The final database revision is `0003_runs_reviews`. All seven complete-row
fingerprints of the frozen corpus tables still match the G5 baseline, including
the vector values. Counts remain one document, 347 sections, one model profile,
347 section embeddings, 375 chunks, 124 resolved references (12 inspected and
112 unreviewed), and 57 diagnostics. The fingerprint values and method are
recorded in [G4 verification](g4-verification.md). Only the additive migration
version and new run/review tables differ.

## Reproduction and remaining limits

```powershell
docker compose up -d --build --wait
.\backend\.venv\Scripts\python.exe scripts/verify.py
.\backend\.venv\Scripts\python.exe scripts/docker_smoke.py
# Open http://localhost:3000, select Try all four outcomes and submit.
# Open a reviewer panel, save a note, then load the saved result again.
Set-Location backend
.\.venv\Scripts\python.exe -m pytest --run-db --run-model
```

For host development, start the API from backend/, set
`LOCAL_REVIEW_ENABLED=true` only for the intended local demo, and run
`npm --prefix frontend run dev`. The existing G2 database/cache setup remains
a prerequisite. The submission adapter needs the database/source pin, and does
not load or regenerate embeddings. Current readiness checks table availability;
individual evidence reads perform the stronger source checks.

Model judgments are scripted, input splitting is line-based and demo evidence
covers one provision. The UI can represent reference paths but the mock adapter
emits direct fixture provenance. G7 will connect the real bounded LangGraph tool
workflow and exercise broader integrated scenarios. G8 owns final evaluation.
No real-model accuracy is claimed. The next phase requires separate approval.
