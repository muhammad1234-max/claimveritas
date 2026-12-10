# ClaimVeritas presenter script

Main sequence: 14 slides. Optional viva: slides 15–23. Speaker notes in the PPTX contain the same cues and sources.

## 1. ClaimVeritas

Suggested time: 25 seconds.

Good morning. We are presenting ClaimVeritas, our Agentic AI semester project. We built it to make a regulatory answer inspectable: you can see the claim, the source passages and the steps behind the verdict. We will explain the bounded agent, show a genuine saved OpenAI investigation and report our complete twenty-case exploratory evaluation. We will also be explicit about what the quotation checker guarantees and where the model still falls short.

Sources: docs/ClaimVeritas Revised Proposal.docx, cover and section 8.1; plan.md, project header and team responsibilities

## 2. A regulatory answer needs inspectable evidence

Suggested time: 40 seconds.

Consider the claim on this slide. A system could answer confidently from general knowledge, but Article 12 gives us something testable: high-risk systems must technically allow automatic event recording. Our real CV-07 execution returned CONTRADICTED and showed the original passage. The harder problem is separating a genuine conflict from a detail the indexed source never specifies. That distinction drives our evidence checks and our later insufficient-evidence results.

Sources: docs/ClaimVeritas Revised Proposal.docx, sections 1.1 and 4.3; evaluation/results/admission-v3/saved-runs.json, CV-07; data/parsed/sections.json, ART_12

## 3. ClaimVeritas makes the evidence reviewable

Suggested time: 35 seconds.

A user submits a short assertion or paragraph. The agent decomposes it, searches the frozen corpus, follows permitted references and asks the model to select evidence. G4 checks the quotation against the original section before assessment. The interface keeps the machine verdict and a later reviewer decision separate. Our scope is deliberately limited to a selected original English edition of the EU AI Act. It is research decision support, not legal certification.

Sources: docs/final-report-draft.md, Objective and scope; backend/app/api/schemas.py; docs/corpus.md

## 4. Why an agentic workflow?

Suggested time: 45 seconds.

The upper lane is a simplified conventional RAG baseline. Our workflow adds explicit state and conditional decisions. It can split claims, inspect audited references and reformulate a query when evidence is inadequate. It can also abstain or request review. The model does not execute arbitrary code or run an open-ended loop. LangGraph chooses permitted transitions using validated outputs, while deterministic tools enforce quotation integrity and application limits.

Sources: docs/ClaimVeritas Revised Proposal.docx, section 5.3; backend/app/workflow/graph.py; backend/app/workflow/nodes.py

## 5. System architecture

Suggested time: 45 seconds.

Next.js submits through FastAPI and polls the saved run. The backend admits authorized hosted work and invokes the bounded graph. OpenAI handles structured language operations. Retrieval uses CPU FastEmbed and PostgreSQL with pgvector. Reference traversal and quotation verification read the same frozen source. The database also stores results and append-only reviewer decisions. The showcase is a read-only presentation layer over authentic records, and default new submissions remain clearly labelled mocks until hosted access is authorized.

Sources: docs/architecture.md; backend/app/api/application.py; backend/app/workflow/openai_application.py; docs/investigation-demo.md

## 6. The LangGraph workflow is bounded

Suggested time: 50 seconds.

This is the actual node sequence, with span selection and G4 combined in one node. After assessment, deterministic routing either finishes, asks for review, or permits one evidence-driven reformulation. Finish-claim moves to the next atom or finalizes the run. Resource bounds can stop execution earlier. Empty accepted evidence can follow deterministic insufficient routing without an unnecessary hosted assessment. This conditional graph is the course project’s agentic mechanism.

Sources: backend/app/workflow/graph.py; backend/app/workflow/nodes.py; backend/app/workflow/schemas.py; docs/architecture.md

## 7. Hybrid retrieval and audited references

Suggested time: 45 seconds.

Lexical retrieval uses PostgreSQL full-text ranking with legal-identifier handling. Semantic retrieval uses local vectors and cosine similarity. RRF combines ranking positions, which avoids directly comparing incompatible score scales. These are actual retained top-five contributors, not complete standalone search lists. Article 11 ranks first with lexical rank one and semantic rank five. The recorded reference expansion then reaches Annex IV through an audited occurrence. A traversed path still does not establish a correct multi-hop conclusion.

Sources: backend/app/retrieval/repository.py; backend/app/retrieval/ranking.py; evaluation/results/admission-v3/saved-runs.json, CV-12 initial and reference metadata

## 8. Citation integrity is a deterministic boundary

Suggested time: 40 seconds.

The model can propose evidence, but the application returns the actual stored source slice. This screenshot shows the accepted Annex IV passage highlighted inside its complete original section. Its Unicode interval is 13,105 to 13,187, with an exclusive end. G4 also supports narrowly defined whitespace and quotation-mark normalization with mappings back to original positions. We recheck citations on save and read. None of these checks proves that the model interpreted the law correctly.

