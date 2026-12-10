# G0 decisions and baseline checks

Recorded 2026-11-08 (Asia/Karachi). Work began before the planned 15 November kickoff;
the 14 December deadline and original roadmap have not been changed.

## Requirements and missing material

The initial directory contained only `plan.md` (48,748 bytes); no code, README,
proposal, Git metadata or existing environment was present. No ancestor AGENTS.md
was found. The user subsequently supplied `docs/ClaimVeritas Revised Proposal.docx`;
its full body and tables were read from the DOCX XML and reconciled with the roadmap.
The proposal agrees on stack, ownership, bounded workflow, trust boundary, 20-case
evaluation and $100 maximum. `plan.md` is the primary implementation contract:
its stricter single-corpus boundary and explicit metric denominators govern the MVP.
See `docs/requirements-review.md` for the requirements mapping.

## D001 — corpus edition: approved by user on 2026-11-08

Selected: original English Official Journal edition of Regulation (EU) 2024/1689,
CELEX `32024R1689`, original OJ publication 12 July 2024.
Candidate ELI: https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng
Metadata inspected online on 2026-11-08; this is **not** a downloaded corpus snapshot.
The original and consolidated versions must never be mixed. The edition is approved;
no source bytes are stored, and no source checksum or final section list is claimed.
G1 must record actual downloaded bytes, SHA-256, retrieval time, parser version,
attribution and precise selected IDs after approval. Initial areas for inspection are
definitions, high-risk classification, provider obligations, conformity assessment
and referenced annexes; they are not yet an approved section list.

## D002 — hosted provider/model: selected by user on 2026-11-08

Historical selection, superseded by D014 on 2026-11-28. The OpenAI adapter remains
preserved and disabled; this entry records the original decision.

Selected provider: **OpenAI**; exact model ID: **gpt-6.1-sol**.
Official model documentation checked on 2026-11-08 confirms structured outputs and
Responses API support: https://developers.openai.com/api/docs/models/gpt-6.1-sol
Published Standard short-context rates per million tokens: **$2 input / $10 output**
($0.10 cached input; $2.50 cache writes). Pricing can change; recheck before spending.
For planning only, 4,096 tokens all charged at the $10 output rate would cost $0.04096
per call, excluding optional features/tier premiums. No calls are currently enabled.
Use Standard tier and bounded context; no paid web/file/computer tools are in scope.
The model page documents tier-dependent limits, with free tier unsupported; actual
project entitlement, RPM/TPM, billing and retention settings are **unverified**.
No key was requested in chat, and no paid calls are authorized. No provider SDK or
live transport exists in G0. G0.3 remains partial until account checks and durable
usage logging are verified; they do not block offline foundation work.
Live calls are disabled by default, with zero calls/tokens permitted. The development
guard reserves an upper bound on input + output tokens and counts attempts, even
failed calls; concurrent reservations cannot exceed the process allowance.
This is a process-local guard, not a persistent project-wide dollar meter. Before
any live usage, implement a durable usage ledger, reserve bounded tokens before
dispatch, record actual usage without payloads/secrets, set provider quota alerts,
and obtain separate spending approval. Live tests must be explicit opt-in.

## D003 — CPU embeddings: selected

FastEmbed **0.9.1**; model **BAAI/bge-small-en-v1.5**; dimension **384**; English;
512-token model context; cosine comparison in pgvector `vector(384)`.
The FastEmbed registry lists MIT licensing and approximately **0.067 GB** model size:
https://qdrant.github.io/fastembed/examples/Supported_Models/
This is a published size, not a measured download; tokenizer/config files and
runtime package dependencies require additional space. No weights are downloaded
or instantiated during G0 or ordinary tests.

G2 must set an explicit ignored `.cache/fastembed` directory (named Docker volume
when added), populate it during an explicit first online preparation, record the
model artifact revision/hash, and verify local-cache-only startup afterward. Missing
cache in offline mode must produce a setup error, never a silent network fallback.
Long provisions will need bounded search chunks mapped to immutable original text;
the 512-token embedding limit must not silently truncate an entire article. Model
changes require new embeddings and index metadata, never mixed vectors.

