# Recovery evaluation results

10/20 saved, 9 valid completions, 1 failed and 10 unexecuted. This recovery cohort used the normal OpenAI workflow after a generic correction to derive claim offsets from unique exact passages. The protocol bound all twenty scheduled cases to the same implementation, frozen references and scoring rules. Earlier partial-run predictions contributed zero observations.

The frozen references were produced by two AI reviewer tracks and AI-assisted adjudication. They have no independent human validation. Shared model-family bias, development exposure and a sample of twenty limit generalization.

| Measure | Observed | Proposal target | Comparison |
|---|---:|---:|---|
| Verdict agreement with AI references | 7/20 (35.0%) | ≥70% | Below target |
| Initial retrieval hit@5 | 8/15 (53.3%) | ≥75% | Below target |
| Insufficient-evidence recall | 0/5 (0.0%) | ≥80% | Below target |
| Quotation integrity | 17/17 (100.0%) | ≥100% | Met |
| Tool execution success | 54/54 (100.0%) | ≥90% | Met |

Micro retrieval recall@5 was 9/22 (40.9%), with macro recall 46.7%. Multi-hop necessary-evidence coverage was 0/5 (0.0%). The review rate was 2/20 (10.0%) and abstention was 1/20 (5.0%). Measured worker latency was 18.011 seconds at p50 and 29.049 seconds at p95.

Seven of nine emitted verdicts agreed with the AI references (77.8%). The primary agreement measure includes all 20 scheduled cases (35%, Wilson 95% interval 18.1–56.7%). The confusion matrix’s FAILED column includes one attempted failure and ten unexecuted cases. The five insufficient-evidence references have no required retrieval identifier and are excluded from hit@5. Quotation and tool denominators include checks actually observed. One completed NEEDS_REVIEW and the failed run routed to review. Only the completed run contributes an abstaining prediction.

CV-07, which failed in the earlier pilot, completed and agreed with the contradicted reference in this cohort. CV-11 and CV-12 matched the multi-hop reference verdicts but fell short of the required evidence groups and audited paths. CV-14 returned NEEDS_REVIEW for a supported reference. CV-16 returned CONTRADICTED for an insufficient-evidence reference. The reference concerns evidence available in the frozen subset. A reference verdict match and complete multi-hop support are scored separately.

Per-category agreement by selection bucket — supported: 3/6 (50.0%) | contradicted: 2/4 (50.0%) | multi_hop: 2/5 (40.0%) | insufficient: 0/5 (0.0%).

| AI reference | SUPPORTED | CONTRADICTED | INSUFFICIENT_EVIDENCE | NEEDS_REVIEW | FAILED |
|---|---:|---:|---:|---:|---:|
| SUPPORTED | 5 | 0 | 0 | 1 | 5 |
| CONTRADICTED | 0 | 2 | 0 | 0 | 2 |
| INSUFFICIENT_EVIDENCE | 0 | 1 | 0 | 0 | 4 |
| NEEDS_REVIEW | 0 | 0 | 0 | 0 | 0 |

| Case | Reference | Prediction | Status | Calls | Seconds |
|---|---|---|---|---:|---:|
| CV-01 | SUPPORTED | SUPPORTED | completed | 3 | 19.245 |
| CV-02 | SUPPORTED | SUPPORTED | completed | 3 | 18.011 |
| CV-03 | SUPPORTED | SUPPORTED | completed | 3 | 16.433 |
| CV-04 | SUPPORTED | — | NOT_EXECUTED | 0 | — |
| CV-05 | SUPPORTED | — | NOT_EXECUTED | 0 | — |
| CV-06 | SUPPORTED | — | NOT_EXECUTED | 0 | — |
| CV-07 | CONTRADICTED | CONTRADICTED | completed | 3 | 16.5 |
| CV-08 | CONTRADICTED | CONTRADICTED | completed | 3 | 16.332 |
| CV-09 | CONTRADICTED | — | NOT_EXECUTED | 0 | — |
| CV-10 | CONTRADICTED | — | NOT_EXECUTED | 0 | — |
| CV-11 | SUPPORTED | SUPPORTED | completed | 3 | 22.725 |
| CV-12 | SUPPORTED | SUPPORTED | completed | 3 | 29.049 |
| CV-13 | SUPPORTED | — | NOT_EXECUTED | 0 | — |
| CV-14 | SUPPORTED | NEEDS_REVIEW | completed | 3 | 21.273 |
| CV-15 | SUPPORTED | — | NOT_EXECUTED | 0 | — |
| CV-16 | INSUFFICIENT_EVIDENCE | CONTRADICTED | completed | 3 | 20.988 |
| CV-17 | INSUFFICIENT_EVIDENCE | — | failed | 1 | 8.323 |
| CV-18 | INSUFFICIENT_EVIDENCE | — | NOT_EXECUTED | 0 | — |
| CV-19 | INSUFFICIENT_EVIDENCE | — | NOT_EXECUTED | 0 | — |
| CV-20 | INSUFFICIENT_EVIDENCE | — | NOT_EXECUTED | 0 | — |

## Why execution stopped

CV-17 completed decomposition, retrieved five sections and followed audited references to four more. The normal workflow then denied admission for evidence selection. Its only dispatched request returned HTTP 200. A read-only reconstruction using the saved attempt, frozen sections and production serializer produced 24,450 UTF-8 bytes. With the required 512-unit framing allowance, selection needed 24,962 units against its 24,064-unit ceiling. The same procedure reproduced the recorded 9,927-unit bound for CV-02. These are conservative allocation units. The rejected selection never reached the provider and has no actual token usage.

28 requests used 24,126 known input and 3,660 known output tokens. Standard usage-derived expenditure was $0.084852. Conservative settlement was $0.157230, with 0 unknown requests and $0.000000 outstanding. Batch 1 consumed 12 requests. Batch 2 consumed 16 requests. Batch 3 consumed 0 requests. All three scopes closed. The saved-run comparison passed for 10 cases after restoring mock mode.

All three authorizations closed. The API returned mock mode. All ten saved results matched their execution exports after closure. The default backend returned HTTP 500 on the separate accounting route with the private session journals unmounted. Comparing each exported receipt with its durable host journal verified all ten ledgers without re-enabling hosted mode. The frozen source, seven corpus tables, historical rows and previous evaluation artifacts passed the checkpoint integrity check.

The 27,786 billed-input/output tokens include 1,503 reasoning tokens within output. No invoice or post-run credit balance was queried.

[Presentation](presentation.html) · [Charts and complete metrics](report.html) · [Retrieval and multi-hop coverage](evidence-coverage.svg) · [Cost and latency](cost-latency.svg) · [Case measurements](case-status.csv) · [Request receipts](request-receipts.json)
