# Benchmark admission recovery

5 December 2026. Offline engineering following commit `5f1aa70`.
The original pilot and recovery-v2 remain separate historical cohorts. The next
cohort follows both the generic passage-offset correction and this admission fix.
Reference labels retain `ai_annotated_exploratory_not_human_validated` provenance.

## Generic request admission

Version 3 introduces `continue_accounted_case_failures_v1`. It measures the final
Responses body as UTF-8 bytes plus 512 framing units for every stage. Each stage
may use up to 57,952 units, subject to its remaining case and session allowance.
The value follows from (300,000 âˆ’ 10,240) / 5, using millionths of USD, a full
1,024-token output reserve and the existing conservative input rate. A maximum
request therefore reserves $0.30. Previous settled usage reduces available capacity.

The transport had a second, independent 24,064-byte limit. Version 3 configures
it to 57,440 bytes, matching admission after framing. Historical policies retain
their original caps and canonical serialization. Code bindings prevent historical
grants from authorizing changed code.

No source window is shortened to achieve admission. G3 ranking, audited paths,
lossless evidence packing, production instructions, strict schemas, G4 and verdict
logic retain their semantics. A larger legitimate request can now reach all four
model operations. Context beyond the finite financial capacity becomes a failed
case with a recorded admission diagnostic.

## Continuation policy

The runner requires a terminal saved case, exact read-back, a finished/released
worker, matching durable receipts, no unknown usage or outstanding reservations
and an explicit allowed error. The persisted API status may be completed with an
atom routed to review. Such a case remains failed in scoring.

| Case-local condition | Handling |
|---|---|
| Missing, mismatched, overlapping or ambiguous decomposition passages | Record failure and continue after accounted HTTP 200 |
| Invalid JSON, schema or Pydantic content in a completed HTTP 200 response | Record failure and continue after accounting |
| Selection outside offered windows or inconsistent assessment IDs | Record failure and continue |
| Invalid reformulation or exhausted case graph/tool/request/token allowance | Record failure and continue |
| Insufficient remaining case money or oversized required context | Refuse before dispatch, record failure and continue |
| Explicit uncertainty with valid evidence | Normal NEEDS_REVIEW result |
| Session money/request/token exhaustion, rolling rate denial or expired authorization | Stop the session |
| HTTP/provider failure, refusal, incomplete envelope, timeout or unknown usage | Stop the session |
| Invalid source, retrieval/traversal contract, G4/citation integrity or internal processing | Stop the session |

Session checks precede case checks. An exhausted global allowance always wins
when both conditions apply. Local admission denial records operation and byte
measurements with dispatch_occurred=false in the private run journal. It retains
no prompt or rejected response. There is no automatic retry or fabricated verdict.
Every failed case remains in evaluation denominators.

The compact packer's `insufficient_context` category includes source-integrity
checks and is deliberately excluded from continuation. G4 rejection, stale
citations and unrecognized failures are excluded as well.

## Offline capacity evidence

The claim-only projection contains IDs and exact text from the adopted candidates.
The probe rejects any additional keys and uses the normal graph, local cached
G3 retrieval, audited references, G4 and production Responses serialization.
Synthetic assessments force one reformulation. It saves measurements rather than
benchmark predictions.

All twenty inputs completed six synthetic requests without errors.

| Stage | Synthetic requests | Maximum input allocation | Maximum tokenizer proxy |
|---|---:|---:|---:|
| Decomposition | 20 | 2,032 | 839 |
| Selection | 40 | 24,962 | 4,583 |
| Assessment | 40 | 3,102 | 1,128 |
| Reformulation | 20 | 1,866 | 783 |

The pinned o200k ordinary tokenizer is a proxy whose equivalence to the hosted
model tokenizer is unverified. Byte/framing allocation, proxy estimates and actual
provider usage are different measures. Synthetic usage is never a cost forecast.

