# Decomposition reliability and new evaluation cohort

5 December 2026. Offline correction after the partial evaluation at `f23d89f`.
No provider request or execution grant is authorized by this document.

## What the retained failure establishes

CV-07 returned HTTP 200 with completed output, schema/Pydantic acceptance, one
parsed claim, ambiguity=false and failed source-input validation. The old
`offset_failure` combined invalid bounds, non-verbatim text, out-of-order or
overlapping spans, empty passages and uncovered non-whitespace input. Its generic
audit category cannot identify which subcheck failed. The discarded output cannot
be reconstructed. CV-01 and all four historical request receipts remain unchanged.

Generic plausible failure classes include character-count mistakes (including
Unicode code-point versus UTF-16 counts), punctuation/whitespace normalization,
paraphrased passages, omitted conjunctions/negation or suffixes, overlapping spans
and reordered passages. These are synthetic development reproductions, not claims
about the historical response or conclusions drawn from benchmark reference answers.

## Small production correction

The normal OpenAI application client requests strict `PassageDecomposition`:
`claims: [{text: exact_input_passage}], ambiguous: boolean`, with 1–5 claims.
The normal G5 instruction remains responsible for atomic splitting and preserving
all non-whitespace input. A generic provider clarification asks for exact passages,
not character counting. Python resolves each passage to a unique, exact occurrence
in the original input, using Unicode code-point indices and half-open intervals.

There is no normalization, fuzzy matching, paraphrase substitution, truncation,
guessing between repeated occurrences or silent repair of supplied offsets. Extra
model-generated start/end properties fail strict schema validation. Resolved claims
must be ordered, nonoverlapping and cover every non-whitespace original character,
including punctuation, negation and conjunctions. Repeated exact passages are
rejected when their locations are ambiguous, even if an arbitrary greedy match
could assign them. The model can still return the full input as one unique passage;
semantic atomicity remains a model task, not a claim made by this mechanical check.

The adapter returns the existing `Decomposition`/`AtomicClaim` contracts to G5.
Public API, saved claim offsets, evidence selection, G3 retrieval, audited edges,
G4 quotation verification, assessment and persistence are unchanged. Historical
specialized trial adapters keep their historical contracts; the benchmark uses
the normal application adapter. Mock mode remains the default.

## Sanitized diagnostics

| Category | Meaning |
|---|---|
| decomposition_boundaries_invalid | Invalid half-open original-input bounds |
| decomposition_text_mismatch | Passage absent, empty, normalized or otherwise non-verbatim |
| decomposition_coverage_invalid | Uncovered non-whitespace prefix, gap or suffix |
| decomposition_spans_overlap_or_unordered | Overlapping or reversed exact spans |
| decomposition_passage_ambiguous | More than one exact occurrence, including overlapping matches |
| structured_schema_invalid / structured_pydantic_invalid | Required/closed fields, types or local cardinality/length constraints failed |
| ambiguous_decomposition | Structurally valid decomposition explicitly marked ambiguous; normal review route |

Audit retains validation stage, provider completion status, schema/Pydantic flags,
parsed claim count/ambiguity when available and offset-check status. It retains no
rejected raw output, hidden reasoning, credentials or new copies of input text.
Failed decomposition routes deterministically to NEEDS_REVIEW with failed execution;
this is not a fabricated assessment or a valid benchmark verdict.

## Explicit benchmark failure policy

Historical version-1 manifests and digests are not reinterpreted. New version-2
benchmark manifests explicitly bind a new cohort UUID and
`continue_contained_decomposition_only_v1`. Within this cohort, each case has one
durable dispatch guard shared across its batches. This is an owner-requested new
full evaluation, not resumption/replacement of any old case allocation.

Only a terminal **decomposition-only** output failure may permit the next case:
completed HTTP-200 response, valid known usage, exactly one durable request,
matching independent ledger/read-back, released worker, no unknown/outstanding
reservation and an allowlisted JSON/schema/Pydantic/passage failure. A valid but
explicitly ambiguous decomposition is also case-local under those same accounting
conditions. The failed case is saved, counted as failed and never retried. Its
fallback NEEDS_REVIEW is not scored as a valid model prediction.

Provider HTTP errors (including 429/auth), incomplete/refused/missing output,
unsupported schemas, unknown or inconsistent usage, deadlines, credential/grant,
source/citation, retrieval, tool, financial/token/request limits and unclassified
failures stop the session. Selection/assessment validation failures remain
session-level under this deliberately narrow policy. Nothing automatically retries,
falls back, increases limits or creates a replacement allocation. Version-1 behavior
remains stop-on-failure. The new policy requires explicit owner approval in the new
digest-bound execution authorization.

## Reference integrity and evaluation interpretation

The unchanged frozen reference set remains
`evaluation/frozen-ai-exploratory-v1.json`, benchmark checksum
`2f702fc238a068539d5d65eab9419b53e93d876be24b2f15c4eec4e8c4789c53`;
payload checksum
`cfa7903fc8f57cfddf1d6e4621ab2b10e0e4eecc125541c5f6117c835908048b`.
Provenance remains `ai_annotated_exploratory_not_human_validated`.

