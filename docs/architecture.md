# ClaimVeritas architecture — final integration

The default local workspace uses explicit scripted mock assessments. The optional
owner-authorized OpenAI workspace uses the **same** G5 graph, G3/G4 tools and G7
persistence. A separate read-only historical view preserves the accepted real run.
Normal hosted mode passed its separately authorized real web smoke on 3 December.
Its grant is closed; new hosted execution still requires a scoped owner approval.

```mermaid
flowchart TD
  UI[Next.js: explicit mode and model] --> API[FastAPI validation]
  API --> ADMIT[Local owner session / durable request and spending admission]
  ADMIT --> GRAPH[Isolated bounded G5 LangGraph]
  GRAPH --> MODEL[Mock or OpenAI Responses strict schema]
  GRAPH --> G3[G3 FTS + CPU FastEmbed + pgvector + RRF]
  G3 --> DB[(PostgreSQL)]
  GRAPH --> REF[Only 12 audited references / up to 2 hops]
  REF --> DB
  GRAPH --> G4[G4 deterministic original quotation checks]
  G4 --> DB
  GRAPH --> SAVE[Deterministic verdict / G4 recheck / persistence]
  SAVE --> DB
  API --> POLL[202 UUID / saved-state GET polling]
  POLL --> UI
  UI --> REVIEW[Local append-only review]
  REVIEW --> DB
  BENCH[Bounded benchmark client / claim text only] --> API
  HIST[Historical presentation GET] --> READ[Fixed accepted UUID / read-only G4 checks]
  READ --> DB
```

```mermaid
flowchart LR
  D[decompose 1-5] --> R[retrieve]
  R --> F[follow audited references]
  F --> Q[select spans and G4 verify]
  Q --> A[assess verified evidence]
  A --> V[deterministic decision]
  V -->|weak evidence; retry_count 0| RE[reformulate once]
  RE --> R
  V -->|adequate| C[finish claim]
  V -->|conflict / uncertainty| H[mark review]
  R -->|failure| H
  Q -->|failure| H
  A -->|provider / validation failure| H
  H --> C
  C -->|next atom| R
  C -->|all atoms processed| END[finalize / G4 check / persist]
```

No second agent pipeline, job queue, vector database, streaming or production auth
was introduced. Hosted POST returns a running UUID quickly; browser GET polling
avoids multi-minute frontend/proxy requests. One worker at a time, 45-second HTTP,
300-second hard process deadline, at most 26 calls/80 graph steps, one optional
query reformulation per atom, no HTTP retries/fallback. Financial/rate/session
bounds may stop earlier. See [operating policy](hosted-application.md).

Strict schemas, Pydantic and original claim offsets are checked independently.
All persisted/displayed source quotations pass deterministic G4 and exact audited
path validation. The LLM explanation is not the source quotation; integrity is not
proof of legal entailment. Offsets are Unicode code points, end exclusive.

The normal mode endpoint distinguishes live, scripted mock and explicitly injected
fake HTTPS tests. Hosted results omit mock scenario metadata. The historical viewer
uses the fixed accepted UUID, read-only controls and original usage; no grant or
worker executes on refresh. Groq and consumed experimental records remain intact.

G8 human gold, genuine multi-hop qualification and paid twenty-case metrics remain
open. G9 final evaluated report/recording/release is not declared complete. There
is no current date-based scheduling. Existing detailed module boundaries follow.

## G2 storage boundary

`app.ingestion.snapshot` validates all frozen G1 bytes before persistence.
`app.ingestion.embeddings` validates the pinned model cache, partitions long sections
into lossless token-bounded spans, and runs FastEmbed on CPU. `app.ingestion.storage`
maps provenance, imports atomically, and compares every immutable row on reuse.
`scripts/corpus_db.py` supplies explicit preparation/import/check/diagnostic commands.

Alembic `0002_corpus_storage` owns seven tables and the filtered
`verified_section_references` view. Diagnostics have no target FK; unreviewed
candidates never enter that view. G3 reads this view against the frozen audit allowlist.
One source section remains one stable row, including long roots and their children.
Separate chunk vectors preserve all input text; normalized token-weighted means
provide a 384-dimensional vector per section. There is an English GIN index and
exact cosine SQL for storage sanity probes; no approximate index is needed.

## G3 retrieval boundary

