# G4 deterministic quotation verification

Verified locally on 16 November 2026 on `goal/g4-quotation-verification`.
The starting tree was clean at `b8549bce61a4651075336949b3730d03d209eccd`.
The normal G3 push and an independent remote-ref read confirmed that exact commit
on `origin/goal/g3-hybrid-retrieval`. With the owner's approval, the Foundation
checks workflow was temporarily disabled for the push and restored to active.

## What a successful citation proves

A citation identifies the original English Official Journal edition of Regulation
(EU) 2024/1689, one stable section and the exact characters found there. Quotation
integrity alone supplies no relevance, entailment, legal interpretation or verdict.
The matcher, database adapter, read-only CLI and fixture display are the G4 entry
points. The FastAPI claim workflow and persistent run-history UI belong to later goals.

### Matching and offsets

1. Prefer a span object with integer `start` and `end`. Offsets count Unicode code
   points from the start of the **section**, with an exclusive end. Require
   `0 <= start < end <= len(raw_text)`. Reject booleans, numeric strings, empty
   or whitespace-only spans, missing fields and extra fields. If the object also
   contains `quote`, it must equal the slice character for character.
2. For a nonblank text proposal, collapse runs consisting of space, tab, CR, LF,
   NBSP (U+00A0), narrow NBSP (U+202F), line separator or paragraph separator
   to one comparison space. Map U+2018/U+2019 to ASCII apostrophe and U+201C/U+201D
   to ASCII double quote. Case, accents, combining marks, dash types, digits,
   other punctuation, nonspacing controls and the words themselves stay literal.
   There is no trimming, Unicode composition, ellipsis expansion or fuzzy fallback.
3. Record the original index at each comparison character and an end sentinel at
   the original length. Search for overlapping occurrences in the comparison view.
   A repeated phrase, including a typographic variant of an exact match, returns
   `ambiguous`. The caller can select an occurrence with explicit source offsets.
4. For a unique match, use its exact raw spelling and bounds when available.
   Otherwise translate both normalized boundaries into original indices. A
   collapsed run at a match boundary thus maps back to the original run.
   Every successful return constructs `quote` as `raw_text[start:end]`.

### Source binding and use after retrieval

`QuoteVerifier(connection, load_snapshot(data_dir))` uses the G1 snapshot
validation and G2 source-record mapping. Each verification joins the requested
section and document in PostgreSQL with bound parameters. It checks stored text,
hash and selected provenance against the pinned revision. A short label, another
edition, a missing row or a source disagreement fails closed.

Use `verify_hit(hit, proposal)` on an individual G3 lexical, semantic, fused or
reference result. It binds the outer section ID to the nested section and checks
the nested G3 section fields against the authoritative row. The match uses the
complete section, including text across an embedding-chunk boundary. An article
and one of its paragraphs can legitimately contain the same wording. A citation
keeps the specified canonical ID, its section-relative offsets and its corresponding
root offsets. A match never searches another section. The caller retains retrieval
scores, path and role separately from the quotation.

The returned proof includes the stable section ID and label, edition ID, edition
type, language, publication date, CELEX, corpus and section hashes, official
anchored URL, DOM locator, root ID, both coordinate pairs and the source slice.
`serialize(citation)` treats even `verified: true` as untrusted. It rereads the
source, verifies the explicit span and compares every field and its type before
releasing a newly constructed proof. Future run serializers must use this check.
The existing synthetic React preview separately checks its fixture edition, hash,
section, URL and code-point slice before emitting a blockquote.

| Rejection code | Meaning |
|---|---|
| `malformed` | Missing, blank or unsupported proposal, or malformed retrieval result |
| `unknown_section` | Section ID absent from the pin or the stored document |
| `source_mismatch` | Stored data disagrees with the pin, or retrieval metadata disagrees with the stored section |
| `invalid_span` | Invalid type, order or bounds for an offset |
| `text_mismatch` | No matching phrase, blank selected slice, or supplied text differs from the selected span |
| `ambiguous` | Several equivalent occurrences require explicit offsets |
| `stale_citation` | Citation could not be reproduced exactly at serialization |

Rejections contain only the false verification flag and reason. Database and
snapshot availability errors fail the CLI with a diagnostic and no citation.

## Observed examples

The CLI accepted the ASCII-spaced proposal below for `ART_11_P1` and returned
section offsets **[30, 100)**, Article 11 root offsets **[176, 246)** and
section SHA-256 `9edf90a1114655cb7570f8ebab6a3929aed878259675e6fe29ebce11e362837e`.
This JSON excerpt escapes the one original nonbreaking space for inspection.

```json
"The technical documentation of a\u00a0high-risk AI system shall be drawn up"
```

