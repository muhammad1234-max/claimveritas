# Current provider reconciliation — 5 December 2026

The provider engineering gate is closed by the approved OpenAI integration, owner-confirmed account limits and actual authenticated hosted executions. Admission-v3 completed 64 HTTP-200 requests with validated usage. Durable budgets, source bindings and scoped grants were verified. All scopes are closed and mock mode restored. Initial zero-spend statements below belong to the historical G0 checkpoint. Independent-machine reproduction remains a separate final delivery requirement.

## Original G0 verification history

# G0 verification record

Current status on **2026-11-16**: **Docker operational gate PASS**. G0 overall is
still PARTIAL because provider account/rate-limit/retention checks and durable usage
accounting have not been verified or authorized for live use. Earlier dates/results
below are historical; the current Docker evidence is appended at the end.

Date: **2026-11-08**, Asia/Karachi. Decision: **PARTIAL**, not DONE.

## Verified behavior

| Check / command | Observed result |
|---|---|
| Workspace, full `plan.md` and supplied proposal | Initially roadmap only; proposal subsequently supplied, fully read and reconciled |
| `git init -b goal/g0-foundation` | Local repository/branch created; existing roadmap preserved |
| `uv lock --project backend` / frozen sync with dev extra | 79-package cross-platform lock resolved; 76 packages installed on Python 3.11.9 |
| `uv sync --project backend --extra dev --frozen --offline` | Existing installation checked successfully from lock/cache; no model download |
| `npm ci --offline --no-fund --audit=false` in frontend | Clean lockfile install succeeded; 393 packages added on Node 24.22.0 |
| `backend/.venv/Scripts/python.exe scripts/verify.py` | Backend Ruff lint/format, **34 pytest tests**, OpenAPI drift, frontend ESLint/TypeScript all passed |
| FastEmbed `TextEmbedding.list_supported_models()` | Installed 0.9.1 confirms `BAAI/bge-small-en-v1.5`, 384 dimensions, published 0.067 GB, `model_optimized.onnx`; metadata only |
| `npm --prefix frontend run build` | Next.js 16.4.5 production build passed; static `/` generated |
| `backend/.venv/Scripts/python.exe scripts/smoke.py` | Real HTTP health and production HTML passed: four verdicts, exact synthetic quote, empty evidence, review flag/note; servers stopped |
| `python -m alembic upgrade head --sql` from backend | Offline SQL generated with version table and vector extension; **not executed on DB** |
| PyYAML static Compose checks | YAML parsed, expected services and loopback ports checked; **not Compose CLI validation** |
| Docker Hub public tag metadata | `pgvector/pgvector:0.8.2-pg17` exists for amd64/arm64; manifest digest pinned in Compose; **no image pulled or run** |
| Final npm install/audit | **0 reported vulnerabilities** after targeted dependency fix |

Tests check synthetic quotes against `contracts/fixtures/synthetic_source.json`.
This establishes fixture consistency only. G4 is not implemented and no real corpus
quote-integrity or verdict-performance metric has been measured.

Tests need no database/provider. Schema/budget tests prohibit sockets. ASGI tests
use in-memory HTTP and allow only asyncio's loopback pipe, with an explicit test
that external connections are blocked. The Windows sandbox hangs even that pipe;
the passing run used normal local permissions with test-side restrictions intact.

## Failures encountered and resolved

- Registries were unreachable inside the sandbox. Public package installation
  succeeded with approved network access; no paid API was used.
- Initial lint found import order, line-length and explicit `zip(strict=...)` issues.
  Later consolidated checks exposed a script import and inconsistent formatting.
  These were fixed; root `ruff.toml` shares the backend configuration.
- First pytest run: **4 failed, 28 passed**; socket blocking prevented Windows
  asyncio initialization. A retry hung at the sandbox's loopback `accept` and was
  interrupted. Final restrictions allow only loopback, and **34 tests passed**
  outside that OS restriction, including an external-network-blocking check.
  The final suite includes the offline mock model client's structured-output
  validation/rejection test. A trailing blank line in that addition failed the
  formatter once, was normalized, and the final check passed.
- First Next build failed to resolve the shared fixture outside frontend. Explicit
  repository roots fixed it; final production build and HTTP render passed.
- Initial npm audit: **10 moderate findings** from minimatch 10. Override only
  `minimatch@^10` to **11.0.1**, preserving older majors required elsewhere. ESLint
  **9.39.5** matches Next's plugins (10.x produced peer conflicts). npm reports
  ESLint 9 EOL: a development-tool limitation to revisit when the plugins support
  a maintained major. Final audit reports zero findings; lint/build pass.
- Offline uv inside the sandbox could not persist interpreter-cache metadata.
  The frozen offline check succeeded with ordinary cache access.

## Historical open gates and handoff from the initial checkpoint

1. **Docker unavailable:** no `docker` on PATH or standard Docker installation.
   No system software installed. Run README Compose config/start/migration/health
   checks after Docker Desktop is available. Container builds, DB health and actual
   migration execution remain unverified. CI is configured, not remotely run.
