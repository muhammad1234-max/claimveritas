# G3 hybrid retrieval and audited reference traversal

Date: **16 November 2026**. Status: **DONE — acceptance checks verified locally**.
Base: `a582c9054cfd4e3a9126dd4c0bfd45143340c549`.
Development branch: **goal/g3-hybrid-retrieval**. G4/G5 are not started.

## Checkpoint and scope

Before implementation, HEAD was the exact approved G2 commit and `git status
--porcelain=v1` was empty. Normal `git push --set-upstream origin
goal/g2-storage-ingestion` created the remote branch. Independent `git ls-remote`
returned the same full SHA as the local G2 branch. No force push, merge, rebase or
history rewrite occurred. G3 branched directly from that checkpoint.

The existing GitHub push workflow completed successfully (run `43898483599`, head
`a582c9054cfd4e3a9126dd4c0bfd45143340c549`). The repository is private; anonymous
metadata returned 404, then the existing credential helper was used internally
without displaying credentials. Account-level CI billing/allowance attribution
was not verified. No additional remote run is requested by the local G3 commit.
No OpenAI calls, new model downloads, paid API usage or hosting provisioning occur.

Reviewed the complete roadmap, proposal text/tables, architecture, corpus contract,
G2 report and actual migration schema. Added only `app.retrieval` and a read-only
CLI with tests/documentation. No schema, corpus, embedding policy, dependencies,
API contract, frontend, quotation-verification or LangGraph changes are required.
The existing HTTP claim endpoints remain future-goal stubs; G3 is exercised as a
backend library and Docker CLI, ready for later tool integration.

## Algorithms and returned contract

### Lexical

`CorpusRepository.lexical_search(query, limit=20)` uses the stored English
`search_vector`, `websearch_to_tsquery('english', :query)` and `ts_rank_cd`.
Quoted phrases and websearch OR syntax are supported. This is PostgreSQL cover-density
rank, **not BM25**. No stemming or normalization changes stored `raw_text`.
Conservative recognition supports canonical/full IDs, `Article 6(2)`,
`art. 6(1)(a)` and `Annex III`. Only actual stored labels can match; missing explicit
identifiers are reported as outside the subset. It is not a complete legal grammar.
Exact identifier matches precede ordinary text matches within the lexical list.
Scores then sort descending, with stable full-ID ties under PostgreSQL `C` collation.
All query values, labels, vector literals, limits and section filters are bound SQL
parameters. Neither the model nor the user supplies executable SQL.

### Semantic and long sections

`semantic_search(vector, limit=20)` performs exact pgvector cosine search over the
**375 existing `embedding_chunks`**, constrained to the frozen document/profile
and matching source-text hash. For each original section, SQL chooses its highest
cosine chunk (smallest ordinal on an equal distance), then ranks distinct section
IDs by cosine and full ID. It does not use the G2 long-section mean for retrieval.
This maximum aggregation avoids diluting a small relevant passage in a long root
and gives each section one dense rank, regardless of its chunk count.

Every dense hit includes its winning original chunk ordinal, codepoint start/end
and SHA-256. The complete, unchanged section text/hierarchy/locator remains available;
the winning chunk is not substituted for the section. Later G4 must validate actual
proposed quotations; G3 source candidates are **not verified quotations**.
FastEmbed uses the existing pinned CPU encoder, cached local files only.

The default minimum cosine is **0.35**, an explicit uncalibrated development floor,
not a probability or validated confidence threshold. It is configurable in [-1,1].
Standalone lexical mode with `--no-follow` requires no encoder. Query input is
bounded to 1,500 characters; the existing encoder additionally rejects >480 content
tokens instead of silently truncating. Invalid dimensions/nonfinite vectors fail.

### Reciprocal Rank Fusion

`rrf` combines one-based lexical and semantic ranks using
`sum(1 / (60 + rank))`. A repeated section within a method receives only one vote;
an overlap across the two methods receives two contributions. Scores are summed
deterministically and ties use the full stable section ID. Raw method scores and
their ranks remain available; RRF is not presented as a probability.

`RetrievalService.search` returns independent `lexical`/`semantic` lists, a bounded
union of **up to 40 distinct section candidates** (20 per method), default **top five**
`results`, and a separate reference-expansion result. Result/candidate limits are
validated and capped. Each result includes its full section ID, original text/hash,
parent/root/order, official source anchor/locator, rank, method scores and winning
chunk where applicable. Response-level source provenance includes edition, date,
CELEX, raw-source SHA-256 and embedding profile fingerprint.

