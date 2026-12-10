# G1 verification record

Current readiness recheck: **PASS, 2026-11-16**, after the corrections detailed below.
The original 2026-11-11 results remain as historical evidence.

Date: 2026-11-11 (Asia/Karachi). User explicitly approved G1 while G0's Docker and
provider-account operational checks remain open. Those earlier gates are not
retroactively marked passed. No G2 implementation is included.

The pinned source, full metadata, coverage and limitations are described in
`docs/corpus.md` and `data/source_manifest.json`. Raw XHTML checksum:
`8f0b656302f9864cc87e040c371f209a9d65ae1a6cecc25ca5eb737e872d721a`.

Observed source results: 20 roots / 347 sections, 127 resolved reference occurrences,
12 inspected/verified occurrences, 54 unresolved (49 outside subset, 5 external).
12 source samples and 12 links are recorded in `data/qa/source_review.json`; reviewer
identity is explicitly Codex, not an invented human team member.

Failures encountered and resolved:

- EUR-Lex returned empty HTTP 202/browser-verification responses; official CELLAR
  metadata located the original English XHTML. Some official aliases returned
  400/404/500 before direct item and download-handler requests succeeded with equal bytes.
- Initial parser found duplicate Article 43(1) point labels; it now records ambiguity
  and preserves the parent text instead of inventing identifiers.
- Initial test collection failed because of an unmatched test parenthesis; lint also
  found formatting, closure-binding and lambda issues. These were corrected.
- First collected ingestion run: **3 failed, 12 passed**. One exposed duplicate
  source fragment IDs; unique-ancestor locators fixed it. One test counted textual
  mentions as if all were list labels; it was corrected. One sandbox blocked an
  atomic cache rename; the tests passed with normal filesystem permissions and
  external-network blocking retained.
- A one-time artifact-generation script used Windows' default text encoding;
  audit matching rejected the incorrectly decoded intermediate data before writes.
  Explicit UTF-8 fixed the generator; production readers already use UTF-8.
- Final dedicated ingestion tests: **15 passed**. Full-suite results are appended
  below after execution. No live network calls are part of those tests.

Final checks:

- `scripts/verify.py`: **49 tests passed** (34 foundation + 15 ingestion), Ruff lint
  and format, OpenAPI drift check, pinned snapshot check, frontend lint/typecheck.
- `scripts/ingest.py` followed by `scripts/ingest.py --check`: same 347 section IDs,
  source/section hashes, 127 reference occurrences and diagnostics. The repeat-build
  test also proves byte equality and unchanged file modification times.
- The full XHTML, metadata, derived artifacts and audit are tracked reproducibility
  inputs/outputs; exploratory downloads and environment/build caches remain ignored.
- No source acquisition or live provider requests are made by tests. Live public
  source acquisition above is recorded separately from deterministic test results.

No database tables, migrations, embeddings, retrieval ranking, model transport or
LangGraph workflow were added. No embedding weights were downloaded. Paid API and
hosting cost for G1: **$0.00**; LLM calls: **0**.

## Readiness recheck on 2026-11-16

Reread the plan, corpus documentation and original proposal. Exact selected articles:
**1, 2, 3, 6, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 43**. Annexes:
**I, III, IV, VI, VII**. The 347 sections, source bytes/checksum, identifiers and
12 recorded inspection samples remain valid. The official Publications Office
download handler returned HTTP 200 and **identical 1,262,391-byte content/SHA-256**
on this recheck. The human-facing EUR-Lex URL still returned browser verification.

Reviewed all original 54 unresolved source contexts and all 12 audit entries.
The audit covers seven article→annex, three annex→article and two cross-article
occurrences. All 12 target sections exist and exact mention offsets reconstruct.
Independent human legal review and evaluation annotation have not been fabricated.

Confirmed defects and corrections, without expanding the corpus:

- Review helper lacked an explicit rejection for diagnostics supplied in place of
  resolved edges. It now refuses missing destinations/diagnostic reasons before
  changing any verification flags.
- The external-instrument grammar missed `Article n, point (...), of Regulation`.
  Three original diagnostics were misclassified, and three unreviewed candidates
  incorrectly resolved to included Article 2. They were never among the 12 verified
  occurrences. Corrected extractor version **explicit_text_v1.0.1** yields **124
  resolved / 12 verified / 112 unreviewed / 57 unresolved**, with unresolved split
  **46 outside subset + 11 external**. The manifest records this extractor version
  and the regenerated reference/diagnostic hashes; source and section hashes did
  not change. Initial regeneration deliberately stopped when the proposed count
  assertion exposed the additional three candidates; the full delta was inspected
  before any artifact replacement.

Final checks: **54 tests passed** (49 previous tests + five reference-readiness
regressions), Ruff lint/format, frontend lint/typecheck, OpenAPI consistency and
pinned snapshot validation. Dedicated ingestion/readiness tests: **20 passed**.
Docker build/start/database/HTTP checks also passed; see `docs/g0-verification.md`.

These checks establish the G1 serialization/review boundary. G2 DB importer and G3
traversal do not yet exist and must enforce the same rejection rules; no claim is
made that future code has already passed traversal tests. Hierarchical containment
and overlapping root/child indexing require deliberate handling in those goals.

G1 remains ready for local G2 work after approval. No database corpus ingestion,
embedding weights, vector indexes or OpenAI calls were introduced in this review.
