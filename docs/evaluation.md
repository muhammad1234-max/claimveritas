# Reproducible final evaluation

**Actual outcome, 5 December 2026:** the owner authorized all three exact manifests
and supplied fresh account confirmation. Execution stopped safely in batch 1:
CV-01 completed; CV-07 failed decomposition input-offset validation. Eighteen cases
were not executed. Four HTTP-200 calls used 2,281 tokens ($0.007986 standard
estimate; $0.013545 conservative settlement). All scopes are closed/nonresumable,
mock mode is restored and no further paid request is authorized. See
`g8-real-benchmark-partial.md` and `evaluation/results/exploratory-v1-partial/`.
Prepared-manifest approval instructions below are historical: do NOT rerun them
for these stopped allocations. Full G8 evaluation remains incomplete.

**Current selected method, 4 December 2026:** exploratory AI-only references are
adopted/frozen with explicit non-human-validated provenance. Original human methods
and their unmet criteria remain historical, not falsely fulfilled. No more READ
attestations or human annotation cycle is required for this selected exploratory
benchmark. Three exact unapproved manifests and current commands are in
`docs/g8-exploratory-execution.md` (from docs: `g8-exploratory-execution.md`).
Paid execution/results are still pending. Earlier human-freeze or draft-manifest
instructions below are preserved checkpoint context, superseded for this study.

**Approved methodology revision, 4 December 2026:** the final benchmark may use
`ai-assisted-human-validated-v1`: two separately contextualized AI candidate reviews
and actual owner validation of every case. It must be reported as AI-assisted,
human-validated, not independently human-generated gold. The original protocol
below is preserved; its three-human staffing requirement is superseded for this
approved alternative, not fabricated as completed. All scoring/G4/failure rules
remain. See [protocol](g8-ai-assisted-protocol.md) and
[commands/prompts](../evaluation/review-ai-v1/README.md). No references are frozen
and no paid review or benchmark execution is authorized yet.

The original twenty candidates remain unchanged: 6 supported, 4 contradicted,
5 multi-hop selection cases and 5 insufficient. Multi-hop is not a fifth verdict.
Human gold is still incomplete. See `final-annotation-actions.md`, the blind
`evaluation/review-v2/REVIEWER-GUIDE.md` and the separate unapproved revision proposal.

## Runner and scorer

`scripts/benchmark_run.py` is a sequential client of the **normal** hosted API.
Only `{text, request_id, inference_mode}` crosses the model-workflow boundary;
gold, candidate evidence and reference answers never enter a prompt. Real batches
require `annotations.validate_frozen` before preparation or execution. Fake mode
is explicitly distinct and cannot be scored as final real-model performance.

A session manifest binds the frozen dataset digest and exact batch case/run IDs;
it uses the same spending journal as the web application. Hosted dispatch guards
are keyed by dataset checksum and case ID across batches, preventing automatic
reruns of completed, failed or interrupted cases. Fake guards use a separate
namespace. An interrupted POST is read-back-only; a missing saved run remains an
explicit client-failure artifact. A new case requires admission; no automatic retry.

The runner records an independent initial G3 top-five probe using the **original
unsplit input**, before submission. Normal per-atomic initial rankings, attempts,
paths, tool events, G4 checks, latency and provider audits remain in saved records.
Each result is independently GET-read again and its quotes checked against stored
source via G4. Failed cases are saved before stopping the batch. Usage with no
finalized atoms is retained from the durable request journal. Completed cases are
read back without another POST. Scoring uses the existing `records.normalize` and
read-only `scripts/evaluate.py score`; no new scoring pipeline was introduced.

Prepare only after actual human freezing (these are future commands, not approval):

```powershell
$python = '.\backend\.venv\Scripts\python.exe'
& $python scripts/benchmark_run.py prepare --dataset evaluation/frozen-v2.json --ids CV-01 CV-07 CV-16 --max-micro-usd 1000000 --max-run-micro-usd 300000 --max-requests 78 --max-tokens 200000 --max-run-tokens 100000
# Owner reviews UUID/digest and provides separate fresh authorization/account proof.
# Configure the normal application for that exact session only after authorization.
& $python scripts/benchmark_run.py execute-approved --dataset evaluation/frozen-v2.json --session <UUID>
& $python scripts/evaluate.py score --dataset evaluation/frozen-v2.json --records artifacts/openai-sessions/<UUID>/records-index.json --output artifacts/final-evaluation-batch-1
```

