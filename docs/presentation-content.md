# ClaimVeritas — presentation outline and speaker notes

No date-based scheduling applies. Suggested 8-minute talk plus a
2–3-minute demonstration/Q&A. Open the [local measured slides](../evaluation/results/admission-v3/presentation.html) for the results segment.
Assign speakers with the team; no individual assignment is invented here.

## 1. Problem (40 seconds)

**On slide:** Regulatory claims are difficult to check across long provisions,
exceptions and cross-references. Fluent AI answers can lack traceable evidence.

**Say:** “We focus on making an answer inspectable: which official words, in which
edition and section, support or contradict a particular assertion? The system is
research decision support, not legal advice or compliance certification.”

## 2. Scope and solution (40 seconds)

**On slide:** One frozen original English EU AI Act subset; claim decomposition;
hybrid retrieval; checked reference paths; exact quotations; verdict and review.

**Say:** “We index 15 articles and five annexes as 347 hierarchical sections.
The archive contains the full publication, but the indexed subset is partial.
We do not claim to answer every question about the Act or current consolidated law.”

## 3. Architecture (60 seconds)

Use this actual Mermaid source, or the fuller diagram in `architecture.md`:

```mermaid
flowchart LR
  UI[Next.js workspace] --> API[FastAPI]
  API --> G[Bounded LangGraph workflow]
  G --> R[G3 lexical + semantic retrieval / RRF]
  R --> DB[(PostgreSQL / pgvector)]
  G --> T[Audited references: at most 2 hops]
  T --> DB
  G --> Q[G4 exact quotation verification]
  Q --> DB
  G --> M[Structured model adapter]
  M --> OFF[Default UI: offline scripted model]
  M -. Owner-authorized bounded normal workflow .-> OA[OpenAI gpt-6.1-sol / low]
  G --> SAVE[Validated verdict + persistence]
  SAVE --> DB
  DB --> H[Read-only historical API + Next.js view]
  UI --> REV[Append-only local review]
  REV --> DB
```

**Say:** “FastEmbed runs locally on CPU, producing 384-dimensional vectors. OpenAI
is used for structured language-model operations, not embeddings. Fresh hosted
execution is implemented in the normal UI but requires a separately authorized
bounded session. Default UI submissions remain explicitly mocked.”

## 4. What is agentic? (60 seconds)

**On slide:** Decompose → retrieve → follow audited links → select spans → verify
→ assess → decide; conditionally reformulate once or route to review; terminate.

**Say:** “One explicit LangGraph state machine coordinates model outputs and
deterministic tools. The model selects spans and can reformulate queries; Python
enforces allowed transitions, references, budgets and final verdict rules. This is
bounded orchestration, not an autonomous multi-agent swarm. Tool calling is controlled
by the graph rather than unrestricted model-generated code.”

Distinguish **one optional query reformulation per atom** from **zero automatic
HTTP retries**. The accepted live diagnostic disabled reformulation to stay within
its three-call authorization. That does not establish live retry-path performance.

## 5. Trust boundary (60 seconds)

**On slide:** Exact source quotation integrity **is different from** legal entailment.

**Say:** “G4 checks the specified stored section, maps harmless normalization back
to original characters, returns exact offsets and rereads provenance before saving
or showing a citation. Fabricated or misattributed text is rejected. This does not
prove that the quotation supports the legal conclusion. Interpretation can still
be wrong, so uncertainty/conflict and reviewer decisions stay visible.”

## 6. Recorded real OpenAI engineering result (70 seconds)

**Exact user input (an assertion, not the displayed official quotation):**

> The technical documentation of a high-risk AI system shall be drawn up before that system is placed on the market or put into service.

**On slide:** SUPPORTED; one unambiguous atom; 3 HTTP 200 calls; two G4-checked
Article 11 paragraphs; PostgreSQL save and independent read-back.

| Recorded measure | Actual result |
|---|---:|
| Input / output tokens | 3,569 / 596 |
| Total tokens | 4,165 |
| Reasoning, already included in output | 333 |
| Estimated standard cost | $0.013098 |
| API latencies D / S / A | 8.203 / 9.922 / 6.453 s |
| End-to-end, including deliberate 65-second gaps | 167.211 s |

**Say:** “This is one authenticated engineering milestone, not benchmark accuracy.
We display its actual immutable saved result today, with no new model call.”
Show the full original paragraphs in `/presentation`, not a model paraphrase:
Article 11 `[146:1330]` supports, `[1352:1748]` is context. The user input omits
wording present in the source, including the update obligation; do not conflate them.
Exact text files are in `presentation-assets/verified-quote-1.txt` and `-2.txt`.

## 7. Live local demonstration, offline models (60 seconds)

Switch to the main workspace and explicitly announce the mock mode. Show input,
loading, real source evidence, saved URL and a review on a **new rehearsal record**.
Explain that reviewer overrides append history and preserve the machine suggestion.
Return to the authentic historical page; it has no reviewer editing controls.
Use the tested runbook, not an unapproved fresh provider call.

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

## Historical recovery-v2 measurements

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

## Closing slide

Show the saved results in mock mode. Explain why exact source quotations and legal entailment are evaluated separately. CV-07, which failed in the earlier pilot, completed and agreed with the contradicted reference in this cohort. CV-11 and CV-12 matched the multi-hop reference verdicts but fell short of the required evidence groups and audited paths. CV-14 returned NEEDS_REVIEW for a supported reference. CV-16 returned CONTRADICTED for an insufficient-evidence reference. The reference concerns evidence available in the frozen subset. A reference verdict match and complete multi-hop support are scored separately.

Record and play back the 3–5-minute demonstration, capture independent-machine startup evidence or disclose its absence, then complete team/supervisor review and final submission. Release tagging and publishing require the owner’s decision.
