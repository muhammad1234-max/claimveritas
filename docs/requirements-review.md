# Proposal and roadmap reconciliation

Reviewed 2026-11-08: all text paragraphs and table cells in the supplied
`docs/ClaimVeritas Revised Proposal.docx`, and all sections of `plan.md`.
The proposal was preserved without edits. This review concerns requirements;
no document layout or reference-paper validation was performed.

| Proposal requirement | Implementation contract / gate |
|---|---|
| One official EU AI Act subset with stable source locations | G1 snapshot/manifest; G2 immutable sections and migration-managed storage |
| Local CPU embeddings + PostgreSQL full-text + RRF | G2 indexing; G3 deterministic ranking; `ts_rank_cd` is not BM25 |
| Explicit checked references, at most two hops | G1 link QA; G3 visited set, checked edges, expansion cap and inspectable path |
| Deterministic original-text quotations with offsets | G4, independent from model entailment judgment; every later gate rechecks |
| Decompose / retrieve / traverse / verify / assess / decide | G5 finite LangGraph; one reformulation per atomic claim, max five claims |
| Supported / contradicted / insufficient / needs review | Shared G0 enum and schemas; mixed maps to review, no invented confidence scores |
| Reviewer outcome and note | G6/G7 append reviews while preserving original machine verdict |
| 20 claims, two annotators plus adjudicator | G8 freezes independent labels before final scoring; no benchmark prompt tuning |
| 100% quote integrity; ≥70% verdict; ≥75% retrieval@5; ≥80% insufficient recall; ≥90% tool success | G8 actual counts and explicit denominators; zero quotes means N/A |
| Existing laptops, Docker, optional low-cost host, $100 cap | G0 reproducibility; local fallback mandatory; paid actions require separate approval |
| Demo, README, architecture, video, university report | G9, measured outputs and honest limitations |

The proposal permits considering a second corpus if ahead of schedule; the primary
roadmap explicitly excludes it from the MVP. Follow the roadmap. The proposal
discusses BM25 in related work but proposes PostgreSQL full-text search, so no
additional search engine or BM25 claim is justified. Its five multi-hop cases are
a selection bucket, not a fifth verdict class. Source-span integrity is not legal
accuracy. No material conflict requiring a scope expansion was found.

Remaining technical work follows the roadmap: precise section coverage after
approved-edition inspection (G1); embedding chunk-to-source mapping (G2); query and
traversal tuning using a separate development set (G3); graph wall-time/step/token
caps and provider adapter (G5); genuine persistent UI/API behavior (G6/G7).
Do not finalize corpus identifiers from example names without checking official text.
