# G8 benchmark evaluation preparation — offline, 2 December 2026

The accepted live Article 11 milestone is preserved in local commit `6481e3c`.
Work is isolated on `codex/g8-benchmark-preparation`. No additional provider call,
benchmark execution grant, API/account change, push/CI change or G9 work is made.

## Dataset and reference readiness

Original `evaluation/candidates.json` is unchanged, file SHA-256
`c5974fd8909cce8bf937b49ae4c31dc46e4259a734d246ca9c81098c1946e0ac`;
canonical dataset digest
`60541a51bc04a5f85de98e457db36e2ea1ca5e63559edddfbe4d2ec202530309`.
All twenty IDs, exact claims, buckets and proposals remain: **6 supported,
4 contradicted, 5 multi-hop, 5 insufficient**. There are **zero completed human
gold verdicts**, 15 proposed source spans in 15 cases and five proposed paths.
Legacy forms and historical offline summary remain byte-identical. No final
frozen file exists; proposed model labels are not human gold.

`evaluation/review-v2/` supplies two blind reviewer forms, an adjudicator form
and the exact existing 12-reference allowlist. No names, dates, declarations or
judgments are filled. Still required: **40 independent judgments and 20 final
adjudications**. Source binding remains original English OJ, 12 July 2024,
347 sections, with the existing source checksum and unchanged database/embeddings.

## Human workflow

1. Assign two independent people and a distinct adjudicator. Reviewers use their
   claim-only forms and original source; do not consult proposed answers, each
   other's work or model predictions until independent forms are sealed.
2. Complete every row: verdict, single/conjunction logical form, inspected source
   IDs and code-point spans, supports/contradicts/context relationships, required
   evidence groups, dependency necessity and source-based notes. Insufficient
   judgments must document terms/scope searched across the full indexed subset;
   absence is not contradiction. Every evidence-group ID needs an inspected span.
3. Preserve exact source offsets and granularity. Read-only G4 helper example:
   `python scripts/verify_quote.py EU_2024_1689_OJ_2024_07_12_EN:ART_11 --start 176 --end 339`.
   Offsets are Python code points, start inclusive/end exclusive, not browser UTF-16.
4. Supply names, timezone-bearing ISO completion times and truthful declarations
   of human authorship, source review, no model-generated gold and independence.
   These declarations cannot authenticate actual human independence.
5. `evaluate.py compare` validates both complete forms and preserves them with
   verdict/evidence/relationship/logical-form/dependency disagreements. Adjudication
   explicitly accepts agreement, resolves disagreement or corrects agreement, with
   rationale on every row. It must follow both independent reviews.
6. `evaluate.py freeze` creates a new file exclusively. It retains the exact
   candidate version, all forms and differences; derives reference fields and a
   checksum. Final scoring revalidates everything, not just a manually edited hash.
   Blank forms, legacy weak freezes, wrong spans/versions and unqualified buckets
   cannot become final gold. Synthetic test fixtures are never actual annotations.

Commands and review paths are in [evaluation/README.md](../evaluation/README.md).
Old forms are retained for history. Reference answers never enter model prompts:
the explicit benchmark-to-application projection contains only `{text: claim}`.

## Multi-hop qualification is unresolved

| ID | Existing assertion | Concern requiring independent human review |
|---|---|---|
| CV-11 | Article 11 points to Annex IV minimum elements | The pointer statement may suffice without reading target content. |
| CV-12 | Annex IV risk-management documentation refers to Article 9 | Annex IV item 5 states this directly; entry through Article 11 may be unnecessary. |
| CV-13 | Internal-control procedure checks QMS against Article 17 | Annex VI item 2 states the check; routing through Article 43 does not prove necessity. |
| CV-14 | Article 6(2) points to Annex III | Explicit pointer lookup can be answered from one provision. |
| CV-15 | Article 43(2) points to Annex VI | Explicit pointer lookup can be answered from one provision. |

These are inspection flags, not completed human decisions or case relabeling.
Final qualification requires disjoint required provision groups, inspected origin
and target evidence, connected allowlisted paths <=2 hops, and an explanation of
why one provision cannot answer. If current wording cannot pass honestly, request
an explicit owner-approved versioned revision preserving originals and 6/4/5/5
counts. Never coerce gold labels or silently replace a case. No revision is made.

Only the frozen twelve audited occurrences are accepted; changed/unreviewed edges,
broken direction/containment and excess depth are rejected. The multi-hop scoring
proxy requires a correct verdict, final G4 evidence for all human-required groups,
matching assessment relationships and the required path on cited evidence. Mere
traversal is insufficient. Even this observable proxy does not prove internal reasoning.

## Metrics, failures and denominators