Sources: backend/app/verification/quotes.py; backend/app/verification/service.py; evaluation/results/admission-v3/saved-runs.json, CV-12 e2; docs/showcase-assets/investigation-highlight-detail.jpg

## 9. Inspect an authentic OpenAI investigation

Suggested time: 30 seconds.

Let us move from architecture to the actual interface. This is CV-01, a genuine saved OpenAI run that returned SUPPORTED for automatic event logging. The evidence card shows Article 12, its original quotation and the model’s recorded finding. We can then switch to CV-12 to inspect an audited Annex IV path. The demonstration replays saved execution data and spends no API credits. The existing Full Result link performs database-backed read-back and exposes reviewer controls.

Sources: evaluation/results/admission-v3/saved-runs.json, CV-01; docs/investigation-demo.md; docs/showcase-assets/investigation-workspace.jpg

## 10. Evaluation uses frozen exploratory AI references

Suggested time: 45 seconds.

The selection contains six supported, four contradicted, five multi-hop and five insufficient-evidence cases. Multi-hop is a selection category, not an extra verdict. The final references preserve two candidate review tracks, exact source spans and documented AI-assisted adjudication. The reported lineage is GPT-6.2 throughout, Gemini for seventeen second-track cases and Claude for three revisions. No independent human validation occurred. We froze those references before the evaluated execution and scored saved results deterministically.

Sources: evaluation/exploratory-v1/README.md; evaluation/frozen-ai-exploratory-v1.json, reviewer_comparison and lineage; evaluation/results/admission-v3/summary.json

## 11. Four of five primary numerical targets were met

Suggested time: 45 seconds.

All twenty cases completed, with no execution failures. Fifteen verdicts agreed with the frozen AI annotations. Retrieval hit at five, quotation integrity and tool success also met their original numerical thresholds. Insufficient-evidence recall reached only forty percent, below the eighty-percent target. We retain all cases in the appropriate denominators and do not present this as seventy-five-percent legal accuracy. The source-verification guarantee and the model’s interpretation performance are different measurements.

Sources: evaluation/results/admission-v3/summary.json; docs/ClaimVeritas Revised Proposal.docx, Table 6; docs/final-report-draft.md, Admission-v3 measured evaluation

## 12. Measured performance and engineering recovery

Suggested time: 45 seconds.

The progression on the left shows completed verdict counts, not a pooled benchmark. The pilot exposed unreliable model-counted character offsets. We replaced those counts with deterministic matching of exact input passages. The next attempt exposed a legitimate request exceeding a stage ceiling, which led to generic measured admission within the existing budgets. The final cohort then completed all twenty cases. The figures on the right belong only to that final version, including the low observed standard cost.

Sources: evaluation/results/admission-v3/summary.json; evaluation/results/admission-v3/request-receipts.json; evaluation/results/exploratory-v1-partial/summary.json; evaluation/results/recovery-v2/summary.json; docs/g8-decomposition-recovery.md; docs/g8-admission-recovery.md

## 13. The limitations define the next research questions

Suggested time: 45 seconds.

The most important missed targets are insufficient-evidence recall and strict multi-hop evidence coverage. Some outputs cite whole parents where the reference requires exact child provisions, and some lack the necessary recorded path or relation. We keep the zero-of-five result unchanged. The references also lack human validation, and earlier attempts exposed the dataset during development. Future work should improve evidence granularity and abstention, then evaluate with independent expert annotations on a larger untouched sample.

Sources: evaluation/results/admission-v3/multi-hop-analysis.json; evaluation/results/admission-v3/analysis.md; docs/final-report-draft.md, Interpretation of errors and evidence coverage; evaluation/exploratory-v1/README.md

## 14. ClaimVeritas makes regulatory decisions inspectable

Suggested time: 30 seconds.

Our main contribution is the integrated, inspectable system. It combines hybrid retrieval and audited references with deterministic quotation checks, bounded orchestration and persistent reviewer support. We completed a real OpenAI evaluation and kept both its achievements and limitations visible. The interactive demonstration lets you inspect the evidence rather than take a verdict on trust. Thank you. We are ready to demonstrate a recorded investigation or discuss the implementation in more detail.

Sources: docs/final-report-draft.md; docs/investigation-demo.md; evaluation/results/admission-v3/summary.json

## 15. Why LangGraph, and what stops the agent?

Optional viva response.

LangGraph supplies the state-machine structure, not unrestricted autonomy. The graph tracks claims, attempts, verified evidence and errors. One evidence-driven reformulation is available per atom. The worker, graph, tool and provider limits enforce termination even if the model is uncertain. Unknown usage and session-level safety failures stop execution; contained failures remain recorded rather than receiving fabricated predictions.

