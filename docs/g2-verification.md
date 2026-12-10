# G2 PostgreSQL storage and CPU embeddings

Date: **16 November 2026**. Base: verified G1 `d6f2dfb87894817f7fc2ef26d24136f5000188c1`.
Development branch: **goal/g2-storage-ingestion**. Local work only; no merge or push.
Status: **DONE — all G2 acceptance checks verified locally**.

## Scope and unchanged source

Reviewed the roadmap, original proposal, corpus contract, G1 verification and readiness
review. G2 implements storage/index preparation only. No retrieval API, RRF, traversal,
LangGraph workflow, hosted model client or G3 behavior is added. Existing API contracts
and the synthetic preview remain unchanged.

The exact verified G1 snapshot is validated before every database command: official
English original OJ Regulation (EU) 2024/1689, CELEX `32024R1689`, published 12 July 2024.
Its 1,262,391 raw bytes have SHA-256
`8f0b656302f9864cc87e040c371f209a9d65ae1a6cecc25ca5eb737e872d721a`.
The frozen manifest, raw source, parsed files and inspection audit are unchanged.
The new `data/embedding_model.json` is a separate, versioned model pin.

There are **347 sections / 20 roots**, **124 resolved occurrences** (12 inspected,
112 unreviewed), and **57 diagnostics** (46 outside subset, 11 external instrument).
The 12 inspections remain Codex source inspections, not independent human legal review.

## Schema and invariants

Alembic chain: `0001_vector_extension` → **`0002_corpus_storage`**.
No runs, evidence, results or reviews tables are introduced early.

| Table / view | Purpose and constraints |
|---|---|
| `documents` | Version ID, CELEX, edition/date/language, official URL, acquisition timestamp, raw/manifest hashes, parser/extractor versions and complete original manifest JSONB; unique edition identity |
| `sections` | Stable G1 ID and canonical label, document FK, same-document parent/root FKs, source order, exact original text/SHA-256, codepoint root offsets, official anchor/locator and parser metadata |
| `section_references` | Resolved occurrences only; real source/target FKs, original mention/offsets, extraction method, verified/unreviewed classification and inspection metadata |
| `reference_diagnostics` | Unresolved original mention/offsets/reason; source FK, verified constrained false, **no target column** |
| `embedding_profiles` | SHA-256 of canonical full model/config pin; model ID/revision, FastEmbed version, dimensions=384 and original pin JSONB |
| `section_embeddings` | One vector(384) per stable section, profile FK, source-text hash FK and chunk count |
| `embedding_chunks` | `(section_id, ordinal)` PK, profile/source FKs, original contiguous offsets/SHA-256, token count 1–480 and vector(384) |
| `verified_section_references` | Filtered view of only verified/classification=verified rows; check option; a metadata boundary, not an executable graph |

The source hash is checked by PostgreSQL SHA-256 over UTF-8 text. Deferred constraints
check exact root substring, root identity and parent containment after all sections
are inserted. Mention and embedding chunk triggers validate original source spans.
All seven corpus tables reject UPDATE/DELETE. Re-ingestion compares existing values;
`ON CONFLICT DO NOTHING` never masks a changed row or promotes reference status.
Database ownership is not a hostile-user security boundary: an administrator can
alter triggers/schema. G3 must consume the trusted view and keep its own bounded
traversal checks; arbitrary rows are not automatically trusted legal evidence.

English generated `tsvector` plus `ix_sections_search` GIN supports lexical storage
probes. B-tree indexes cover IDs, document order/labels, parent/root and source
references. Cosine distance uses pgvector `<=>` with exact scans over this small
corpus. No HNSW/IVFFLAT index or hybrid retrieval implementation is justified yet.

Populated downgrade deliberately refuses to drop corpus records. Empty migration
round-trips are tested in disposable schemas. The pgvector extension is never removed
by a downgrade. A pre-G2 custom-format backup is kept locally at
`artifacts/g2-before-schema.dump` (2,230 bytes); it is ignored by Git.

## Pinned local encoder