## D004 — runtime, packaging and persistence: selected

Python 3.11 (local 3.11.9), Node.js 24 (local 24.22.0), npm, uv 0.13.7.
Use `backend/uv.lock` and `frontend/package-lock.json`; frozen installs in CI/Docker.
PostgreSQL 17 / pgvector 0.8.2 with SQLAlchemy + psycopg 3 and Alembic.
G0 migration enables `vector` only. Domain tables and ingestion belong to G2.
Next.js 16.4.5 / React 19.3.1 / TypeScript 5.9.3 / Tailwind 4.3.5 are locked.
ESLint 9.39.5 matches Next's plugins but is EOL; track replacement when those
plugins support a maintained major. A scoped minimatch 10 to 11.0.1 override
removes the reported development-tool advisory, preserving other major versions.
Final lint/typecheck/build and npm audit pass with this dependency resolution.
The pgvector 0.8.2-pg17 multi-platform manifest was checked against Docker Hub on
2026-11-08 and pinned to digest
`sha256:feb68f4f15446397d8cac7f4fe48fe4586de83160d1fc48b46283312d1a33966`.
Actual image build/Compose boot remain pending. Do not call offline SQL generation an
executed DB migration. Downgrade deliberately retains the extension to avoid
deleting an extension that later data depends on.

## D005 — v1 contract baseline: implemented, awaiting team review

Pydantic schemas export `contracts/openapi.json`; openapi-typescript generates
`frontend/src/lib/api.generated.ts`. Check both artifacts for drift in CI.
Input: 1–1,500 Python Unicode code points, non-whitespace, strict string, max five
atomic claims (decomposition count enforced in G5). Preserve submitted text.
Review note: up to 1,000 characters; all four proposal verdicts are allowed.
API error envelope: `{"error":{"code":"...","message":"..."}}`.
Results include immutable machine verdict, separate review flag, optional review,
edition/hash/model identity, timing, exact quote offsets, source URL and checked path.
The span schema checks shape/length/path/edition consistency; only G4 can verify
against real immutable source text. Do not treat schema validation as quote integrity.
G0 `/verify`, run lookup and reviews return explicit 501 errors; these are contracts,
not working verification/persistence features. Liveness does not imply DB readiness.
The synthetic fixture covers all four verdicts and one review; its hash is computed
from invented fixture text, and its example.invalid source is intentionally not legal evidence.

## D006 — network, secrets and local exposure: selected within roadmap scope

Compose publishes only loopback ports. No public host, credentials or accounts added.
`.env` is ignored, settings redact credentials, validation errors omit submitted text,
unhandled errors omit exception details. There is no active reviewer write service.
Do not publish local default DB credentials or expose future reviews publicly.
No arbitrary generated code/SQL and no hidden chain-of-thought logging.
Dependencies need internet once; installed unit tests use mocked/synthetic data.

## Baseline verification

Use `scripts/verify.py` for backend lint/format/tests, OpenAPI drift, frontend lint
and TypeScript. Use production build + `scripts/frontend-smoke.mjs` to check real
HTTP-rendered fixture content with DB/model absent. Generate Alembic offline SQL,
then separately test actual migration/extension in Docker when available.
`docs/g0-verification.md` records actual outcomes, failures and unverified gates.

## D007 — G1 source implementation, approved 2026-11-11

The user explicitly authorized G1 with the original English OJ edition, despite
remaining G0 operational checks. The source is now pinned in `data/source_manifest.json`;
this supersedes D001's earlier pending-acquisition status, not the edition choice.
Official CELLAR acquisition was used after EUR-Lex returned challenge/empty responses.
Use a tracked, byte-preserved XHTML and deterministic filesystem artifacts before
introducing DB persistence in G2. No new library or service was needed.
`docs/corpus.md` specifies the 20-root coverage, 347 source-defined sections, exact
raw-text contract, unique-ancestor locators, conservative candidate extraction and
source-hash-bound review audit. Only 12 inspected reference occurrences are verified;
other candidates remain unreviewed. Source-reference checking is separate from legal
interpretation. G0 model/Docker checks remain open; no G2 or paid API work is authorized.