Identical IDs are deduplicated. Parent and child sections remain separate canonical
provisions even when their text overlaps. `overlapping_initial_sections` identifies
those pairs for inspection; no silent canonical-ID collapse or evaluation tuning
is performed. This can occupy multiple top-five slots and is a known limitation.

### Directed references, containment and bounds

The repository first validates the complete G2 inventory/profile/embeddings. It
loads only `verified_section_references` and compares its exact occurrence IDs to
the frozen G1 audit. Traversal further requires every row to equal the corresponding
audited resolved record, including mention offsets, direction and review metadata.
It rechecks both endpoints, document identity, target label and mention provenance.
Merely setting `verified=true` on a different row cannot make it traversable.
All **112 unreviewed candidates and 57 diagnostics** are excluded, including when
all 181 records are intentionally passed into the traversal helper in a negative test.

Breadth-first expansion allows **0–2 reference hops** and **at most ten additional
sections**, with at most 20 validated initial seeds. Default search starts from its
top five. Each layer prioritizes target relevance by maximum chunk cosine, then
lexical score and stable target/seed/path keys. Candidates must meet the cosine
floor, have a positive lexical match or exactly match an explicit identifier.
Below-floor targets are reported rather than attached as if they supported a claim.
This conservative policy can prune a useful intermediate provision; relevance does
not prove entailment or the applicability of a referenced procedure.

When a whole article/annex is reached, outgoing audited occurrences may be on its
actual descendants. Walk **down existing parent links only** to locate the occurrence;
serialize every such move as `kind=containment`, separately from `kind=reference`.
Containment consumes no legal hop and creates no invented legal edge. A child cannot
borrow an ancestor's or sibling's outgoing references. Parent walks have their own
visited checks. Expansion scans only the small frozen occurrence list.

A global visited set prevents self-loops, cycles and repeated result IDs. For
multiple routes, the deterministic shortest-depth/priority ordering selects one
canonical path and counts suppressed duplicates; alternate paths are not claimed
exhaustive. Paths retain seed, directed endpoints, exact reference ID, mention and
offsets, extraction method and inspection metadata. Initial hits use
`origin=initial_search`, depth 0; linked hits use `origin=reference_hop` and depth 1/2.

Diagnostics cover empty lexical/fused results, dense-only retrieval, cross-method
duplicate hits, explicit unindexed identifiers, overlapping initial sections,
invalid/unreviewed occurrences, missing nodes, cycles/duplicate routes, relevance
pruning and expansion limits. Arbitrary out-of-corpus topics cannot be reliably
recognized from similarity alone; a coverage warning accompanies every search.

## Actual results

| Check | Verified result |
|---|---|
| Backend with `pytest --run-db --run-model` | **107 passed in 11.98 s**, including 17 new pure retrieval/traversal cases and five new read-only DB tests |
| Default offline regression | **84 passed / 23 explicit DB/model opt-ins skipped**; no hosted model or service needed |
| Static/contract/frontend checks | Ruff lint/format (45 Python files), OpenAPI consistency, frozen-source validation, frontend ESLint and TypeScript pass |
| Independent search | Phrase/identifier/stop-word/unknown/injection tests, late-chunk retrieval with exact hash/offset provenance, independently exercised lexical and dense modes |
| Fusion | Keyword-only, semantic-only, overlapping/duplicated input, stable ranks, ties, repeated real-model results, empty result floor, JSON serialization |
| Reference trust | Only 12 exact audited occurrences; all 169 untrusted records rejected; forged metadata/targets/mentions/statuses, missing nodes and unaudited IDs rejected |
| Bounded traversal | 0/1/2 hops, no third hop, no reverse inference, actual Article 6(2)/Annex III cycle, synthetic self/parent loops, multiple paths, max-ten cap and relevance pruning |
| Needed linked provision | Technical-documentation query reaches Article 9 in two audited hops although it is absent from the initial top five |
| Runtime integration | Frozen Docker builds/startup, migration exit 0, DB/API/frontend smoke and actual container hybrid/traversal CLI pass |
| Preservation | All seven complete ordered-row table SHA-256 fingerprints and counts unchanged before/after G3; frozen files/model pin/schema/dependencies have no diff from G2 |