| Setting | Value |
|---|---|
| FastEmbed / model | `0.9.1` / `BAAI/bge-small-en-v1.5` |
| Runtime | CPUExecutionProvider only, two ONNX threads, batch 16, no parallel worker processes |
| Registry artifact | `Qdrant/bge-small-en-v1.5-onnx-Q` (quantized ONNX) |
| Immutable revision | `aa8f8b060edb00e03bfdd08813a2949946c8ba55` |
| Dimensions | 384, finite, L2-normalized |
| Tokenizers / ONNX Runtime | `0.23.3` / `1.31.1` |
| Download | 7 files, **67,411,943 bytes**, per-file sizes/SHA-256 in the tracked pin |
| Weight SHA-256 | `51f1bd0addd6e859e42c2c8021a5e5461385bb676a649f4b269aa445449f2431` |
| Cache | `.cache/fastembed/<revision>/`, ignored by Git and Docker build context |
| Profile fingerprint | `2cee0a83570de4ec92ef7e75ee234b062085fce761463c112c9d111c38e38dac` |
| Chunk / aggregation | `token-offset-v1`, 480 content tokens; `normalized-token-weighted-mean-v1` |

The explicit `prepare-model` command downloads the public revision and verifies
every byte before atomic file placement. Inference validates all seven cached files
and dependency versions, uses `specific_model_path` with `local_files_only=True`,
and fails on missing/corrupt files. It never silently downloads replacements.
ONNX telemetry is disabled. Compose sets Hugging Face offline/telemetry flags.
The model repository declares MIT licensing; the tracked model pin records that license.

Long roots cannot be embedded by silently truncating to the encoder window. The
original source is partitioned contiguously at tokenizer offsets, preferably at
nearby whitespace boundaries; raw text is never normalized. All original codepoints,
including trailing whitespace, are retained. The real tokenizer yields **375 chunks
for 347 sections**, maximum **479 content tokens** (headroom for special tokens).
Identical chunk texts are encoded once per run. Chunk vectors and normalized
token-weighted section means are both stored. This preserves source-defined sections
and their hierarchy for subsequent exact-span verification and G3 deduplication.
No model-generated source wording or source IDs are introduced.

Only `tokenizers` became a direct dependency; its already locked transitive version
is unchanged. Frozen resolution still contains 79 packages, with 76 installed in
the Windows development environment; no framework or external vector service was added.

## Import and recovery behavior

1. Validate frozen G1 bytes, artifact hashes, expected stable IDs and inspection audit.
2. If the complete pinned corpus already exists, compare every source/reference row,
   model profile, chunk coverage, hashes, vector dimensions/norms and aggregation.
   A complete rerun loads no encoder and inserts zero rows.
3. Otherwise validate the model cache and compute the entire embedding bundle on CPU
   before opening the write transaction. Encoding failure cannot leave partial rows.
4. Acquire a per-document PostgreSQL transaction advisory lock, insert all seven
   inventories, compare exact stored values, force deferred constraints and recheck.
   Any failure rolls the entire import back; unrelated records are untouched.

`--recompute` explicitly regenerates and compares vectors (float32 tolerance 1e-5),
and refuses replacement on mismatch. No command deletes or rewrites source/vector
rows. `reindex` rebuilds only the English GIN index after full integrity validation;
it is not a corpus reset. Different profiles cannot silently mix within a section.
An intentional edition/model policy change requires a separately reviewed version
and migration strategy; multi-model history and automatic repair are outside G2.

## Reproduction commands

PowerShell from the repository root, with dependencies installed from lockfiles:

