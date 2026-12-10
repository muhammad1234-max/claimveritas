# ClaimVeritas readiness review 16 November 2026

This report records the pre-G2 checkpoint `d6f2dfb`. The user subsequently approved
G2; its implementation and verified outcomes are documented in
[G2 verification](g2-verification.md). Historical statements below describe the
state before that approval, not the current G2 database.

**Recommendation: ready to begin local G2 implementation after user approval.**
G0 Docker operations and G1 source readiness pass. G0 remains PARTIAL overall because
provider-account access/rate limits/retention and durable usage accounting remain
unverified; these do not block local DB/indexing development. G2 is **not started**.

## Review scope and evidence

Read the complete roadmap, corpus/verification documents, original proposal text
and tables, existing Dockerfiles/Compose/settings, and all 54 original diagnostic
contexts. The proposal is unchanged. The review respects its single official corpus,
bounded references, exact source spans, offline test path and $100 ceiling. No corpus
expansion, G2 tables/import, embedding weights, vector indexes or paid APIs were added.

### Exact corpus coverage

| Articles | Purpose |
|---|---|
| 1, 2, 3 | Subject matter, scope and definitions |
| 6 | High-risk classification, conditions and exceptions |
| 8, 9, 10, 11, 12, 13, 14, 15 | Requirements: compliance, risk, data, documentation, logging, transparency, oversight, accuracy/security |
| 16, 17 | Provider obligations and quality management |
| 43 | Conformity assessment |

Five annexes: **I** (product legislation), **III** (high-risk categories), **IV**
(technical documentation), **VI** (internal control), **VII** (conformity procedure).
Total: **15 articles + 5 annexes = 20 roots / 347 sections**.

This is suitable for the planned 20-case, high-risk-system prototype: definitions
and explicit requirements support direct cases, changed assertions can supply
contradicted cases after annotation, article/annex relationships supply multi-hop
candidates, and clearly unindexed topics can supply insufficient-evidence cases.
The six/four/five/five selection buckets are not measured results, and multi-hop is
not a verdict. Actual gold labels require two annotators, adjudication and G8 freeze.

Do not claim complete regulatory coverage. Important omitted targets include
Articles 40/41, 47–49 and 72–74, plus external data-protection instruments. Avoid
claims that require those missing provisions or flag insufficient coverage. The
archival full-act XHTML must not silently replace the bounded indexable subset.

### Source identity and repeatability

- Original **English Official Journal**, Regulation (EU) 2024/1689; CELEX
  `32024R1689`; OJ publication **12 July 2024**. Not the current consolidated edition.
- Edition URL: [original OJ](https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng).
  This URL still returned a browser-verification page during the review.
- The recorded official Publications Office download handler returned **HTTP 200**
  and **1,262,391 bytes**, matching the pinned raw file exactly.
- Raw SHA-256: `8f0b656302f9864cc87e040c371f209a9d65ae1a6cecc25ca5eb737e872d721a`.
- `data/source_manifest.json` retains the acquisition metadata, exact selected IDs
  and source/derived checksums. Original raw bytes and all section hashes/IDs are
  unchanged. The new reference-extractor version is explicitly pinned.
- Stable edition-prefixed labels and unique source anchors/structural locators
  remain valid. All 347 source spans/hashes/parent relationships are checked in tests.
- Rebuild/check and repeated-build tests confirm byte-identical IDs, texts, hashes
  and file modification times. Version or checksum drift fails validation.

### Reference findings and correction

The original output had **127 resolved candidates / 12 inspected / 54 diagnostics**.
Review found six external-instrument grammar errors caused by intervening point
qualifiers in `Article n, point (...), of Regulation/Directive ...`:

- Three of the original 54 diagnostics (definitions 50–52) incorrectly looked like
  absent AI Act Article 4 rather than external GDPR references.
- Three previously resolved but **unverified** occurrences (definitions 27, 28, 62)
  incorrectly pointed at included Article 2. They were not among the 12 inspected links.

Corrected extractor **explicit_text_v1.0.1** produces:

| Classification | Current count |
|---|---:|
| Resolved candidate occurrences | 124 |
| Inspected and verified | 12 |
| Resolved but unreviewed | 112 |
| Unresolved diagnostics | 57 |
| Of those, outside selected subset | 46 |
| Of those, external instruments | 11 |

The 12 inspected occurrences remain unchanged: **seven article→annex**, **three
annex→article**, **two cross-article**. Examples include Article 16(c)→17,
Article 16(f)→43, Article 43(2)→Annex VI, Annex VI(2)→17 and Annex IV(5)→9.
They are representative structural checks, not exhaustive review of all candidates
or independent human legal approval. Same-article exception edges and the remaining
112 candidates need additional review before live traversal; no invented team sign-off.

