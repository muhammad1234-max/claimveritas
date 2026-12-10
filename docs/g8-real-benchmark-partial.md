# Real exploratory benchmark — partial execution and mandatory safety stop

5 December 2026 (Asia/Karachi). Evaluated checkpoint: `92c499c`.

**The twenty-case benchmark is incomplete.** Two cases were attempted: CV-01 completed as SUPPORTED; CV-07 failed decomposition offset validation. Eighteen cases were not executed. No case was retried, no replacement allocation was created, and all three scopes are closed.

Reference provenance: `ai_annotated_exploratory_not_human_validated`. Reference checksum: `2f702fc238a068539d5d65eab9419b53e93d876be24b2f15c4eec4e8c4789c53`.

## Execution and failure

Fresh account confirmation and exact digest-bound grants were recorded for all three prepared manifests. Reported minimums, not queried balances: $3.00 credit, 666,667 daily tokens, 578 requests; 1,000,000 TPM/5,000 RPM/1,350,000 TPD. No separate numerical input/output limits were supplied; the prior owner-reported not-shown status was retained with null numerical values. No other intentional requests were authorized.

Actual driver started 2026-12-05T00:04:34.426979+05:00; elapsed 108.798 seconds including client processing and scoped backend enable/cleanup.

| Case | Saved run | Status | Result | Worker seconds |
|---|---|---|---|---|
| CV-01 | 7dee9b8b-3fa7-47c6-b132-a37bbc677739 | completed | SUPPORTED | 37.048 |
| CV-07 | 7e3715e6-2eda-483e-b854-9ccd390e2510 | failed | No valid verdict; NEEDS_REVIEW failure route | 15.191 |

CV-07 returned HTTP 200, provider completion=completed, schema accepted, Pydantic accepted, one atomic claim and ambiguous=false. Validation failed at **offsets**, with `decomposition_offsets_invalid`, offsets_verified=false and no profile violation. This is a normal G5 source-input contract failure, not an HTTP/authentication/schema failure or the retired single-claim experiment restriction.

The implementation groups span bounds/order, verbatim text equality, non-empty text and complete input coverage under this offsets diagnostic. Rejected raw model output was intentionally not retained, so the specific failed subcheck cannot be established; a gap or uncovered suffix is also possible, not only a wrong index or paraphrase. No hidden reasoning or rejected output was reconstructed. The failure occurred before CV-07 workflow retrieval/selection/assessment; the benchmark client had already captured its separate original-input retrieval probe, which correctly remains in retrieval metrics.

All four requests returned HTTP 200. CV-01 completed decomposition, G3/audited-reference tool invocation, selection, mandatory G4, assessment and saved read-back. CV-07 stopped after its decomposition. Batch 1 stopped immediately; batches 2/3 dispatched zero requests. The driver nonzero/safety stop is authoritative; the inner runner exit zero only means saved failure records were written.

## Actual request accounting

| Case/run | Stage | HTTP | Input | Output | Reasoning included | API seconds | Standard estimate |
|---|---|---:|---:|---:|---:|---:|---:|
| CV-01 | Decomposition | 200 | 172 | 146 | 102 | 10.288 | $0.001804 |
| CV-01 | Selection | 200 | 1049 | 185 | 137 | 9.693 | $0.003948 |
| CV-01 | Assessment | 200 | 463 | 58 | 0 | 3.207 | $0.001506 |
| CV-07 | Decomposition | 200 | 169 | 39 | 0 | 3.170 | $0.000728 |

**Actual provider usage: 1,853 input + 428 output = 2,281 tokens; 239 reasoning tokens are already included in output.** Standard token-derived estimate **$0.007986**; conservative ledger settlement **$0.013545**. Outstanding reservations=0; dispatched requests with unknown usage=0. No invoice or remaining account balance was queried. All usage was within batch 1, aggregate, per-run/token/deadline bounds; no contingency or other batch was used.

## Fixed-denominator diagnostic scoring — not final benchmark performance

The existing scorer is unchanged. It keeps all twenty reference cases and maps missing/failed predictions to FAILED; the resulting percentages are diagnostic penalties for incomplete execution, not measured capability over twenty completed cases.

| Measure | Raw scorer output | Original comparison target | Interpretation |
|---|---:|---:|---|
| Verdict agreement with AI references | 1/20 = 5.00% | ≥70% | Incomplete; 1/2 attempted cases produced a matching valid result |
| Original-input retrieval hit@5 | 2/15 = 13.33% | ≥75% | Both attempted input probes hit; thirteen eligible cases unexecuted |
| Micro retrieval recall@5 | 2/22 = 9.09% | Report | Incomplete eligible evidence denominator |
| Macro retrieval recall@5 | 13.33% | Report | Incomplete eligible case denominator |
| Insufficient-evidence recall | 0/5 = 0% | ≥80% | No insufficient case executed; target not evaluated |
| Quotation integrity | 1/1 = 100% | 100% | Observed one quotation only; no full-benchmark claim |
| Tool success | 4/4 = 100% | ≥90% | Four attempted G5 tools, all in CV-01 |
| Multi-hop necessary-evidence coverage | 0/5 | Report | No multi-hop case executed |