Sources: backend/app/workflow/graph.py; backend/app/workflow/schemas.py; docs/hosted-application.md

## 16. RRF combines ranks without mixing score scales

Optional viva response.

For each section, add one reciprocal contribution for each ranking in which it appears. The actual CV-12 Article 11 candidate has lexical rank one and semantic rank five. Its total is one over sixty-one plus one over sixty-five. A semantic-only candidate at rank one contributes only one over sixty-one. These are relevance ranking signals, not calibrated probabilities or evidence-entailment scores.

Sources: backend/app/retrieval/ranking.py; evaluation/results/admission-v3/saved-runs.json, CV-12

## 17. Why pgvector and FastEmbed?

Optional viva response.

FastEmbed runs BAAI/bge-small-en-v1.5 locally on CPU and emits 384-dimensional vectors. The corpus has 375 lossless embedding chunks and 347 section-level records. Semantic search uses exact pgvector cosine distance, then aggregates the best chunk back to its section. PostgreSQL also provides lexical search and transactions. We do not need a separate vector database or approximate index for this small corpus.

Sources: docs/g2-verification.md; backend/app/ingestion/embeddings.py; backend/app/retrieval/repository.py; docs/architecture.md

## 18. G4 returns original Unicode source slices

Optional viva response.

The verifier first binds the specified source identity and edition. It supports exact matches and a narrow normalization of whitespace and quotation marks. Character mappings recover the original code-point interval. The returned quotation must equal the stored slice. Repeated phrases are handled deterministically, mismatched identifiers and invalid offsets fail safely, and serialization rechecks the source on save/read. The browser laboratory illustrates exact substring checks only.

Sources: backend/app/verification/quotes.py; backend/app/verification/service.py; docs/g4-verification.md

## 19. Reference traversal follows audited occurrences

Optional viva response.

Traversal uses the frozen twelve-occurrence allowlist and a verified database view. Unreviewed candidates and unresolved diagnostics remain stored for provenance but cannot become trusted edges. Direction, exact occurrence identity and containment steps survive in saved paths. Depth is at most two legal-reference hops, with at most ten additions and cycle/duplicate handling. The displayed CV-12 path is real, yet its strict multi-hop evaluation still fails the required exact-ID/path specification.

Sources: backend/app/retrieval/traversal.py; docs/g3-verification.md; evaluation/results/admission-v3/saved-runs.json, CV-12; evaluation/results/admission-v3/multi-hop-analysis.json

## 20. Structured output and spending fail safely

Optional viva response.

The OpenAI Responses adapter requests strict JSON Schema, then validates with Pydantic and domain checks. Refusals, incomplete envelopes, invalid claims and unsafe citations cannot bypass those boundaries. Before dispatch, durable accounting reserves bounded requests and cost. The final benchmark allowed three dollars aggregate, with no fallback or HTTP retry. Actual standard usage cost was much lower, but conservative reservation is distinct from billing and does not authorize another run.

Sources: backend/app/workflow/openai_application.py; backend/app/core/openai_http.py; backend/app/core/openai_session.py; evaluation/results/admission-v3/batch-accounting.json

## 21. What does 75% agreement represent?

Optional viva response.

The eleven supported reference cases include six supported selections and five multi-hop selections. Nine matched and two went to review. All four contradicted references matched. Of five insufficient references, two matched, two became contradicted and one went to review. Every case remains in the denominator. The Wilson interval is wide, and the labels are exploratory AI references rather than independent legal truth. A review prediction can be cautious while still disagreeing with the reference.

Sources: evaluation/results/admission-v3/summary.json; evaluation/exploratory-v1/README.md

## 22. Why did strict multi-hop coverage remain 0/5?

Optional viva response.

A related parent provision is not automatically credited as a required child identifier. CV-12 shows the distinction. The reference requires Annex IV item five and Article 9 paragraph two through the specified audited path. The application cited the parent Annex IV and retrieved Article 9 paragraph two directly. The words can overlap, but the saved evidence does not satisfy the unchanged strict rule. We did not add hierarchy-based credit after seeing the results.

Sources: evaluation/results/admission-v3/multi-hop-analysis.json; docs/final-report-draft.md, Interpretation of errors and evidence coverage

## 23. How can another person reproduce the project?

Optional viva response.

Use the committed setup instructions and lockfiles for a fresh environment. Docker starts the local stack, with live inference disabled. Migrations, pinned ingestion and cached local embeddings prepare retrieval. The saved benchmark archives and scorer reproduce measurements without new model calls. Opening the showcase uses bundled authentic results. A new hosted execution needs fresh credit confirmation and its own authorization. Independent-machine startup evidence and the final recording remain manual delivery tasks.

Sources: README.md, committed ClaimVeritas setup; docs/showcase-handoff.md; evaluation/results/admission-v3/reproduce.md; docs/backup-restore.md