The unchanged database remains at `0002_corpus_storage`, PostgreSQL 17.10 / pgvector
0.8.2: **1 document, 347 sections, 347 section vectors, 375 chunk vectors, 1 profile,
124 resolved occurrences (12 inspected / 112 unreviewed), 57 diagnostics**.
Raw-source SHA-256 remains
`8f0b656302f9864cc87e040c371f209a9d65ae1a6cecc25ca5eb737e872d721a`.
No UPDATE/DELETE, volume removal or source/vector regeneration was performed.
Review of 98 candidate/tracked files found no high-confidence credential signatures;
environment files, weights, backups and generated test/build artifacts remain excluded.
Linked hits also expose their deterministic traversal rank and winning target chunk
for inspection alongside their relevance scores and exact reference path.

### Development examples, not the frozen G8 benchmark

- **“quality management system”** — fused: `ANNEX_VII`, `ART_17`, `ART_17_P3`,
  `ANNEX_VII_ITEM_3_2`, `ANNEX_VII_ITEM_3_1_POINT_B`. Independent lexical/dense lists
  differ but both identify quality-management material.
- **“technical documentation prepared before placing a system on the market”** —
  fused: `ART_11`, `ART_11_P1`, `ART_11_P2`, `ANNEX_VII`, `ANNEX_VII_ITEM_4_1`.
  Empty lexical AND match is reported; dense retrieval supplies these candidates.
  Expansion reaches `ANNEX_IV` (hop 1), then `ART_9` (hop 2) through the audited
  occurrence on `ANNEX_IV_ITEM_5`. This adds the risk-management provision referenced
  by the technical-documentation requirements, not an automatic verdict.
- Explicit seed `ART_43_P2`, query **“quality management system internal control
  conformity assessment”** — path: `ART_43_P2 → ANNEX_VI` (reference),
  `ANNEX_VI → ANNEX_VI_ITEM_2` (containment), `ANNEX_VI_ITEM_2 → ART_17` (reference).
  The two legal hops retain their original occurrence IDs. Explicit-seed CLI output
  says `seed_mode=explicit`; it does not pretend that the seed came from ranking.

On this machine, one cached encoder load took **1.204 s**. Four warm hybrid queries
including traversal took **20–27 ms** each after repository validation/encoder setup.
One cold host CLI took **3.335 s** end-to-end. These are small development observations,
not p50/p95, service latency guarantees or retrieval@5/accuracy results. Container
retrieval returned the same technical-documentation labels and two-hop path.

## Reproduction

After the documented G2 import/cache setup, run from the repository root:

```powershell
.\backend\.venv\Scripts\python.exe scripts/retrieve.py 'quality management system'
.\backend\.venv\Scripts\python.exe scripts/retrieve.py 'Article 6(2)' --mode lexical --no-follow
.\backend\.venv\Scripts\python.exe scripts/retrieve.py 'technical documentation prepared before placing a system on the market' --mode semantic
.\backend\.venv\Scripts\python.exe scripts/retrieve.py 'quality management system internal control conformity assessment' --seed ART_43_P2
docker compose up --build --wait
docker compose exec backend python scripts/retrieve.py 'technical documentation prepared before placing a system on the market'
.\backend\.venv\Scripts\python.exe scripts/verify.py
.\backend\.venv\Scripts\python.exe scripts/docker_smoke.py
Set-Location backend
.\.venv\Scripts\python.exe -m pytest --run-db --run-model
```

The CLI uses a repeatable-read **read-only transaction**, a five-second SQL statement
timeout, bounded host connection timeout and sanitized errors. It has no write path.
The service accepts an injected repository/encoder for later tool use; callers must
use the same read-only transaction policy. Reusing the encoder avoids cold startup.
DB tests require the already imported G2 development snapshot and are loopback-only;
the old ingestion tests still isolate writes in disposable UUID schemas. CI's default
test path skips explicit DB/model dependencies and blocks sockets as before.

Initial Ruff long-line/name findings were corrected and rechecked; no failing
algorithm tests were hidden or converted to skips. An incorrectly guessed workflow
filename and anonymous GitHub metadata lookup were corrected during inspection.
No corpus/schema/embedding defect requiring changes was found.

## Remaining limits and next gate

There are no known G3 acceptance blockers. The bounded corpus is not the entire Act
or current consolidated law. The 12 source inspections are Codex inspections, not
independent human legal approval. Unreviewed/implicit/external citations remain
unavailable to traversal. Similarity thresholds, chunk-max length bias, overlapping
canonical provisions and canonical-path suppression can affect recall and require
honest later evaluation. No benchmark labels, metrics or legal conclusions are fabricated.
G0 provider-account checks remain open. **Stop before G4 pending user approval.**

Implementation references: [PostgreSQL 17 text search](https://www.postgresql.org/docs/17/textsearch-controls.html),
[pgvector cosine search](https://github.com/pgvector/pgvector#querying).