Per-category reference agreement: supported 1/6 (16.67%), contradicted 0/4, multi-hop 0/5, insufficient 0/5. These include missing cases. Raw confusion matrix: SUPPORTED→SUPPORTED 1, SUPPORTED→FAILED 10, CONTRADICTED→FAILED 4, INSUFFICIENT_EVIDENCE→FAILED 5. FAILED includes eighteen unexecuted cases plus the one actual failure, not nineteen observed wrong answers.

Safe review routing occurred for CV-07. Raw review_rate=1/20 (5%); valid-completion abstention_rate=0/20 because a failed fallback is not a valid model prediction. HTTP provider failures=0; budget stops=0; one decomposition validation failure. Latency coverage is two attempts: p50=15.191s, p95=37.048s; these are not representative performance estimates.

The scorer estimated_cost_usd/provider_usage_complete fields remain null/false for the unfinished twenty-case cohort; usage_unknown_cases=18 denotes the unexecuted cases. This does not mean eighteen provider responses lost accounting. All four actual calls have complete usage, as independently reconciled above.

## Verified evidence and persistence

`EU_2024_1689_OJ_2024_07_12_EN:ART_12` [137,311) — original English OJ 12 July 2024, G4 verified; source provenance and independent database read-back match.

~~~~text

                        1.   High-risk AI systems shall technically allow for the automatic recording of events (logs) over the lifetime of the system.
                     
~~~~

The direct Article 12 quotation was selected from its parent stored section with exact original offsets. No verified-reference expansion or multi-hop reasoning success is inferred merely from a successful traversal-tool invocation.

## Actual artifacts

- All twenty execution statuses, with NOT_EXECUTED explicitly distinguished: `artifacts/g8-exploratory-v1/all-20-case-status.json` / `.csv`. Unexecuted rows are not fabricated provider results.
- Per-request usage/errors/latency and reconciled ledgers: `actual-request-receipts.json`, `actual-batch-accounting.json`.
- Two immutable hosted case saves and independent read-back: batch-1 `benchmark-records/` and `records-index.json`.
- Combined actual index: `artifacts/final-benchmark-records-index.json`.
- Unmodified scorer: `artifacts/final-benchmark-score/summary.json`, `cases.json`, `cases.csv`, `summary.md`.
- Clearly marked PARTIAL diagrams/table: `artifacts/final-benchmark-presentation/report.html`, `metrics.svg`, `confusion-matrix.svg`, `per-category.svg`.

## Closure and remaining work

All three authorization scopes have durable stopped records; grants/history remain preserved and nonresumable. Main backend was restored to base mock configuration. No retry, fallback, new allocation, model/prompt/retrieval/frozen-reference edit, paid upgrade, GitHub push or CI change occurred.

Final evaluation completion is blocked by this safety stop. The smallest next engineering decision is an offline investigation of generic decomposition text/offset handling with synthetic cases, preserving this failed execution; no automatic rerun or benchmark-specific patch is authorized here. Any future live experiment needs a newly reviewed code/manifest authorization. Actual recording/playback, independent machine proof or disclosure, final measured report and release remain pending. Original human-gold criteria remain explicitly unmet under the selected exploratory method.


Implementation clarification: `app.workflow.decomposition.offset_failure` also
rejects uncovered non-whitespace prefix/suffix, not just a mismatching selected
substring. The saved diagnostic does not retain its more specific return reason.
No actual rejected output was inferred from those possible conditions.


## Post-execution verification

- Scorer arithmetic was independently recalculated from the two saved records;
  public exported data/chart hashes match. All twenty status rows and PARTIAL
  SVG/XML captions validate. Frozen exploratory reference checksum is unchanged.
- API GET read-back matches both immutable saved payloads. Model provenance is
  openai:gpt-6.1-sol for both; CV-01 evidence endpoint returns one verified quote,
  CV-07 returns none. Current mode is mock; backend live flag false and key absent.
- All three stopped markers are present. Four complete usage outcomes reconcile
  with their reservations; no unknown or outstanding usage remains. No next batch,
  replacement allocation or additional hosted call occurred during reporting.
- Seven frozen tables and all pre-existing row/artifact hashes match pre-run
  baseline. Current counts 707 runs/670 atoms/797 spans/89 reviews, migration 0004.
- New private pg_dump: 2,270,927 bytes, SHA
  620740250dc4893788d451d371cfc367feeef14a858a192dcec841bb826b039f;
  archive header validated, restoration NOT tested. Earlier backups remain intact.
- Working-tree credential scan: 386 files, zero matches. Raw account/approval
  journals and dumps remain ignored/private; only sanitized results are committed.
- No evaluated application/model/prompt/retrieval/scorer code changed. No repetitive
  full regression was run for these result/document exports; the evaluated offline
  192-test/2-read-only-DB verification remains its historical preparation evidence.
- Unrelated README prefix, raw reviews and tmp work remain preserved. No GitHub
  push, CI modification, paid upgrade or recharge. G8/full project completion is
  still blocked by the stopped evaluation; recording/release are not fabricated.


Public result copies use LF text line endings so exported byte checksums survive
Git checkout; the original private scorer outputs/journals are untouched. This
format-only export normalization changes no parsed measurements, model text,
source quotation, reference, code or actual execution record.