## D008 — pre-G2 readiness review on 2026-11-16

Docker's operational gate is now verified: actual builds/startup, PostgreSQL/pgvector,
G0 migration, HTTP and restart persistence pass. No Dockerfile/Compose changes or
domain schema additions were necessary. The new `scripts/docker_smoke.py` checks
the running G0-only stack without changing migrations/data/volumes.

The source-reference review found six external-instrument misclassifications: three
within the original diagnostics and three unreviewed candidates incorrectly mapped
to AI Act Article 2. Corrected extractor `explicit_text_v1.0.1` is pinned explicitly
in the manifest; counts are 124 resolved/12 inspected/112 unreviewed and 57 unresolved
(46 outside subset, 11 external). No raw source, section ID, section text/hash,
coverage selection or inspected edge changed. Diagnostic-to-edge review is rejected.

Preserve containment metadata for later G2/G3; referenced whole provisions may have
their outgoing citations on descendant sections. Do not represent containment as a
new legal reference. Human team legal review, the frozen evaluation set, remaining
G0 provider-account checks and actual traversal are not claimed complete. Local G2
implementation is ready to begin only after the user's next approval.

## D009 — G2 storage and CPU embedding implementation, 2026-11-16

The user approved G2 from `d6f2dfb`, including local CPU weights for the previously
selected BAAI model. Work is isolated on `goal/g2-storage-ingestion`; no merge/push or
G3 work is authorized in this phase. No API/hosting cost is incurred.

Use SQLAlchemy Core with parameterized SQL and a new Alembic revision for the small
corpus; no extra ORM abstraction, vector service or graph engine is needed. Store
original JSON provenance as well as constrained relational fields. Make all corpus
rows immutable, import in one transaction under a per-document advisory lock, and
compare every conflicting row instead of updating frozen text or inspection status.
Keep unresolved diagnostics in a separate table with no destination and expose only
the 12 reviewed occurrences through a filtered verified-reference view.

Pin the FastEmbed registry's quantized ONNX artifact to an immutable repository
revision plus seven file checksums. Cached inference must fail closed offline.
The existing transitive `tokenizers==0.23.3` is now direct because token offsets are
part of the ingestion contract. Preserve every long source section using contiguous
480-token-bounded spans; store both chunk vectors and normalized token-weighted
section means, all 384 dimensions. This avoids silent truncation and retains G1
canonical rows/hierarchy without inventing new legal section identifiers.

Use English full-text GIN and exact pgvector cosine scans for independent G2 storage
probes. Do not implement hybrid ranking, ANN indexes or traversal prematurely.
Read-only Docker mounts supply frozen source/model cache; model weights and database
backups are excluded from Git/build context. Local host connections use IPv4 loopback
and bounded timeouts. Schema details, commands, actual verification and limitations
are recorded in [G2 verification](g2-verification.md).

## D010 — G3 retrieval and traversal, approved 2026-11-16

Push G2 normally and branch from its exact checkpoint. Reuse the existing SQLAlchemy,
FastEmbed, GIN and pgvector stack without new dependencies or migrations. Parameterized
websearch/identifier matches supply lexical ranks; maximum chunk cosine supplies one
dense rank per original section. Fuse one vote per method with RRF k=60 and full-ID
tie breaks. Keep canonical parent/child provisions distinct and diagnose overlaps.

Use exact equality against the frozen 12-occurrence inspection allowlist as well as
the verified DB view. Traverse directed references at most twice, return at most ten
additional relevant sections, and preserve downward containment as a separate path
step. Never borrow sibling/ancestor outgoing edges. Choose a deterministic canonical
route per result and expose suppressed routes/cycles as diagnostics. A 0.35 cosine
floor is an uncalibrated development setting, not confidence or entailment.

Expose this work as a backend service and read-only CLI; do not change final UI/API
contracts before G6/G7 or implement G4/G5 early. Actual results and limitations:
[G3 verification](g3-verification.md).

