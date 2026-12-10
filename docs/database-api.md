# Database and API contracts

Alembic head: `0004_workflow_runs`. PostgreSQL 17 / pgvector 0.8.2. No migration
is added by final integration: existing normalized source and run tables suffice.

| Entity | Invariant |
|---|---|
| documents | One pinned original English OJ edition; raw hash/source provenance |
| sections | 347 stable IDs, immutable original text, hierarchy, root offsets, FTS |
| section_references | 124 candidates; only exact twelve audited occurrences traverse |
| reference_diagnostics | 57 unresolved/external diagnostics, never trusted edges |
| embedding_profiles | One pinned CPU FastEmbed profile, 384 dimensions |
| section_embeddings / embedding_chunks | 347 section means / 375 lossless original-text chunks |
| runs | Immutable input/source/model identity; running → completed/failed; timings/events |
| atomic_results | 1–5 source-mapped claims, machine verdict, retry count, evidence assessment/audit |
| evidence_spans | Original section quote and offsets, G4 proof, retrieval/path/role metadata |
| review_decisions | Append-only override/note, original machine verdict preserved |

Private session financial journals are exclusive fsynced files, not corpus rows.
They record budget admissions/outcomes but never rejected raw output or credentials.
The four verdicts are SUPPORTED, CONTRADICTED, INSUFFICIENT_EVIDENCE, NEEDS_REVIEW.

| Route | Behavior |
|---|---|
| GET /api/v1/health | Liveness only |
| GET /api/v1/ready | Corpus/cache/DB checks and configured mode admission |
| GET /api/v1/mode | Safe active inference/model/transport/bounds metadata |
| POST /api/v1/verify | Validated text ≤1,500 code points, request UUID, explicit mode; mock 200 or hosted running 202 |
| GET /api/v1/runs/{id} | Saved state; exact G4 and audited path revalidation on read; no dispatch |
| GET /api/v1/runs/{id}/evidence | Verified spans only |
| GET /api/v1/runs/{id}/accounting | Sanitized new-session call/usage/reservation records |
| POST /api/v1/results/{id}/reviews | Local-enabled append-only verdict/note ≤1,000 chars; origin restricted |
| GET /api/v1/presentation/art11 | Fixed authentic historical result; read-only, no execution grant |

Use `contracts/openapi.json` and generated `frontend/src/lib/api.generated.ts`.
Errors use stable, content-free envelopes. Do not expose raw exception messages.
Hosted admission requires local explicit owner policy and mode matching; browser
origins are restricted. This is not a public paid inference service.

Offsets use Python Unicode code points, [start,end). JavaScript renders returned
original quotations and validates code-point length; it must not reslice UTF-16
strings. G4 proves quotation integrity, not legal correctness of the assessment.
Full provenance remains stored even when duplicate evidence windows and redundant
prompt metadata are losslessly packed for the hosted model.