The first proposed batch covers support, contradiction and insufficiency. Select
one qualified multi-hop case as the next small batch; then cover remaining IDs
without rerunning earlier cases. Exact selection must follow the finally approved
frozen version. Outputs retain all failures; the scorer includes missing cases in
the full twenty-case denominator, so a partial batch is **not** a final benchmark.
For final scoring combine unique batch indices into one immutable twenty-ID index.

## Denominators and targets

| Metric | Definition / failed-case treatment | Proposal target |
|---|---|---:|
| Verdict accuracy | Correct final case verdict / all 20; failure/abstention is not a match | ≥70% |
| Initial case hit@5 | Eligible cases with ≥1 gold section in original-input initial five / cases with nonempty gold evidence | ≥75% |
| Conventional recall@5 | Gold IDs retrieved / all gold IDs; report micro and per-case macro separately | Report |
| Insufficient recall | Correct insufficient / all gold-insufficient cases, including failures | ≥80% |
| Quotation integrity | G4-passing displayed quotations / all displayed quotations; zero quotes is N/A | 100% |
| Tool success | Validated successful attempted tools / all attempts; rejected returns fail | ≥90% |

Also report confusion matrix, bucket performance, qualified multi-hop **assessed
evidence-group coverage**, review/abstention/decisive coverage, selective accuracy,
provider failures, authorization/budget stops, incomplete cases, unknown usage,
known actual usage totals, standard estimated expenditure, p50/p95 latency and
measurement coverage. Merely traversing a reference never counts as successful
multi-hop reasoning. Preserve exact audited occurrences and G4 at every boundary.

Twenty cases provide descriptive engineering evidence, not legal validation.
Publish counts, denominators, Wilson uncertainty where implemented and examples
of errors. Freeze before final execution. No prompt tuning on reference answers;
disclose any later exploratory change and preserve unfavorable runs.

## Efficient proposed financial policy

The old theoretical five-atom, all-reformulation ceiling is not a demand to reserve
all twenty worst-case runs simultaneously. Admit one serialized request at a time,
reserve its actual byte/framing bound plus completion cap, then settle known usage.
Retain uncertain reservations and stop. A per-case cap can safely stop a costly
case; it cannot guarantee every case completes under that cap.

The earlier accepted real Article 11 run used 4,165 tokens / $0.013098 standard estimate;
the subsequently authorized normal-web run used 3,931 / $0.012006, with a closed
single-use session (`live-web-smoke-2026-12-03.md`). These are development observations,
not a universal cost estimate or benchmark measurement. Normal arbitrary inputs
can produce 1–5 atoms and 3–26 requests, including permitted reformulation. At
current standard $2/$10 per million and conservative reservation $5/$10, the shared
journal distinguishes usage-derived estimates from outstanding reservations.

The separately authorized web smoke capped at **$0.20** has completed and closed.
Current proposed evaluation only: **$3.00 maximum across three $1.00 batches**
after actual owner-validated references are frozen. First batch covers four
categories: CV-01/07/14/16 (≤$0.30/case; ≤104 requests, 200,000 aggregate token
allocation). Remaining eight/eight-case batches each cap at $1.00/208 requests/
200,000 units. Exact configuration and commands: `g8-final-benchmark-execution.md`.
The earlier web smoke is completed/closed and is not a new spending allowance.
Review observed costs/quality, reconcile cumulative known and outstanding charges,
and obtain fresh credit/quota/pricing confirmation plus separate manifest approval
before each batch. No guarantee all twenty finish under these caps. Do not assume
the original ~$5 remains; no purchase/recharge, evidence reduction or failed-case
replacement is automatic. These figures remain proposals, not permission to spend.
