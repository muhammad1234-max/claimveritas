## Admission-v3 measured evaluation

20/20 saved, 20 valid completions, 0 failed and 0 unexecuted. This cohort follows the partial pilot, passage-offset correction, partial recovery-v2 run and generic admission/transport corrections. All twenty scheduled cases were bound to the same implementation, frozen references and scoring rules. Earlier partial-run predictions contributed zero observations.

| Measure | Observed | Proposal target | Comparison |
|---|---:|---:|---|
| Verdict agreement with AI references | 15/20 (75.0%) | ≥70% | Met |
| Initial retrieval hit@5 | 15/15 (100.0%) | ≥75% | Met |
| Insufficient-evidence recall | 2/5 (40.0%) | ≥80% | Below target |
| Quotation integrity | 30/30 (100.0%) | ≥100% | Met |
| Tool execution success | 106/106 (100.0%) | ≥90% | Met |

Micro retrieval recall@5 was 17/22 (77.3%), with macro recall 85.6%. Multi-hop necessary-evidence coverage was 0/5 (0.0%). The review rate was 3/20 (15.0%) and abstention was 5/20 (25.0%). Measured worker latency was 25.371 seconds at p50 and 35.993 seconds at p95.

64 requests used 57,258 known input and 6,631 known output tokens. Standard usage-derived expenditure was $0.180826. Conservative settlement was $0.352600, with 0 unknown requests and $0.000000 outstanding.

The frozen references were produced by two AI reviewer tracks and AI-assisted adjudication. They have no independent human validation. Shared model-family bias, development exposure and a sample of twenty limit generalization.

[Actual case outcomes and charts](../evaluation/results/admission-v3/README.md)

## Earlier engineering questions and historical measurements

## Recovery benchmark measurements

10/20 saved, 9 valid completions, 1 failed and 10 unexecuted. This recovery cohort used the normal OpenAI workflow after a generic correction to derive claim offsets from unique exact passages. All twenty scheduled cases were bound to the same implementation, frozen references and scoring rules. Earlier partial-run predictions contributed zero observations.

| Measure | Observed | Proposal target | Comparison |
|---|---:|---:|---|
| Verdict agreement with AI references | 7/20 (35.0%) | ≥70% | Below target |
| Initial retrieval hit@5 | 8/15 (53.3%) | ≥75% | Below target |
| Insufficient-evidence recall | 0/5 (0.0%) | ≥80% | Below target |
| Quotation integrity | 17/17 (100.0%) | ≥100% | Met |
| Tool execution success | 54/54 (100.0%) | ≥90% | Met |

Micro retrieval recall@5 was 9/22 (40.9%), with macro recall 46.7%. Multi-hop necessary-evidence coverage was 0/5 (0.0%). The review rate was 2/20 (10.0%) and abstention was 1/20 (5.0%). Measured worker latency was 18.011 seconds at p50 and 29.049 seconds at p95.

28 requests used 24,126 known input and 3,660 known output tokens. Standard usage-derived expenditure was $0.084852. Conservative settlement was $0.157230, with 0 unknown requests and $0.000000 outstanding.

The frozen references were produced by two AI reviewer tracks and AI-assisted adjudication. They have no independent human validation. Shared model-family bias, development exposure and a sample of twenty limit generalization. [Case results, confusion matrix and figures](../evaluation/results/recovery-v2/README.md)

## Earlier engineering and pilot Q&A

# Technical Q&A — answers grounded in the current implementation

## Current exploratory evaluation answers — 4 December 2026

**Are these human-validated gold labels?** No. We transparently selected frozen,
source-grounded dual-model AI-annotated exploratory references. No human READ or
legal approval was fabricated. Original human-reference requirements remain unmet.

**What does benchmark agreement mean?** Agreement of the unchanged application
with AI-created labels. It is useful descriptive engineering evidence, with shared
family/training-data and correlated-error risks; it is not independent legal accuracy.
Actual twenty-case scores remain pending until separately authorized execution.

**How independent were reviewers?** Separate source-only contexts are declared.
A reports GPT-6.2; B reports Gemini for seventeen cases and Claude for three fresh
revisions. We preserve exact batch metadata; we do not authenticate conversation
histories or pretend the coding assistant is a third independent reviewer.

**Did you select easier evidence to improve scores?** No benchmark prediction
was consulted for adjudication. CV-12's two required groups follow the complete
Annex IV introduction and Article 9; Article 11 is retained as context. Original
three-group opinions remain embedded. Specific leaf IDs, original text and audited
paths stay fixed before inference. Production prompts/retrieval are not tuned.

**Does path traversal prove multi-hop reasoning?** No. Each final case states why
origin alone and target alone cannot settle the proposition; scoring checks
necessary assessed evidence-group coverage, not the presence of a traversed edge.