2. **Provider account checks pending:** user selected OpenAI `gpt-6.1-sol`; official
   docs confirm model/structured outputs. Actual entitlement, billing, RPM/TPM and
   retention settings are unverified. Paid use remains unauthorized; durable
   project usage logging and a live transport remain future implementation work.
3. **Source pinning:** original English OJ edition approved. Exact bytes, SHA-256 and
   selected section coverage await G1; no ingestion started in this session.
4. **Team review:** schemas/fixtures ready for handoff. No remote repository/issues
   or independent teammate setup run exists. No Git author identity is configured;
   files remain uncommitted on `goal/g0-foundation` rather than inventing an identity.

Reviewed proposal SHA-256 (**not the corpus checksum**):
`b5ae790ac470df40a381101e58fcfe9c393fc8264c1ef118371870a75dbd67b0`.

Actual ClaimVeritas API/hosting spend: **$0.00**; model calls: **0**.
Version-control checkpoint, 2026-11-11: author configured locally as Sabeeh using
the user-supplied email. Reviewed all 57 candidate files (including proposal XML);
no real credential patterns or unwanted build/cache artifacts found. Documented
demo credentials and synthetic test strings are intentional. Lockfiles and generated
API contracts are required reproducibility artifacts. Consolidated checks rerun:
34 tests, lint/format, contract drift and frontend lint/typecheck passed. The initial
missing-identity note above is historical; it is resolved for the requested commit.
Stop for G0 review. G1 requires explicit approval and outstanding foundation
sign-off checks; G1–G9 are not marked started or done.

## Docker operational verification on 2026-11-16

Re-read Dockerfiles, Compose, environment template and README. No existing project
containers/volumes were present at the start. Created ignored local `.env` from the
existing placeholder template without overwriting another file. Resolved secrets
were not printed. `.env` and build/startup logs remain ignored by Git.

| Check | Actual result |
|---|---|
| Docker client / Linux Engine | 29.9.3 / 29.9.3, reachable |
| Compose | v5.7.0 |
| `docker compose config --quiet` | Passed; published DB/API/frontend ports all bind 127.0.0.1 |
| `docker compose --progress plain build` | Backend, migration and frontend images built; frozen uv/npm dependency installs succeeded |
| Frontend container production build | Next.js 16.4.5 compiled/prerendered successfully; npm install reported zero audit findings |
| `docker compose up --build --detach --wait --wait-timeout 180` | Passed; DB/API healthy, frontend running, migrate exited 0 |
| PostgreSQL | 17.10 (Debian 17.10-1.pgdg12+1) |
| pgvector extension | 0.8.2 available in the development database |
| Alembic `current` / `heads` | `0001_vector_extension (head)` |
| Explicit `alembic upgrade head` rerun | Succeeded; revision/schema unchanged |
| Public tables | Exactly `alembic_version`, one migration revision; no G2 corpus tables |
| Vector indexes | 0; no corpus vectors or embedding columns created |
| Host TCP and backend-container DB connectivity | Both passed `SELECT 1` |
| FastAPI HTTP | `/api/v1/health` returned 200 with `{"status":"ok","stage":"G0"}` |
| Frontend HTTP/render | Port 3000 accessible; all four fixture verdicts, synthetic quote, empty evidence and review note present |
| DB restart/persistence | Restarted DB without removing volumes; same `claimveritas_postgres_data` volume, extension and revision survived; smoke passed again |
| Final build/start and smoke after source-safety corrections | Passed; no Dockerfile or Compose fix was required |
| Runtime versions | Python 3.11.18, frontend Node v24.22.3 |
| Model safety | Live calls disabled with zero call/token budget; known embedding/Hugging Face cache directories absent |

Reusable **read-only** check: `backend/.venv/Scripts/python.exe scripts/docker_smoke.py`.
It validates the already-running G0 database schema, actual backend DB access,
disabled model settings, HTTP health and the existing frontend render smoke. It
does not start/stop services, run migrations, create corpus tables, or alter volumes.
Use `backend/.venv/bin/python` on Linux/macOS. Normal Windows loopback/Docker access
is required; the restricted execution sandbox can block those operations.

Final automated regression: **54 tests passed**, Ruff lint/format, frontend lint/
typecheck, OpenAPI consistency and updated pinned-artifact validation. G1 readiness
corrections and the five added reference checks are detailed in `docs/g1-verification.md`.
The first cache-inspection attempt as the non-root application user could not stat
root's cache directory; a read-only inspection as container root confirmed absence.
This was an inspection-permission issue, not a service/build failure.

No database volumes were removed, no destructive cleanup was run, and no G2
schema/index/import was implemented. Services are left running locally for review.
DB/API Docker health and frontend HTTP were checked separately: API liveness alone
does not prove DB/corpus readiness. No embedding weights or OpenAI calls occurred;
actual project API/hosting spend remains **$0.00**.