## D011 — G5 offline orchestration, approved 2026-11-18

Implement the roadmap graph with strict Pydantic state and explicitly scripted G0
mock responses. Preserve atomic claims as verbatim input spans, and return review
for ambiguous or incomplete decomposition. Use the G3 top five and up to ten
audited linked sections. Supply up to 3,000 code points per selection window,
preserving absolute offsets and reporting the full original section length.

Require each model-selected span to pass G4, and revalidate all final citations
on serialization. Keep model judgments bound to evidence IDs. Conflicting or
uncertain judgments require review. Insufficiency permits one query reformulation
per claim. Process claims sequentially, with separate results and retry counters.

Use the existing read-only service/CLI architecture for G5. A disposable spawned
process provides the hard wall deadline for blocking synchronous dependencies.
Keep HTTP run persistence and frontend work at their existing G6/G7 gates.
The existing provider guard remains disabled. Offline byte allocations and mock
call caps are separate from future approved provider token and spend accounting.
Full decisions, limitations and tests are in [G5 verification](g5-verification.md).

## D012 — G6 API and local review, approved 2026-11-21

Use the existing contracts with additive review history and fixture provenance.
Implement an explicit fixture adapter at the API boundary while G7 owns actual
LangGraph integration. Each nonempty line is one mock atomic claim. Exact demo
statements exercise three outcomes; unmatched text receives a labelled insufficient
fixture result. Source evidence is selected from Article 11(1) and checked through G4.
Use four additive PostgreSQL tables, immutable-row triggers and append-only reviews.
Keep review writes disabled by default and enable them only in the local demo.
Use a same-origin Next proxy and preserve provider zero-call defaults.

## D013 — G7 integrated offline execution, approved 2026-11-21

Replace the production fixture submission path with the existing isolated G5
LangGraph and G3/G4 dependencies. Keep the hosted LLM explicitly mocked through
a visible scenario choice, with conservative default insufficiency. Derive source
selections from actual tool windows. Preserve model judgments separately from
quotation integrity. Account/model entitlement remains separate provider work.

Extend the G6 relational tables through Alembic. Reserve an idempotent running UUID,
persist complete validated outputs atomically and permit one terminal transition.
Preserve claim offsets, retries, attempts, trace, usage and original suggestions.
Include containment steps separately from the two legal hops in API paths and
revalidate persisted provenance against the frozen audit. Restore saved results
from a URL run ID. Keep development feature work frozen after G7, pending G8
evaluation approval. Evidence and limits are documented in the G7 report.

## D014 — GroqCloud preferred provider, approved 2026-11-28

Owner has Groq access but cannot use OpenAI API credits. Prefer GroqCloud (not
xAI Grok), primary `openai/gpt-oss-120b`, explicit alternative `openai/gpt-oss-20b`,
base `https://api.groq.com/openai/v1`, private `GROQ_API_KEY`. Keep the historical
OpenAI adapter disabled and mock application mode available. Use a Chat Completions
adapter with shared strict-schema preparation and original Pydantic validation.
Provider tools remain separate from LangGraph tool calls. No fallback, live sender,
paid calls, account upgrade or benchmark inference is enabled in G8-B1. Documentation
compatibility and fake-transport graph verification do not establish account access
or legal accuracy. See `providers.md` and the G8-B1 section of `g8-verification.md`.

## D015 — Return to OpenAI, approved 2026-11-30 (offline only)

Owner now reports approximately $5 OpenAI credits and prefers `gpt-6.1-sol`.
Reuse the earlier Responses strict-schema builder, low effort (confirmed in current
official documentation), local FastEmbed, graph tools and deterministic G4 checks.
Preserve Groq integration/history and never reuse its authorizations. Main live flag
stays false. A separate fake-only OpenAI adapter/ledger has three requests maximum,
zero retries/concurrency one, durable pre-dispatch reservations and a $0.20 ceiling.
Reserve conservative cache-write-inclusive input cost, no discounts or paid tools.
Fresh verified credit balance, account access and a separately approved OpenAI
sender/allocation are prerequisites for any live diagnostic. First propose one
Article 11 decomposition only; a complete workflow needs another authorization.
See `g8-openai-migration.md` for exact caps, sources and verification limitations.