| Metric | Definition and treatment of failure |
|---|---|
| Verdict accuracy, target >=70% | Correct / all 20; missing/incomplete/provider/budget/citation failures occupy FAILED. At least 14/20. |
| Original case hit@5, target >=75% | At least one exact gold ID in initial top five / cases with gold IDs; e.g. 12/15 if 15 eligible. Failed/no retrieval is a miss; valid retrieval before a later provider failure remains measurable. |
| Conventional recall@5 | Also report exact-ID matched/total micro recall and per-case macro recall. Do not silently replace the original case-hit denominator/target. |
| Insufficient recall, target >=80% | Correct INSUFFICIENT_EVIDENCE / all gold insufficient cases, including failures; 4/5 if five. |
| Quote/citation integrity, target 100% | Authoritative G4/source/provenance passing emitted quotes / all emitted quotes, including failed cases. Zero quotes is N/A; show telemetry coverage. |
| Tool success, target >=90% | One outcome per started source-tool invocation. Explicit post-return rejection/error/unfinished attempts are unsuccessful once, not double counted. |
| Per category | Counts, accuracy, retrieval, quote/tool checks, abstention/failure behavior, usage/cost and latency for every fixed bucket. Multi-hop is not a verdict. |
| Review/abstention | Review flags / all cases can overlap failure routing. Separately show valid NEEDS_REVIEW and completed insufficient/review abstentions. Operational failure is not successful abstention. |
| Coverage/selective accuracy | Decisive supported/contradicted predictions / all, plus accuracy on that subset; never replace strict all-case accuracy. |
| Failures | Provider/structured failures, definite budget stops and separately ambiguous authorization-or-budget stops, missing records and fixed sanitized categories. A completed run ending in provider-failed review still scores FAILED. |
| Tokens/cost | Count a shared run-level audit once across atomic rows. Input/output actual usage only; reasoning is included in output. Missing usage keeps full totals/cost unknown, with known components separate. Zero requires proven zero dispatch. |
| Latency | Measured wall time including failures; nearest-rank p50/p95 and measured/missing counts. No fabricated duration for absent results. |

Reference IDs use exact canonical granularity; no automatic ancestor substitution.
Multi-atomic runs need an original-input initial G3 probe captured by the future
harness for the primary case metric; per-atom rankings remain separate. Do not
union more than five hits, use retry results as initial, or fabricate probes from
gold. Source/query/ranking pins are checked; missing probes remain visible misses.

Case aggregation requires human-declared conjunction and complete ordered input
coverage. Invalid processing is FAILED; otherwise review takes precedence, then
any contradiction, then insufficiency, otherwise all supported. Human overrides
never replace original machine verdicts. Unknown/rejected free text is not exported.

Scoring existing saved JSON is **read-only**, uses local PostgreSQL/G4 and writes
case JSON/CSV and summary JSON/Markdown with source/model/code/record hashes. The
Article 11 engineering run cannot be assigned to an unrelated benchmark input.
No live benchmark command exists. Draft gold cannot produce final accuracy.

Descriptive 95% Wilson accuracy intervals expose the small sample. Twenty
purposively selected, partly development-exposed cases are not a representative
legal-accuracy sample. Four contradicted and five insufficient cases have very
wide uncertainty; disclose topic overlap, prior exposure and all exploratory tuning.

## Staged execution planning — no grant

Keep gpt-6.1-sol/low, strict schema/Pydantic, G3, audited references, mandatory G4,
CPU embeddings, concurrency one, zero HTTP retries, durable reservations and
single-use case authorizations. No fallback/upgrade or reused Article 11 grant.
`evaluation/execution-plan.json` is explicitly offline, permission_to_dispatch=false.

The diagnostic trial disabled reformulation. The **normal MVP permits one query
reformulation per atomic claim**; this is distinct from forbidden HTTP retries.
Both scenarios are explicitly planned, not silently substituted. Normal G5 R
prompts were measured for all 20 inputs: maximum 948 wire bytes, 1,460 with framing,
within proposed R ceiling 2,048. Fake HTTPS tests validate the strict Responses/R
schema. This is compatibility evidence, not a live R quality measurement or sender.