```powershell
docker compose config --quiet
docker compose up --build --wait
# Initial download only; no hosted API or paid service:
.\backend\.venv\Scripts\python.exe scripts/corpus_db.py prepare-model
.\backend\.venv\Scripts\python.exe scripts/ingest.py --check
.\backend\.venv\Scripts\python.exe -m alembic -c backend/alembic.ini upgrade head
.\backend\.venv\Scripts\python.exe scripts/corpus_db.py ingest
.\backend\.venv\Scripts\python.exe scripts/corpus_db.py ingest
.\backend\.venv\Scripts\python.exe scripts/corpus_db.py check
.\backend\.venv\Scripts\python.exe scripts/corpus_db.py inspect
.\backend\.venv\Scripts\python.exe scripts/corpus_db.py diagnose
.\backend\.venv\Scripts\python.exe scripts/corpus_db.py reindex
.\backend\.venv\Scripts\python.exe scripts/docker_smoke.py
.\backend\.venv\Scripts\python.exe scripts/verify.py
Set-Location backend
.\.venv\Scripts\python.exe -m pytest tests/integration --run-db --run-model
```

The DB command uses the root `.env`; IPv4 `127.0.0.1` matches the Compose loopback
binding. Connections have a five-second timeout; errors do not print URLs or SQL
parameters. Containers use `db` instead and keep source/model mounts read-only:
`docker compose exec backend python scripts/corpus_db.py check` works without
copying secrets or weights into an image. Initial model preparation is done on the
host before inference inside the read-only container cache.

Normal `pytest` blocks sockets and skips explicit DB/model opt-ins. Database tests
create random `cv_g2_test_<uuid>` schemas, with a distinct synthetic encoder profile,
and clean up **only those schemas**. They never reset the public schema/volume.
The cached-model test runs real CPU inference with all sockets blocked. PostgreSQL
and full import checks are separately exercised against the development container.

## Verified results

| Check | Actual result |
|---|---|
| Default regression gate `scripts/verify.py` | PASS: Ruff lint/format (37 Python files), **67 tests passed / 18 explicit opt-ins skipped**, OpenAPI consistency, frozen source validation, frontend ESLint and TypeScript `tsc --noEmit` |
| Full backend `pytest --run-db --run-model` | **85 passed in 72.61 s**, no skips: 67 regression/unit, 17 PostgreSQL integration, one real cached CPU model test |
| Clean migrations | PASS from baseline in fresh disposable schemas; empty downgrade/upgrade round-trip; pgvector cosine operator checked; populated downgrade rejected |
| Development migration | **`0002_corpus_storage (head)`**, host and rebuilt Compose migration service agree; migration container exited 0 |
| Real CPU import | PASS from empty G2 tables: 1 document, 347 source sections, 124 resolved references, 57 diagnostics, 1 model profile, 347 section vectors, 375 chunk vectors |
| Exact source and provenance | PASS: all stable IDs, raw texts/SHA-256, original order/hierarchy/locators, complete manifest JSON and inspection metadata compared to frozen G1 |
| Dimensions and coverage | PASS: all 722 vectors finite, normalized and 384 dimensions, zero nulls; every source character covered; section means match chunk vectors |
| Rerun | PASS: **zero inserted rows in all seven tables**, encoder not loaded; 2.188 s observed |
| Reference safety | PASS: trusted view exactly 12; 112 unreviewed candidates excluded; 57 targetless diagnostics (46 outside subset / 11 external) remain false; invalid mutation/target/mention/status cases rejected |
| Rollback/immutability | PASS: failed real initial import left all seven tables empty; integration tests verify transaction rollback, changed-profile refusal, source/span/hash checks and unrelated-table preservation |
| Index preparation | PASS: English generated tsvector/GIN; `reindex` preserves complete verified state; no HNSW/IVFFLAT indexes |
| Docker operations | PASS: config, frozen builds, startup/health, backend DB connection, container corpus check, API HTTP and frontend four-verdict fixture render smoke |
| Model runtime | PASS on Windows with all sockets disabled, and Linux container using read-only cache: CPUExecutionProvider, 384 dimensions, squared norm 1.0; dependency versions match pin |
| Restart persistence | PASS: PostgreSQL restart retained `claimveritas_postgres_data`; all seven table counts and SHA-256 fingerprints of complete ordered rows unchanged, followed by full corpus check |
| Source freeze / Git hygiene | PASS: no diff from `d6f2dfb` for manifest/raw/parsed/audit; 89 candidate/tracked files (including proposal XML) checked for high-confidence credential signatures, zero findings; environment, weights, backups, logs and build caches ignored |