## D016 — Scoped full OpenAI workflow experiment, offline preparation 2026-12-02

Keep the main application mock-only. Use an isolated local CLI for one claim with
normal LangGraph decomposition, G3 audited retrieval, G4, model assessment and
shared PostgreSQL storage/read validation. No saved diagnostic output or mock
client is substituted in hosted execution. Three calls maximum, no reformulation
only for this trial, zero HTTP retries, low effort and $0.20 ceiling. Proposed
45-second HTTP / 360-second scoped worker and response-end 65-second pacing must
be reviewed as part of a new exact-manifest execution authorization. Original
normal/diagnostic deadlines remain unchanged. Provider details retain only token
counts, not hidden reasoning. Owner-reported account caps fit declared usage;
remaining credit/daily headroom still require fresh proof. Preserve the unapproved
v1 draft and use v2 after tightening hosted test-injection guards. See
`g8-openai-workflow-preparation.md`. No live call or G9 work is authorized here.


## D017 — Final normal hosted integration and sequential benchmark policy

Owner approved final MVP completion, superseding the prior presentation schedule.
Reuse G5/G3/G4/G7 and the existing Responses protocol; no second model workflow.
Hosted API uses 202/saved-run polling to avoid proxy timeouts. General 1–5 atom
policy permits one evidence-driven reformulation each, up to 26 calls, 45-second
HTTP/300-second isolated worker, zero HTTP retries/fallback, concurrency one.
The 1,024 provider completion cap remains independent of G5's 8,192-byte JSON guard.
Decomposition/reformulation allocation ceilings rise from the tiny diagnostic's
2,048 to 4,096 to accommodate normal 1,500-character production input; selection
24,064/assessment 7,168 remain unchanged. Required evidence is never pruned to fit.

A shared exclusive/fsynced session journal and OS project lock serve web and
benchmark execution; owner digest-bound fresh credit/quota/pricing confirmation
is separate from preparation. Reserve actual serialized input bound per call,
settle known conservative usage, retain unknown reservations and stop. Do not
reserve all twenty worst cases in advance or infer the remaining balance. Replace
fixed 65-second gaps only in this new policy with 65-second rolling admission
below 90% of confirmed limits, further restricted by safe numeric provider headers.
No old trial policy, historical grant, dataset or corpus is rewritten.

The general benchmark runner uses normal API contracts, human-frozen datasets,
claim text only, original-input top-five probe and independent saved G4 checks.
Fake tests have separate identity/dispatch namespaces and cannot produce final
real-model metrics. CV-11–15 revisions remain explicitly unapproved drafts; actual
humans supply judgments. All new hosted dispatch remains disabled pending owner
approval. See `hosted-application.md`, `evaluation.md` and final verification.


## D018 — Explicit alternative annotation provenance, owner approved 4 December 2026

Teammates are unavailable. Preserve the original independent-human-v2 protocol,
forms and declarations; do not falsely satisfy them. Implement a separate
ai-assisted-human-validated-v1 workflow: two source-only blind AI candidates,
preferably different families, then actual owner source inspection and approval
of all twenty cases. Record exact identities/context and raw/prompt/review hashes;
no automatic consensus approval. Final provenance explicitly denies independently
human-generated gold. Shared deterministic G4/paths/groups and scorer equations
remain strict. A separate exact-checksum owner dataset-adoption record is required
before freezing the already-proposed CV-11–15 revision. No material revision,
actual reviewer response, owner judgment or financial grant is fabricated.
Existing normal OpenAI app/production prompts/retrieval/quotations/policies remain
unchanged. No paid request, benchmark, push or CI change. See
`g8-ai-assisted-protocol.md` and `evaluation/review-ai-v1/README.md`.


## D019 — Advice acceptance and three-case versioned revision, 4 December 2026