**Has the ordinary real web application worked?** Yes, the separately authorized
normal frontend/API/OpenAI/G3/G4/PostgreSQL run on 3 December passed all three stages
and read-back. Its grant is closed; default mode is mock and the saved result can
be opened without new inference. No fresh call is authorized for a viva.

**What prevents runaway spending?** Three prepared manifests at $1.00 each, at
most $3.00 aggregate; per case $0.30/26 requests; zero HTTP retries/fallback, one
worker, bounded reformulation, durable reservations before dispatch and known
usage settlement. Unknown usage/budget/schema/provider/deadline failure stops.
Approximate remaining $2.00 is not spending permission.

**What remains for completion?** Owner execution approval/account preflight, actual
twenty-case results and failure analysis, final figures/report/recording and
release/submission. Independent machine proof or its absence and the reference
method deviation must be disclosed. Older checkpoint answers below are historical.


**Why LangGraph?** It makes the allowed states, conditional retry/review routes and
termination explicit. Pydantic validates intermediate state; limits bound steps,
tools, model calls and wall time. A graph is not itself evidence of better accuracy.

**Why lexical and semantic retrieval?** PostgreSQL full-text search and legal-ID
recognition help exact terminology/identifiers. CPU embeddings help alternate wording.
Neither guarantees relevance. G3 keeps separate rankings and combines them deterministically.

**What is Reciprocal Rank Fusion?** For a section, add `1/(60 + rank)` for each
ranking in which it appears, then sort by score with stable-ID tie breaking.
Duplicates get one vote per method. These scores are ranks, not probabilities or confidence.

**Why PostgreSQL/pgvector?** One local database stores source provenance, vectors,
references, runs, evidence and append-only review history. The small 347-section /
375-chunk corpus does not require a separate vector DB or approximate index.
Semantic search uses cosine distance over stored chunks and returns original sections.

**Which embeddings?** FastEmbed `BAAI/bge-small-en-v1.5`, pinned ONNX/cache, CPU,
384 dimensions. Local embeddings remain unchanged when hosted providers change.
Long sections have traceable chunks; quotations come from complete stored source text.

**How are references traversed?** Only twelve explicitly audited occurrence IDs,
with direction and provenance, at most two reference hops and ten additional sections
per claim. Downward containment connects roots/children; it is not a new legal edge.
Cycles/duplicate paths are bounded. 112 unreviewed candidates and 57 diagnostics
cannot silently become trusted edges.

**Does reaching Article 9 prove multi-hop reasoning?** No. The accepted run reached
it through Annex IV, but its final citations were direct Article 11 evidence.
Genuine multi-hop evaluation needs independently qualified, jointly necessary premises,
correct assessment and verified final evidence—not merely a traversed path.

**How are hallucinated quotations prevented?** G4 checks an explicitly identified
stored section, preserves character mappings for narrowly defined whitespace/quote-mark
normalization and returns the original slice. It rejects fuzzy/semantic matches,
wrong sources, ambiguous occurrences and bad offsets. Serialization and read-back
recheck source/provenance. Frontend renders returned strings rather than UTF-16 slicing.

**Can G4 prove the legal conclusion?** No. It proves that particular words occur
at particular offsets in the pinned source. Entailment, applicability, exceptions
and completeness require separate assessment and human scrutiny. It is not certification.

**What are the verdicts and confidence?** SUPPORTED, CONTRADICTED,
INSUFFICIENT_EVIDENCE and NEEDS_REVIEW. Assessment confidence is qualitative
`adequate` or `uncertain`, not a calibrated probability. Conflict/uncertainty and
invalid processing route to review rather than a confident answer.

**What happens with insufficient evidence?** Normal G5 can reformulate once per
atomic claim and retrieve again; it then terminates with insufficiency/review as
appropriate. Missing evidence is not contradiction. The accepted live trial used
zero reformulations under its distinct three-request authorization.

**What makes this agentic rather than ordinary RAG?** Decomposition, explicit
multi-stage tool orchestration, audited traversal, model span selection, deterministic
verification, conditional reformulation and review routing. Python controls the
graph; there is no autonomous swarm or arbitrary model-executed SQL/code.

**Why OpenAI instead of Groq?** Both adapters and historical experiments remain.
The owner obtained OpenAI credits and selected `gpt-6.1-sol`; its strict Responses
workflow completed one authorized end-to-end run. Groq low-reasoning decomposition
also succeeded historically. We have no comparative provider accuracy benchmark
and do not claim one is universally better. There is no automatic provider fallback.