`app.retrieval.repository` validates the G2 snapshot and runs parameterized lexical
and chunk-cosine SQL. `ranking` recognizes explicit identifiers and performs RRF
(k=60). `service` exposes independent rankings, a <=40 candidate pool, default top
five and separately ranked reference additions. `traversal` follows the 12 frozen
inspected occurrences only, <=2 legal hops and <=10 additional sections, with
explicit downward containment steps and visited sets. `scripts/retrieve.py` runs
these interfaces in a read-only repeatable-read transaction with bounded SQL time.

No stored rows or embeddings change. No quotation/verdict is asserted by retrieval.
Full contracts, ranking choices,
sample paths and known recall limitations are in [G3 verification](g3-verification.md).

## G4 quotation boundary

`app.verification.quotes` maps normalized matches to half-open Unicode code-point
offsets. `QuoteVerifier` binds an explicit section ID or G3 hit to a PostgreSQL
row and checks it against the pinned snapshot. Its `serialize` method rereads
the row, rebuilds the citation and rejects discrepancies before returning evidence.
The read-only CLI uses this path for regulatory text. The standalone fixture
preview checks its own synthetic source before rendering a quote block. Current
run persistence, saved API reads and the historical view call the backend serializer.
See the [G4 rules and verification evidence](g4-verification.md).

## G5 workflow boundary

`app.workflow.schemas` defines validated graph state and model outputs.
`nodes` implements decomposition, retrieval, traversal, source-span selection,
assessment, routing, reformulation, review and final source revalidation.
`graph` compiles the explicit LangGraph edges. `tools` adapts G3/G4 without
changing their storage or trust policies. `offline` opens read-only database
dependencies with the cached encoder and G0 mock model. `runner` contains
synchronous execution in a spawned process with a parent-enforced wall deadline.

The graph handles each atomic claim in input order. Only insufficient evidence
can lead to one alternative query. Conflict, uncertainty and invalid model/tool
output route to review. Final evidence passes G4 serialization again.
The returned internal report includes attempt rankings, original citations and
observable trace events. `scripts/run_workflow.py` exercises that path with JSON
mock scenarios. Current G7 HTTP integration retains the process/deadline boundary
and source revalidation. The [G5 report](g5-verification.md) records state fields,
node contracts, the transition diagram, failure behavior and measured checks.

## G6 application boundary

The historical G6 implementation uses a same-origin server proxy to the FastAPI
fixture adapter; current G7 submissions use the workflow service described below.
PostgreSQL stores runs, ordered atomic results, complete G4 evidence proofs and
append-only reviewer decisions. The API revalidates quotations against the pinned
source on writes and reads. The responsive client renders individual outcomes,
original quotations, direct official links and review history. Local reviewer
writes require an explicit setting and approved loopback browser origin.
The historical G6 adapter remains for regression compatibility.

## G7 integrated execution boundary

The production API constructs `WorkflowService`, which reserves a running UUID,
uses the G5 isolated worker with shared real corpus dependencies, and finalizes
source-validated results in one transaction. Original text, retries, attempts,
rankings, full reference/containment paths, trace and usage survive persistence.
G4 proofs and audited path occurrences are rechecked on every saved result read.
Run transitions are guarded by migration `0004_workflow_runs`.

The explicit offline model scenario controls mock judgment behavior. It selects
offsets solely from actual retrieved windows. The default insufficiency route
performs at most one retry. The UI retains run IDs in the URL, restores saved
results on refresh and displays runtime and call counts. Interrupted reservations
expire on read. Per-process admission and request IDs bound concurrent/duplicate
work. Full contracts, trace examples, failure handling and test evidence are in
[G7 verification](g7-verification.md).


## Frozen exploratory references are outside inference

```mermaid
flowchart LR
  AI[Two source-only AI review tracks] --> ADJ[Source-grounded AI adjudication]
  SOURCE[Frozen original source / strict spans / audited paths] --> ADJ
  ADJ --> REF[Frozen AI-only exploratory references]
  CLAIM[Original claim text only] --> RUN[Existing bounded normal application]
  RUN --> SAVED[Saved actual results / receipts / G4 read-back]
  SAVED --> SCORE[Read-only deterministic scorer]
  REF --> SCORE
  SCORE --> OUT[Tables / SVG charts / limitations]
```

No reference label, gold ID or adjudication note flows into the model workflow.
The selected protocol is dual-model-ai-exploratory-v1; it does not create human
source inspection or independent legal gold. Production prompts/retrieval/G4 and
verdict logic are unchanged. See evaluation/exploratory-v1/README.md.
