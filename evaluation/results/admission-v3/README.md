# Admission-v3 measured evaluation

20/20 saved, 20 valid completions, 0 failed and 0 unexecuted. This cohort follows the partial pilot, passage-offset correction, partial recovery-v2 run and generic admission/transport corrections. All twenty scheduled cases were bound to the same implementation, frozen references and scoring rules. Earlier partial-run predictions contributed zero observations.

The frozen references were produced by two AI reviewer tracks and AI-assisted adjudication. They have no independent human validation. Shared model-family bias, development exposure and a sample of twenty limit generalization.

| Measure | Observed | Proposal target | Comparison |
|---|---:|---:|---|
| Verdict agreement with AI references | 15/20 (75.0%) | ≥70% | Met |
| Initial retrieval hit@5 | 15/15 (100.0%) | ≥75% | Met |
| Insufficient-evidence recall | 2/5 (40.0%) | ≥80% | Below target |
| Quotation integrity | 30/30 (100.0%) | ≥100% | Met |
| Tool execution success | 106/106 (100.0%) | ≥90% | Met |

Micro retrieval recall@5 was 17/22 (77.3%), with macro recall 85.6%. Multi-hop necessary-evidence coverage was 0/5 (0.0%). The review rate was 3/20 (15.0%) and abstention was 5/20 (25.0%). Measured worker latency was 25.371 seconds at p50 and 35.993 seconds at p95.

Per-category agreement (selection buckets): supported: 6/6 (100.0%) | contradicted: 4/4 (100.0%) | multi_hop: 3/5 (60.0%) | insufficient: 2/5 (40.0%).

| AI reference | SUPPORTED | CONTRADICTED | INSUFFICIENT_EVIDENCE | NEEDS_REVIEW | FAILED |
|---|---:|---:|---:|---:|---:|
| SUPPORTED | 9 | 0 | 0 | 2 | 0 |
| CONTRADICTED | 0 | 4 | 0 | 0 | 0 |
| INSUFFICIENT_EVIDENCE | 0 | 2 | 2 | 1 | 0 |
| NEEDS_REVIEW | 0 | 0 | 0 | 0 | 0 |

| Case | Reference | Prediction | Status | Calls | Seconds |
|---|---|---|---|---:|---:|
| CV-01 | SUPPORTED | SUPPORTED | completed | 3 | 24.282 |
| CV-02 | SUPPORTED | SUPPORTED | completed | 3 | 24.658 |
| CV-03 | SUPPORTED | SUPPORTED | completed | 3 | 22.592 |
| CV-04 | SUPPORTED | SUPPORTED | completed | 3 | 20.466 |
| CV-05 | SUPPORTED | SUPPORTED | completed | 3 | 23.069 |
| CV-06 | SUPPORTED | SUPPORTED | completed | 3 | 25.371 |
| CV-07 | CONTRADICTED | CONTRADICTED | completed | 3 | 19.287 |
| CV-08 | CONTRADICTED | CONTRADICTED | completed | 3 | 24.047 |
| CV-09 | CONTRADICTED | CONTRADICTED | completed | 3 | 24.203 |
| CV-10 | CONTRADICTED | CONTRADICTED | completed | 3 | 31.945 |
| CV-11 | SUPPORTED | SUPPORTED | completed | 3 | 28.88 |
| CV-12 | SUPPORTED | SUPPORTED | completed | 3 | 41.29 |
| CV-13 | SUPPORTED | NEEDS_REVIEW | completed | 3 | 30.213 |
| CV-14 | SUPPORTED | NEEDS_REVIEW | completed | 3 | 23.436 |
| CV-15 | SUPPORTED | SUPPORTED | completed | 3 | 32.212 |
| CV-16 | INSUFFICIENT_EVIDENCE | CONTRADICTED | completed | 3 | 33.076 |
| CV-17 | INSUFFICIENT_EVIDENCE | INSUFFICIENT_EVIDENCE | completed | 4 | 31.332 |
| CV-18 | INSUFFICIENT_EVIDENCE | NEEDS_REVIEW | completed | 3 | 28.82 |
| CV-19 | INSUFFICIENT_EVIDENCE | INSUFFICIENT_EVIDENCE | completed | 4 | 31.22 |
| CV-20 | INSUFFICIENT_EVIDENCE | CONTRADICTED | completed | 5 | 35.993 |

All saved cases produced valid predictions.

64 requests used 57,258 known input and 6,631 known output tokens. Standard usage-derived expenditure was $0.180826. Conservative settlement was $0.352600, with 0 unknown requests and $0.000000 outstanding. Batch 1 consumed 12 requests. Batch 2 consumed 26 requests. Batch 3 consumed 26 requests. All three scopes closed. The saved-run comparison passed for 20 cases after restoring mock mode.

[Charts and complete metrics](report.html) · [Cost and latency](cost-latency.svg) · [Case measurements](case-status.csv) · [Request receipts](request-receipts.json) · [Full saved API outputs](saved-runs.json) · [Presentation](presentation.html)


[Reproduce scoring without API use](reproduce.md) · [Real frontend capture](frontend-result.png)


Aggregate API latency was 299.779 seconds. End-to-end batch-driver wall time was 808.258 seconds, including service switching, local work, polling and closure.

Source bytes, archived results and scoring are reproducible. Future hosted-model outputs can differ. [Read-only scoring reproduction](reproduce.md).