**What does the frontend execute?** Default mode uses explicit scripted assessments
with actual G3/G4 and persistence. The newly integrated normal OpenAI mode uses
that same workflow for 1–5 atoms and one optional reformulation each, but remains
disabled until a fresh bounded owner-approved session. It has been verified with
fake HTTPS; a new real web smoke still needs separate authorization. `/presentation`
reads the original successful hosted run and never dispatches a model request.

**How do you measure accuracy?** Against frozen, independently annotated/adjudicated
human references. The 20-case scorer includes failures in denominators, reports
retrieval hit/recall@5, insufficient recall, quote/tool integrity, review/failure
rates, usage/cost/latency and descriptive intervals. Human labels are incomplete;
we do not have a final accuracy percentage. One supported case is not 100% accuracy.

**How are cost and failures controlled?** Hosted experiments require separate
digest-bound single-use grants and durable per-request reservations. No HTTP retries
or fallback; concurrency one. Provider/schema/usage/budget/deadline failures stop
safely and remain recorded. Timeouts do not authorize re-dispatch of consumed grants.
Main Compose blocks hosted calls; current credit/headroom must be freshly checked
before any separately approved new experiment. Dashboard budget warnings are not hard caps.

**Can the user change the machine verdict?** A local reviewer appends an override
and note; the original machine verdict remains. This local/student workflow has
no production authentication or multi-user access controls. We demonstrate reviews
on a new mock rehearsal run, not on the protected real-provider milestone.

**Why 167 seconds for one simple claim?** The three model requests totalled
24.578 seconds, with deliberate ≥65-second response-end spacing between calls
under the experiment's approved safeguards. It is not an unpaced latency benchmark.
Loading the saved result today does not repeat those model requests.

**What if the API/network fails during presentation?** Read the cached historical
JSON and actual screenshots, explicitly labelled as snapshots. Current local mock
mode needs no internet after images/model cache are prepared. Do not improvise a
paid request, fake a response or delete the database volume.

**Main limitations?** A partial original edition, limited audited edge set,
model-dependent legal interpretation, small non-held-out/unadjudicated benchmark,
only one complete real-provider success, and a local MVP rather than production SaaS.
Normal hosted UI and the general runner are implemented/tested offline; their new
paid execution, human gold, final metrics and independent-machine rehearsal remain open.


**How is normal web latency bounded?** Hosted POST creates a saved running UUID
and returns HTTP 202. The browser polls GET state, with short read timeouts, instead
of holding a long HTTP request. The same isolated worker has a 300-second hard cap;
provider requests have 45-second deadlines. Closing/reloading does not authorize
another run. A 65-second rolling rate-admission policy replaces the old experiment's
fixed gaps only when confirmed account limits fit; it is not a bypass of quotas.

**How can the benchmark fit limited credit?** Reserve the actual serialized request
bound plus completion cap, settle known conservative usage, retain unknown reserves
and stop on limits. Admit cases sequentially under a cumulative session cap, rather
than requiring all twenty worst-case reserves up front. Actual cost varies by atom
count/reformulation/context. The proposed initial $3.20 envelope is conditional on
fresh owner credit and separate staged authorization, not a guarantee or expenditure.


## Actual benchmark stop — 5 December 2026

**Did the twenty-case benchmark finish?** No. CV-01 passed the real pipeline and
CV-07 failed decomposition offsets; all execution stopped, eighteen were not run.
We did not retry, change prompts or select favorable replacements.

**Was OpenAI unavailable?** No. All four requests returned HTTP 200 and known usage.
CV-07 passed JSON/schema/Pydantic, but the deterministic span/coverage contract failed. Bounds, ordering, verbatim
equality and full coverage share this diagnostic; the rejected text was not retained.

**Why stop on HTTP 200?** Transport success does not establish application-level
validity. Deterministic checks reject malformed attribution/offsets and the explicit
experiment policy stops further spending. The safe failed route is NEEDS_REVIEW,
not a legal conclusion. All three scopes were closed and mock mode restored.

**What do the graphs mean?** Explicitly partial diagnostics: 1 valid completion,
1 failure, 18 NOT_EXECUTED. The raw twenty-case 5% agreement is an incomplete
fixed-denominator count, not an estimate of legal accuracy across twenty completed
cases. One quote and four graph tools passed their checks.

**How much did it use?** Four calls, 1,853 input/428 output/2,281 total tokens,
239 reasoning included in output; $0.007986 standard estimate, $0.013545 conservative
settlement, no unknown/reserve balance. We did not query an invoice/account balance.

**What comes next?** Reviewed OFFLINE generic offset-handling investigation, then
a new owner decision for any changed/versioned live experiment. No stopped scope
can be reset; no independent human-gold or full benchmark claim is made.