The corrected real import took **550.610 seconds** on this machine while other
tests/builds were running. This is an observed preparation duration, not a latency
benchmark or future claim-checking SLA. No costly recomputation was needed for the
successful rerun; the optional full `--recompute` CLI path was not timed end-to-end.
Its compare-on-conflict behavior is exercised by repeated full-bundle DB tests.

### Independent query probes

Both probes bind their SQL values; no LLM writes SQL. Results below are canonical
labels under document `EU_2024_1689_OJ_2024_07_12_EN` (the stored IDs include this
prefix). The diagnostic command took 13.093 seconds including local encoder loading.

- Phrase **“quality management system”**: `ANNEX_VII`, `ART_17`,
  `ANNEX_VII_ITEM_3_1`, `ANNEX_VII_ITEM_3_2`, `ANNEX_VII_ITEM_3_4`.
  Article 17 and Annex VII directly concern quality-management requirements/procedures.
- Semantic **“technical documentation prepared before placing an AI system on the market”**:
  `ANNEX_IV`, `ART_11`, `ART_11_P1`, `ANNEX_IV_ITEM_2`, `ANNEX_IV_ITEM_4`.
  Article 11 and Annex IV directly concern technical documentation.

These plausible storage results pass the G2 sanity gate. They are not RRF, a
cross-reference path, evidence entailment, top-five benchmark accuracy or a legal verdict.
Overlapping roots/children remain visible for the G3 deduplication design.

No persistent volume was deleted, no unrelated public data was overwritten, and
test schemas were removed only by their generated UUID names. The local commit is
the G2 checkpoint on `goal/g2-storage-ingestion`; no remote push/merge was performed.

## Failures encountered and corrected

- Offline lock resolution lacked cached metadata for a Python 3.13 split; public
  package metadata resolution succeeded without changing dependency versions.
- Alembic initially split a Windows workspace path containing spaces, causing
  `ModuleNotFoundError`. `prepend_sys_path = %(here)s` plus `path_separator = os`
  and root-relative `.env` loading fix host/container migration execution.
- Host `localhost` connections took about 130 seconds. A faulthandler trace showed
  psycopg waiting on connect; explicit IPv4 loopback connected in 0.672 seconds.
  Defaults/example/local configuration now match Compose's IPv4 binding; a bounded
  connection timeout prevents this long fallback in subsequent commands.
- The first DB integration run caught an overstrict column identifier regex that
  rejected `raw_sha256`. Corrected it to allow digits after the initial character;
  the full integration suite passes. The already-running initial real import hit
  the same guard after CPU preparation and failed. Inspection confirmed **zero rows
  in all seven tables**, demonstrating rollback; the corrected import was rerun.
- A socket-blocked encoder probe reported a library IPv6 capability warning. Tracing
  identified urllib3's import-time unconnected `socket`/bind probe, not a remote
  model download. Actual local inference succeeds with sockets disabled.
- Early verification commands used an incorrect Python path after changing their
  working directory; those commands did not run. Corrected invocations are used for
  the reported checks. Initial formatting/lint findings were corrected before sign-off.

## Limitations and next gate

- This bounded, overlapping hierarchy is not the whole Act or current consolidated
  law. Missing/outside/external references retain their G1 diagnostic classification.
- Token-weighted means for long sections are an explicit approximation, not an
  evaluation claim. Chunk vectors preserve the detail; retrieval tuning is G3/G8 work.
- CPU/ONNX float32 results can vary slightly across platforms; compare with the stated
  tolerance and reject material differences. No accuracy benchmark is claimed.
- Database owner privileges and local demo credentials are not production access
  control. No public deployment is performed. Backups/weights are local, not Git data.
- Provider-account access/rate limits/retention and durable usage accounting remain
  open G0 items; these do not block local storage. No OpenAI/paid service call occurs.
- GPT-6.1 Sol High was requested; this session exposes no tool to change or verify
  the active chat model/reasoning setting. No alternative hosted API was invoked.

**Project API/hosting spend: $0.00. G3 is not started; approval is required next.**