A separate fixture retained 15 original source windows of 3,000 characters each.
Selection serialized to 50,460 bytes / 50,972 units. Assessment retained the same
45,000 quotation characters and measured 52,312 bytes / 52,824 units. The tests
also send large Unicode bodies through actual fake HTTPS for all four schemas,
and exercise 24,962, 40,000 and 57,952-unit reservations plus over-limit rejection.
Compound inputs with up to five atoms and reformulation use the API integration suite.

Larger legal contexts remain possible. There is no guarantee that all necessary
contexts, five-atom cases or 26 requests fit the finite case budget/deadline.
The explicit case-failure policy allows the next input after a contained failure.
Genuine session failures still stop the evaluation.

Reproduce the claim-only probe with the local development dependencies:

```powershell
.\backend\.venv\Scripts\python.exe scripts/check_admission_capacity.py --claims artifacts/admission-v3-claims.json --output artifacts/admission-v3-capacity-new.json
```

The claim-only input is a JSON list with exactly `id` and `claim` per item.
The output path must be new. The probe creates only offline synthetic grants,
never a hosted execution grant.

## Accounting availability

When a saved run exists but its private session manifest is unmounted,
GET /api/v1/runs/<UUID>/accounting returns HTTP 503 and a sanitized unavailable
message. Saved-result and citation reads remain independent of journal mounts.
The endpoint exposes neither a filesystem path nor private journal contents.
Mounted journals continue to supply exact per-run accounting.

## Proposed financial and execution bounds

Three separate batches contain 4, 8 and 8 cases. Each has a $1 ceiling and 200,000
units, with 104, 208 and 208 request slots. The aggregate is $3, 600,000 units and
520 requests. Each case has $0.30, 100,000 units and 26 requests. Output is at most
1,024 tokens including reasoning. HTTP and worker deadlines remain 45/300 seconds.
One worker, zero HTTP retries and no fallback apply throughout.

Counters reserve measured bytes/framing before dispatch and settle against actual
provider usage afterward. Sequential admission releases unused reserves. A
600,000-unit aggregate cap is enforced on usage plus outstanding allocations.
The sum of every case's independent maximum need not be simultaneously reserved.

Rolling rate admission holds reservations until response completion plus 65
seconds and applies 90% of freshly confirmed minute limits, including separate
input/output limits where present. Numerical provider headers further restrict
admission. A rate denial remains a session stop. Large or slow five-atom cases
can reach the deadline even when credit remains.

The published standard input/output rates remain $2/$10 per million tokens.
Reservations retain $5/$10. The previous recovery used $0.084852 for ten attempts,
suggesting about $0.17 for twenty similarly sized attempts. Compound claims and
reformulations can cost more. The maximum proposed authorization remains $3.
Available credit and quota require fresh owner confirmation before execution.
[Official pricing](https://developers.openai.com/api/docs/pricing)

## Verification results

- 70 targeted admission/application/decomposition unit checks passed.
- 23 affected API, runner and Unicode transport checks passed with local database
  and cached-model opt-ins enabled.
- Assessment failure followed by a new case passed independently.
- Five atoms with five bounded reformulations completed all 26 fake HTTPS calls,
  G4 checks, persistence and saved read-back in a 133-second test.
- 15 historical OpenAI migration checks passed. One model-marked test retained
  its explicit opt-in skip.
- 50 evaluator and runner regressions passed.
- Ruff, formatting, OpenAPI consistency and frontend TypeScript checks passed.
- Docker backend build passed. Mock readiness and the original saved real web run
  passed. Accounting with journals unmounted returned the intended HTTP 503.
- All twenty claim-only simulations completed 120 fake requests. No provider
  socket or paid usage was involved.

The maximum-path development test initially exceeded its old 100-second polling
helper. The helper now allows 330 seconds, consistent with the existing 300-second
worker limit and API interruption allowance. Production deadlines did not increase.
Its subsequent independent run passed. Earlier development failures and synthetic
journals are preserved in ignored artifacts.

This is a focused affected regression. The historical 786-test integration result
belongs to its earlier accepted implementation.

See the new execution handoff for the immutable manifests, final integrity checks
and separate owner authorization. No hosted request is authorized by preparation.