The same proposal against `ART_17` exited 1 with
`{"verified": false, "reason": "text_mismatch"}`. The invented proposal
`Providers may invent technical documentation.` received the same rejection
against `ART_11_P1`. The successful proof points to the [official Article 11(1) anchor](https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng#011.001).

## Tests and reproduction

From the repository root with the existing development database and local model cache:

```powershell
.\backend\.venv\Scripts\python.exe scripts/verify.py
.\backend\.venv\Scripts\python.exe scripts/docker_smoke.py
$sid = 'EU_2024_1689_OJ_2024_07_12_EN:ART_11_P1'
.\backend\.venv\Scripts\python.exe scripts/verify_quote.py $sid --start 30 --end 100
.\backend\.venv\Scripts\python.exe scripts/verify_quote.py $sid --text 'The technical documentation of a high-risk AI system shall be drawn up'
Set-Location backend
.\.venv\Scripts\python.exe -m pytest --run-db --run-model
```

| Check | Observed result |
|---|---|
| Full backend regression | 156 passed, including all 30 database/model opt-ins. The 49 new G4 cases comprise 42 offline matcher cases and seven integration tests. |
| Corpus-wide serialization | All 347 sections round-tripped through JSON and a fresh database read. Both the section slice and root slice matched for every section. |
| G3 integration | Real lexical hit across a stored chunk boundary, initial semantic and fused results, and a two-hop result ending at Article 9 all yielded source-backed quotations. Wrong IDs, differing text and forged provenance were rejected. |
| React server rendering | One fixture quotation rendered and equaled the independent original slice. Eleven tampered variants produced zero quote blocks. This measurement covers the synthetic preview. |
| Default offline checks | 126 backend tests passed and 30 opt-ins skipped. Ruff lint and format, frozen OpenAPI and snapshot checks, ESLint, TypeScript and fixture rendering passed. Regenerating TypeScript from OpenAPI produced no diff. |
| Local Docker stack | Production frontend build, Compose startup, PostgreSQL 17.10 with pgvector 0.8.2, backend database connection, HTTP health and frontend render smoke passed. The backend container CLI returned the same Article 11(1) proof as the host CLI. Live calls were disabled. |

An initial lint check found a long test SQL line. An initial negative test supplied
an empty DOM locator for a row whose actual locator was already empty. The test
now changes the locator relative to its real value. Both checks passed on rerun.

### Frozen corpus and database

The pinned XHTML SHA-256 is `8f0b656302f9864cc87e040c371f209a9d65ae1a6cecc25ca5eb737e872d721a`.
The database remained at `0002_corpus_storage`. Before and after G4 verification,
the ordered complete-row SHA-256 fingerprints matched the G3 baseline. The
comparison hashes UTF-8 PostgreSQL `row_to_json` output joined by a newline in
primary-key order, including the stored vector values.

| Table | Rows | SHA-256 |
|---|---:|---|
| documents | 1 | `42bd7ab2a7bca13b2c1ecaaf4f3bd7b844e8246e33e89259ab2c88c4c17fb852` |
| sections | 347 | `0059aa44327b3eb272825abf8fc1090cbcc81fbfe5474d54d3cd3b8b555eb793` |
| embedding_profiles | 1 | `59776219525ec7bce0d5fdced2f967f8aa3689eb8519bf642a82b28af628af5f` |
| section_embeddings | 347 | `aa48a4f001b7a43034615c780d9965dc25f18f382c54c6bd0c305bc7fadcfacc` |
| embedding_chunks | 375 | `630cb401f4bc444a4b2d11271c73d72340be94de34d9d555a6859ced0c52463b` |
| section_references | 124 | `2cf219f42eb71d06e67b26f653963123d63dc3942f22e9c3b4232dbdb1c6b3be` |
| reference_diagnostics | 57 | `3acbeca5ea312ad92bafdf27a64c356d43b02642adad16f7ec0fc775ceeb040e` |

The 124 resolved references retain their 12 inspected and 112 unreviewed
classifications. The 57 diagnostics remain unresolved. G4 uses read-only queries
and introduces no migration. The existing G2 database tests isolate their writes
in disposable test schemas. The G3 model regressions use the existing CPU cache.

## Limits and next gate

Matching establishes occurrence only within the supplied edition and section.
Several provisions can contain identical words. Offsets can unambiguously select
any nonblank substring, so context and relevance still require separate assessment.
Normalized text matching deliberately rejects paraphrases and requires offsets for
repeated language. Index construction is linear in section length and each
serialization requires a database read. The current review covers the frozen
subset, the Python/CLI path and today's synthetic UI. End-to-end quotation
integrity in real persisted runs remains a later integration/evaluation check.
G5 requires separate approval.