Owner accepts A's old CV-03 NEEDS_REVIEW, CV-16 CONTRADICTED and CV-14
SUPPORTED/non-qualified-multi-hop recommendations, expressly without independent
source-inspection/READ attestations. Record that limited acceptance separately,
not as final gold, case approval or adoption of replacement wording. Prepare
proposed-v3 changing only those three claims; preserve all original versions and
reviews. Keep 6/4/5/5 as selection intentions, never force reference answers.
Reuse the seventeen unchanged review pairs only with original source/claim/row
lineage and context metadata; obtain two fresh three-case fragments in blind
contexts. No false fresh twenty-case identity, rewritten review checksum or
completed owner approval. Full-form freezing stays blocked until actual fresh
reviews, lineage-aware consolidation, owner inspection and exact-version adoption.
No production prompt/runtime changes, paid requests, freeze, push or CI change.
See g8-three-case-revision.md and evaluation/review-ai-v3-delta/README.md.


## D020 — Original-batch review lineage, 4 December 2026

Owner authorizes consolidating 34 historical judgments plus six actual fresh v3
judgments, not a fictional new twenty-case conversation. Reuse ai-assisted v1
validators with explicit fragment IDs and a two-batch lineage bundle; each selected
row binds its original full candidate object, source, judgment and raw hashes.
Preserve each batch's actual model/context/time; B's historical Gemini and fresh
Anthropic identities must remain distinct. Final owner validation/adoption and
freeze remain mandatory; no false READ or human-authorship claim. Ordinary
independent-human and old single-context frozen formats remain valid/strict.
Purely AI-annotated exploratory evaluation is explained as a possible separate
method deviation only; it is neither adopted nor enabled. No paid execution grant.
See g8-v3-consolidation.md and g8-final-benchmark-execution.md.


## D021 — Owner-selected exploratory AI-only reference protocol, 4 December 2026

Owner explicitly adopts proposed-v3 and chooses source-grounded dual-model
AI-annotated exploratory evaluation because human validation is impractical.
Preserve independent-human-v2 and ai-assisted-human-validated-v1 unchanged; do
not fake READ, human review or gold. New dual-model-ai-exploratory-v1 requires
valid original AI reviews/lineage, strict source/group/audited-path checks, explicit
AI-only source adjudication and actual owner method/candidate instruction.
Reference provenance is ai_annotated_exploratory_not_human_validated.

CV-10 is conjunction. CV-12 uses Annex IV item 5 and Article 9(2) as necessary
groups; Article 11 is context because Annex IV's own introduction already identifies
that documentation. Retain the exact header as context and all original contrary
three-group opinions. This source-grounded decision predates model predictions;
no evidence, leaf ID or production prompt is tuned to anticipated scores.

Freeze before evaluation, label the unchanged scorer's accuracy arithmetic as
AI-reference agreement, and disclose unmet human-reference criteria. Prepare
three ungranted bounded manifests ($1.00 each/$3.00 aggregate); $2.00 contingency
is not authorized. Paid execution still needs separate exact-manifest approval
and account preflight. No new human identity, third independent model, current
credit query, metric result, provider request or financial grant is invented.


## D022 — Honor benchmark safety stop, 5 December 2026

Owner authorizes three exact manifests, maximum $3.00 aggregate, with fresh account
minimums and explicit stop on any safety failure. Four HTTP-200 OpenAI requests
execute in batch 1. CV-01 completes; CV-07 fails decomposition_offsets_invalid
after schema/Pydantic acceptance. Source offset validator also checks ordering
and input coverage; specific failed subcondition is not retained.

Stop all batches, close all scopes including unused batch 2/3, restore mock mode
and preserve failed/missing cases. Do not retry, create replacement allocations,
spend contingency, tune prompts/references or fix the evaluated system mid-study.
Export unchanged twenty-case scorer counts as explicitly PARTIAL diagnostics;
18 missing cases are not observed wrong model answers. All four actual calls have
known accounting, while scorer cohort coverage remains incomplete. Original code
92c499c and frozen references remain the evaluated version. Any next live decision
follows owner review of the generic span/coverage failure, not a silent reset.