D/S/A input ceilings remain 2,048/24,064/7,168; proposed measured R 2,048. Output
caps are 1,024 including reasoning. Input figures are conservative byte/framing
allocation units, not actual model-token estimates. Required context must fit
without silently pruning source qualifications; otherwise record a budget stop.
[Official pricing](https://developers.openai.com/api/docs/pricing), checked
2 December: standard $2/M input and $10/M output; conservative $5/M input and
$10/M output reservations, no cache discount. These are ceilings, not actual bills.

| Atoms | No R: calls / conservative cost | Normal MVP one R: calls / conservative cost | Proposed MVP worker bound |
|---:|---|---|---:|
| 1 | 3 / $0.197120 | 6 / $0.394240 | 690 s |
| 2 | 5 / $0.373760 | 11 / $0.768000 | 1,240 s |
| 3 | 7 / $0.550400 | 16 / $1.141760 | 1,790 s |
| 5 | 11 / $0.903680 | 26 / $1.889280 | 2,890 s |

Bounds include 45 s/request, 65 s after responses and 95 s local allowance. They
are proposals, not activated increases to the consumed three-request/360 s profile.
Reading estimates: CV-03 up to three dataset duties, CV-05 up to three quality
dimensions, CV-10 two process/timing assertions, CV-02 a two-atom granularity risk;
others one. These are inspection estimates, not model outputs or guaranteed maxima.
Any case can split differently; respect the hard normal G5 maximum of five.

- Reading scenario, no R: 72 calls, **$5.002240 conservative** ($2.443264 standard
  at ceilings). This is a diagnostic comparison, not silently the final MVP policy.
- Reading scenario, normal one-R policy: 150 calls, **$10.127360 conservative**
  ($4.972544 standard at ceilings). Universal five-atom one-R envelope: 26 calls /
  $1.889280 per case, $37.785600 for twenty. None is approved spend or a forecast.
- Original ~$5 balance is not assumed current or sufficient. Fresh credit and
  remaining headroom are mandatory before every authorized stage.
- Preserve 1M TPM, 5k RPM and 1.35M TPD; unshown separate/RPD limits are not unlimited.
  Largest planned call including completion is 25,088 units. At 65-second spacing,
  configured minute limits have room, but available quota remains unverified.
- The normal reading envelope reserves 1,871,872 planning units, above the
  90%-of-TPD allowance 1,215,000: at least two planning days at full daily headroom,
  or safely tighter measured caps. This is not predicted actual token use.

Proposed sequence after gold qualification:

1. Freeze human references and preregister final model/prompt/retrieval/R policy.
2. Implement/fake-test a general bounded case runner. The current literal Article
   11 client cannot execute arbitrary cases, repeated per-atom stages or normal R.
   This missing runtime is a blocker, not a permission to bypass guards. Measure
   actual contexts and validate new request/worker budgets before live approval.
3. First small batch: CV-01 logging (supported bucket), CV-08 oversight (contradicted),
   CV-16 tax (insufficient), only after human qualification. Prefer separate case
   allocations/checkpoints. One-atom normal-MVP maxima total **18 calls/$1.182720**;
   proposed hard caps $0.40/case and $1.20/batch need separate owner approval.
   Batch planning units 218,112; 10% margin requires at least 242,347 available
   tokens and 20 requests. A no-R alternative is nine calls/$0.591360, explicitly
   a different diagnostic protocol if the owner chooses it.
4. Add one genuinely qualified multi-hop case separately. If none qualifies as
   written, obtain versioned owner-approved revision first. Do not force an old label.
5. Continue small authorized batches only after read-back and fresh credit/quota
   checks. Stop on provider/schema/usage/budget/deadline failures; retain first
   attempts, no auto retry/substitution or success-only reruns.
6. If pilot results trigger tuning, label them exploratory and obtain a separately
   approved final run. Do not mix policies or pretend already exposed cases are held out.

## Offline verification

Synthetic tests cover known twenty-case outcomes/denominators, conventional recall
versus hit@5, N/A quotes, per-category results, partial/invalid usage, abstention,
provider/budget failures, post-return tool rejection, multi-hop coverage versus
traversal alone, schema/adjudication/version/allowlist gates and claim-only prompts.
Read-only database tests reproduce actual Article 11 usage/cost and G4, and reject
an altered in-memory quotation without modifying the accepted record. They do not
turn that engineering claim into one of the twenty benchmark predictions.

Actual blank-form freeze and draft scoring were verified blocked without outputs.
No synthetic human fixture was saved as actual gold.

Final results:

- Clean default backend regression: **603 passed / 133 explicit DB/model opt-in
  skips**, zero failures, 171.63 s. This is not an all-opt-ins run.
- Focused evaluator and read-only database suite: **62 passed**, zero skips or
  failures, 15.84 s; includes 45 new unit/integration cases and 17 existing cases.
- Ruff lint/format across 151 Python files, OpenAPI consistency, frozen snapshot
  validation (347 sections, 124 resolved/12 audited references, 57 diagnostics),
  frontend ESLint/TypeScript and quotation/workspace rendering checks pass.
- CLI dataset/blank-package/planning checks pass; blank human freeze and draft
  final scoring fail closed. No actual human gold or final benchmark score exists.
- All **599 protected files**, seven full-row frozen table hashes and Alembic
  version match the baseline. Historical rows match exactly: 598 runs, 555 atomic
  results, 708 evidence spans and 52 review decisions. This phase writes no
  application database rows; the accepted live run and reviews remain unchanged.
- Actual locally configured credential values were privately checked against 22
  scoped files: **zero matches**. No credential value is printed or retained by
  the scan. Main live access remains false; zero new provider requests or grants.

The initial broad verification process stalled under restricted process/network
permissions and was interrupted. The final clean regression above ran with the
necessary local-process access while test socket blocking remained active. The
earlier interrupted attempt is not reported as a passing run. No Docker rebuild
or full opt-in cached-model regression was needed for these evaluation-only changes.

Remaining gates: real human annotations, genuine multi-hop qualification, general
runner verification, final preregistration, fresh account readiness and separate
owner execution authorization. G8 remains PARTIAL. Stop for owner review.