Diagnostics have `verified=false`, no destination section ID and remain outside the
resolved-reference artifact. The review function now explicitly rejects diagnostic
input before any mutation. Regression cases prove that an external citation stays
external even when its article number exists locally. Regenerated artifact hashes
are pinned; no source text or corpus scope was changed.

There is no graph engine yet. Future G2/G3 must preserve and enforce these boundaries,
not import diagnostics as edges or traverse unreviewed occurrences. Whole-article/
annex targets have outgoing references on descendant paragraphs/items, so containment
must be handled explicitly. For example, Article 43(2)→Annex VI→Article 17 and
Article 11(1)→Annex IV→Article 9 need descendant lookup inside the referenced annex;
they are not currently executable edge-only paths. Preserve hierarchy without
inventing extra legal references, and enforce two hops/visited sets in G3.

## Docker and database results

| Check | Result |
|---|---|
| Docker CLI / Linux Engine | 29.9.3 / 29.9.3 |
| Docker Compose | v5.7.0 |
| Configuration | `config --quiet` passes; published ports all 127.0.0.1 |
| Builds | Backend/migrate/frontend images built from locks; Next production build passed |
| Startup | DB/API healthy; frontend running and HTTP-accessible; migration exited 0 |
| PostgreSQL | 17.10 |
| pgvector | 0.8.2 |
| Alembic head/current | `0001_vector_extension` |
| Explicit migration rerun | `upgrade head` succeeded, same revision/schema |
| DB access | Host TCP and actual backend-container `SELECT 1` passed |
| Public tables | Only `alembic_version` |
| Vector indexes / corpus data | None |
| Backend HTTP | 200, `{"status":"ok","stage":"G0"}` |
| Frontend HTTP smoke | Four synthetic verdicts, quote, empty evidence and review note passed |
| Persistence | DB restart retained extension/revision on `claimveritas_postgres_data` |
| Model safeguards | Live calls disabled, zero call/token allowance; known embedding caches absent |

The first project volume was created during startup; none was deleted. No
destructive cleanup, table reset or downgrade occurred. No Dockerfile/Compose fix
was needed. The application process remains non-root; a cache-inspection probe
needed container-root read access to inspect `/root`, and was rerun successfully.
Services are left running at localhost ports 3000/8000/5432 for review. Liveness
alone does not establish DB/corpus readiness; the separate SQL probes provide DB evidence.

Reusable read-only command:

```powershell
.\backend\.venv\Scripts\python.exe scripts/docker_smoke.py
```

This checks the **G0-only** schema and is deliberately not a future corpus-ingestion
test. G2 will need its own migrations/import/index checks and container data access.

## Automated verification

- Initial baseline: **49 tests passed** before the review fixes.
- Final: **54 tests passed**, including five new reference safety cases.
- Dedicated ingestion/readiness subset: **20 passed**.
- Ruff lint and format, frontend ESLint/typecheck, OpenAPI consistency and snapshot
  source/inventory/derived-hash checks all passed.
- Container production build and repeated Docker DB/API/frontend smoke passed.
- Source/section/QA inspection data unchanged; only reference classification,
  extractor provenance and derived reference/diagnostic hashes changed.
- No remote CI outcome is claimed from local checks.
- Follow-up checkpoint uses `[skip ci]` to avoid remote runner charges under the
  no-paid-cost restriction. Existing workflows use push/pull-request events; GitHub
  documents the skip instruction at https://docs.github.com/en/actions/how-tos/manage-workflow-runs/skip-workflow-runs.

## Git and remaining limits

The initial remote check proved that **f4eca441353325e4e8eaa282b6857e821d914ca5** was
already on `origin/goal/g1-source-snapshot`; normal push reported up-to-date.
G0 remains **36a753f996bb52386f0a749bdb6ba7d1de7a8ba1** on `goal/g0-foundation`.
Readiness fixes/documentation form a separate follow-up commit on the G1 branch;
the final user report supplies its hash after commit/push verification. No force push,
branch merge, history rewrite or change to the original G1 commit is required.

Remaining limitations are explicit: G0 provider entitlement/limits/retention and
durable usage accounting, independent teammate reproduction/legal review, incomplete
citation grammar, root/child search duplication, descendant-aware traversal and the
unfrozen benchmark. Python/Node base-image tags also float across patch versions;
the tested runtime versions are recorded rather than claiming all future builds
will use identical base-image bytes. None requires expanding the corpus or making model calls now.
Paid API/hosting spend in this review: **$0.00**. No embedding weights or OpenAI API
calls. **Await user approval before G2.**