The new evaluation must execute all twenty cases on this corrected implementation,
including CV-01 and CV-07, with new immutable manifests. Do not combine old and new
predictions. The old partial benchmark stays separately reported. This is an
exploratory evaluation after a generic reliability correction discovered during
earlier benchmark execution, not an untouched independent held-out evaluation.
No reference answer, expected evidence or scoring label enters application prompts.

## Financial plan and remaining delivery

Retain three sequential batches of 4/8/8 cases, $1 each, $3 aggregate, 104/208/208
requests (520 total) and 200,000 allocation units each (600,000 total). Per case:
$0.30, 26 requests, 100,000 units; per request 1,024 output tokens including reasoning.
Input ceilings remain 4,096/24,064/7,168/4,096 for decomposition/selection/assessment/
reformulation. These are byte/framing planning allocations, not observed tokens.
45-second HTTP and 300-second worker deadlines, one worker, zero provider retries
and at most one evidence-driven reformulation per atom remain enforced.

Published standard short-context rates checked 5 December: $2/million input and
$10/million output; the conservative reserve/settlement stays $5/$10, covering the
published highest short-context cache-write rate. Sources: [model](https://developers.openai.com/api/docs/models/gpt-6.1-sol),
[pricing](https://developers.openai.com/api/docs/pricing). No API credential/model
probe was made. Old successful simple runs suggest roughly $0.15–$0.27 standard
cost for twenty similarly small cases; this is an analogy, not a forecast for
compound/reformulated cases. The hard proposed ceiling remains $3, not this analogy.
Reservations and actual usage-derived costs are reported separately.

Fresh owner confirmation must cover at least $3 credit, 666,667 available daily
tokens and 578 available requests, continued model access, current pricing and
applicable minute/split limits, and no other intentional account traffic. Prior
account reports are historical, not fresh evidence. No grant is created offline.
After separate approval: build the exact corrected image, revalidate source/code/
reference/manifest bindings, grant exact scopes, execute sequentially and reconcile
usage/reservations between batches. Stop on session failures; close all scopes and
restore mock mode afterward. Never spend the unauthorised contingency.

Full measured G8 results, final report graphs/tables, recording and independent
reproduction/release evidence remain pending. Original independent human-gold
requirements remain unmet and must be disclosed. See the separately versioned
recovery execution handoff for exact new manifests and commands.

## Verified offline results

- Clean regression: **787 passed, 0 skipped**, 412.22 seconds. This is every unit
  test then present plus the six selected integration files below, with both
  explicit database/model opt-ins. It is not a claim that every repository opt-in
  integration test was rerun.
- Separately added CLI process-status tests: **3 passed**, 1.62 seconds. A stopped
  or incomplete batch exits 2 after preserving its index; fully scheduled contained
  failures can finish without pretending that the failed case has a prediction.
- Ruff check and format pass; OpenAPI unchanged, frontend ESLint and TypeScript
  pass. Backend Docker build, database/pgvector/migration/API smoke and frontend HTTP
  smoke pass. Model weights were already cached; no weights were downloaded.
- Snapshot and frozen-reference validators pass: 347 sections, 124 resolved
  occurrences (12 audited/112 unreviewed), 57 unresolved; twenty references retain
  the exact prior checksums and exploratory provenance.
- Integrity baseline comparison passes for all 1,619 pre-existing protected files,
  seven frozen database tables and all historical rows. Offline integration appended
  clearly fake-mode test runs/reviews: current 747 runs, 720 atoms, 827 spans,
  109 reviews; migration remains 0004. Existing history was not overwritten.
- All three old benchmark manifest digests still match and all scopes remain
  stopped. Authentic web/presentation and partial benchmark saved runs remain
  readable. Local key configured=true (value never shown); running backend
  live=false/key_present=false, mode=mock. Credential scan: 389 files, zero matches.
- Zero new OpenAI/Groq requests, grants, paid usage, GitHub pushes or CI changes.

Clean command from `backend/`:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/unit tests/integration/test_benchmark_application.py tests/integration/test_hosted_application.py tests/integration/test_quote_database.py tests/integration/test_retrieval_database.py tests/integration/test_evaluation_readback.py tests/integration/test_presentation_readback.py --run-db --run-model -o addopts=--disable-socket -q --junitxml=../artifacts/final-mvp-decomposition-regression.xml
.\.venv\Scripts\python.exe -m pytest tests/unit/test_benchmark_cli.py -o addopts=--disable-socket -q
```

Development failures are not erased: an initial wire assertion incorrectly assumed
an inlined JSON schema rather than a `$defs` reference; a manifest-bound test correctly
rejected source edits made during its early run. Two new integration assertions
incorrectly expected resumption after a fatal stop; corrected to require denial.
The clean results above are after those fixture corrections, without relaxing gates.
