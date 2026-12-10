# OpenAI decomposition rejection audit — offline, 2 December 2026

Reviewed branch `codex/g8-openai-workflow-trial`, starting at `edee5ba` and the
uncommitted first workflow execution report. No provider request, live grant,
replacement allocation, benchmark, GitHub/CI change or G9 work is authorized or
performed in this investigation. Existing README/tmp changes are preserved.

## Historical evidence and limits

The consumed v2 allocation remains `openai-art11-workflow-v2`, UUID
`5ebad174-3844-44e3-bee1-ccbf48f2fce7`, digest
`a7ea30fb1608ad8fed2bdb34219b2c114f76402351f3315e53cfd2448ed4a892`.
Its original request/stop/result files and PostgreSQL rows are not backfilled with
new diagnostics. Exactly one request returned HTTP 200 and internally consistent
usage: 191 input, 393 output, including 319 reasoning tokens. Usage was validated
and accounted before output processing. The terminal error is
`model_output_invalid`; no retrieval, reference traversal, G4 or assessment ran.

**The exact cause cannot be recovered.** HTTP 200 does not establish Responses
completion, model/tier acceptance, structured JSON/Pydantic acceptance or profile
acceptance. Token counts do not reveal the number or content of atomic claims.
Multiple claims are a reproduced plausible explanation, not a historical finding.
The rejected output was intentionally not retained and no API retrieval was made.

## Exact rejection path at the historical code checkpoint

`OpenAIHTTPTransport` → `bounded_exchange` → `WorkflowClient.complete` →
`validated_usage` → `validated_output` → single-claim profile →
`WorkflowModel.complete` → `Nodes.model_call` → `Nodes.decompose` → LangGraph.

| Boundary | Historical rejection conditions | Historical routing / new distinction |
|---|---|---|
| HTTP transport | Timeout; failed connection/read; oversized request or response; malformed JSON/nonobject envelope | Transport exceptions were reduced to a generic ValueError; the scoped client then masked all exceptions. New timeout/transport categories remain content-free. |
| Scoped admission | Blocked/exhausted client, incorrect stage, changed bindings, authorization failure, inadequate time, pacing interruption, input or dollar allocation overflow | Broad scoped catch also became `model_output_invalid`. New authorization/budget, timeout and internal-processing categories. These pre-dispatch failures cannot explain the recorded known-usage HTTP 200. |
| HTTP result | Non-200 | Broad scoped catch. New `provider_http_failure`. Not consistent with this historical HTTP 200. |
| Usage | Missing/nonobject usage; invalid integers; inconsistent totals/details; input/output beyond reservation | Broad scoped catch. New `provider_usage_invalid`. Historical recorded usage passed this boundary. |
| Responses envelope | Status other than completed; unexpected model or nondefault service tier; malformed output/items/content; nonassistant message; unexpected item type | Broad scoped catch. New incomplete/failed/envelope/model/tier categories, with allowlisted completion status. Reasoning items remain ignored, never retained. |
| Structured content | No output; refusal; not exactly one output_text item; missing text; invalid JSON | Broad scoped catch. New refusal, missing-output, malformed-envelope and JSON categories. |
| Strict schema | Required/extra property mismatch, incorrect JSON scalar/array/object types; unsupported local schema construction | Broad scoped catch. New structural rejection versus unsupported local schema. No constraints were loosened. |
| Pydantic | Bounds/strict types/custom validators: e.g. 0 or >5 claims, blank/oversized fields, negative start/nonpositive end | Broad scoped catch. New Pydantic rejection; schema acceptance is recorded separately. |
| Experiment profile | Parsed claim count != 1 **or** ambiguous=true | Broad scoped catch. New `trial_multiple_atomic_claims` or `trial_ambiguous_decomposition`, explicitly separate from schema failure. |
| Normal model boundary | ValueError/TypeError/ValidationError from model call, response dumping/JSON serialization or the second Pydantic validation | `Nodes.model_call` emitted `model_output_invalid`. New typed failures preserve their fixed category; unclassified legacy model errors retain the old fallback. |
| Other internal processing | Unexpected exceptions *inside* scoped complete were masked as ValueError; outside that wrapper, Nodes used `model_failure` | Scoped unexpected errors now report `internal_processing_error`; no raw exception text is retained. |

The following checks already had their own G5 codes **after** the scoped client
returned successfully, rather than producing `model_output_invalid`:

- Ambiguity: `ambiguous_decomposition`.
- Overlapping/out-of-order spans, end <= start, out-of-range end, blank text,
  text-slice mismatch or skipped non-whitespace between spans:
  `invalid_decomposition`.
- Uncovered trailing non-whitespace: `incomplete_decomposition`.
- Model output byte allowance: `model_output_budget`; node resource budgets and
  deadlines have their own codes.
- Invalid node/state transition outside the model boundary is a state/workflow
  failure; it is not evidence of a provider JSON-schema failure.

The historical profile check ran **before** G5 character-offset validation, so a
multiple/ambiguous response could be rejected before offsets were examined. A
one-unambiguous response reaching G5 with bad offsets would instead have produced
one of the dedicated decomposition codes above. The saved trace does not show
that offset validation was reached.

## Compound claim and earlier diagnostic

Normal G5 instructions remain unchanged:

> Split into 1-5 atomic claims using verbatim nonoverlapping input spans in order.
> Preserve all non-whitespace input. Set ambiguous when safe splitting is impossible.

The input asserts two obligations: prepare documentation before market/service,
and keep it up to date. A fake response split immediately before `and shall`
contains two ordered, verbatim spans and preserves every non-whitespace character.
It passes strict schema, Pydantic and G5 offset/coverage checks, and the normal
decompose node transitions to retrieval with two claims. The same valid response
is rejected **only by this experiment's one-claim profile**. This is demonstrated
both in unit tests and after database persistence. It does not prove the historical
model returned that response.

The successful one-request diagnostic used `openai_diagnostic.payload`, which
explicitly requested `Copy this single claim verbatim`, no additional claims and
ambiguous=false, and required the exact full-input span. Its success established
that constrained diagnostic path, not normal G5 compound-claim decomposition.
We did not alter the normal G5 prompt to mimic that artificial instruction.

## Corrective implementation

- `core/model_diagnostics.py`: closed, strictly typed fields for validation stage,
  failure category, allowlisted completion status, schema/Pydantic acceptance,
  parsed claim count, ambiguity, offset success and trial-profile violation.
- `core/openai_offline.py`: validate Responses envelope/content defensively and
  raise fixed, typed classifications at JSON/schema/Pydantic boundaries. Existing
  callers keep the same return type; no raw rejected output/error fields persist.
  Optional call diagnostics serialize only when present, preserving old audit
  shapes without injecting null fields into historical records.
- `workflow/decomposition.py`: extracted the existing offset/coverage algorithm
  unchanged. G5 still checks ambiguity and uses the original failure codes.
- `workflow/openai_workflow_trial.py`: run those same span checks against the
  manifest input before the scoped profile restriction. Record successful schema,
  Pydantic and offsets even if the profile subsequently rejects the response;
  preserve known usage/cost. Transport timeout classification is no longer lost
  by the worker queue. All errors stop the client and retain request consumption.
- `workflow/nodes.py`: preserve typed failure categories in trace, errors and
  final deterministic NEEDS_REVIEW routing. No changes to legal assessment,
  retrieval, G4, schemas, normal decomposition instructions or retry policies.
- Bind the two new implementation files into any *future* manifest. No historical
  manifest is regenerated. Existing bindings correctly reject execution under
  changed code; consumed historical results remain archival records, not grants.

Offline reconstruction through the normal G5 prompt **and** production lossless
packing matches the consumed request's canonical payload digest and **1,177-byte**
wire size exactly. The diagnostic change does not change the original serialized
prompt/schema/model/request parameters. An initial comparison omitted the packing
layer's JSON spacing normalization; the complete production path matches.

Example **fake reproduction**, not recovered historical output:

```json
{"stage":"trial_profile","failure_category":"trial_multiple_atomic_claims",
 "provider_completion_status":"completed","schema_accepted":true,
 "pydantic_accepted":true,"atomic_claim_count":2,"ambiguous":false,
 "offsets_verified":true,"profile_violation":"multiple_atomic_claims"}
```

Unknown/not-reached facts remain null, not false acceptance claims. Arbitrary
provider strings become `unknown` or a fixed category. Rejected text, Pydantic
input/error payloads, raw bodies, hidden reasoning, headers and credentials have
no fields in this contract. Human review still receives a failed/review result,
never an invented supported verdict or unverified quotation.

## Smallest next experiment — recommendation only

**Prefer A:** use one temporal documentation obligation as the input claim:

> The technical documentation of a high-risk AI system shall be drawn up before that system is placed on the market or put into service.

This narrows the *input*, not the source/evidence requirements or general prompt.
It is the first conjunct of frozen Article 11(1), with its terminal period and an
ordinary space in place of the source NBSP. It must not be displayed as an exact
source quotation. The original full source sentence is at Python offsets
**[30:193]** in `EU_2024_1689_OJ_2024_07_12_EN:ART_11_P1`, section hash
`9edf90a1114655cb7570f8ebab6a3929aed878259675e6fe29ebce11e362837e`.
Read-only G4 verification of the complete original sentence preserves the second
obligation, the NBSP and the actual spelling `up-to date`. No source is edited.
Market versus service are alternative triggers for one duty, not extra duties.

Keep normal G5 decomposition; if it still returns multiple/ambiguous claims, stop
with the now-explicit profile category. A future separately prepared manifest
would use D → actual G3/audited traversal → selection → G4 → assessment → verdict
→ PostgreSQL save/read-back, at most three requests. No reformulation, no retries,
no fallback; model/low reasoning/strict schema remain unchanged. Existing G4 and
context-completeness checks stay mandatory. Traversal can return no usable edges;
do not invent a hop merely to satisfy an experiment.

**B is not a minimal correction:** under the existing per-claim graph, two atomic
claims need one shared decomposition plus selection and assessment for each to
complete both evidence/assessment paths: **five** requests before reformulation.
Failure or abstention can terminate earlier. Their declared ceilings reserve
64,512 input units and 5,120 completion tokens, or **$0.373760** conservatively,
exceeding both the old three-request and $0.20 limits. Standard uncached arithmetic
is $0.180224, but cannot replace the conservative spending admission. Batching
multiple claims into the same selection/assessment would change contracts and
requires new design, sizing, tests and approval; it is not implemented here.

For A, retain ceilings 2,048/24,064/7,168 input and 1,024 output per call:
**$0.197120 conservative maximum**, within $0.20. Standard uncached maximum at
those ceilings is **$0.097280**; these are bounds, not predicted actual usage.
The previous fake-workflow proxy estimate (6,491 input plus full 3,072 output caps)
would be about **$0.043702** at standard rates, but is not a measurement of the new
claim or a verified GPT-6 tokenizer. Do not promise a specific actual cost.
[Official pricing](https://developers.openai.com/api/docs/pricing) checked on
2 December: standard short-context input $2/M, output $10/M; conservative ledger
continues to use $5/M input and $10/M output, including reasoning. No rate changed.

Before live work: prepare and size a **new** claim/code-bound manifest, reconfirm
credit/headroom/access/pricing, and obtain separate owner approval for that exact
manifest. Keep 45-second HTTP, 360-second worker, 65-second response-end spacing,
concurrency one and durable single-use accounting. No such grant is created here.

## Verification record

Focused unit/provider/workflow regression: **132 passed, 1 cached-model opt-in
skipped, 41.37 s**. Focused real-PostgreSQL/scoped workflow suite: **16 passed,
88.13 s**, including seven new failure-persistence cases and existing full
G3/G4 success/failure paths. New source-grounding check is included in the clean
full regression. Initial formatting and a misplaced assertion in the new test
were corrected before the full regression; no production fix was based on a
failed live retry.

Ruff lint/format (142 Python files), OpenAPI consistency, frozen snapshot validation
(347 sections, 124 resolved occurrences including 12 audited, 57 unresolved),
frontend ESLint/TypeScript and both render suites pass. Full backend regression
and final preservation/credential checks:

- **669 passed, zero failures/errors/skips, 790.42 s (13 min 10 s)** in one clean
  `pytest --run-db --run-model` invocation. Includes 35 new cases: 27 unit and
  eight database cases. JUnit: ignored `artifacts/openai-rejection-regression.xml`.
  External sockets remain disabled; hosted responses are fake HTTPS only.
- All seven frozen table hashes/counts and migration match the pre-investigation
  baseline. All **560** protected source/artifact/README/tmp files match their
  original byte hashes, including consumed allocations and recorded results.
- All **477 historical runs and 443 historical atomic results** have unchanged
  full-row hashes. Tests append new UUID fake-run records; no historical record
  was rewritten. The original hosted failed run reads back exactly as recorded,
  without new null diagnostic fields or retrospective classifications.
- Actual-local-key scan across **406** files found **zero matches**. Provider/model
  settings remain OpenAI/gpt-6.1-sol; application live flag remains false. No
  credential value is included in the verification artifacts.

Only the verified offline implementation, tests, roadmap and G8 documentation
(including the previously uncommitted live-failure report) are committed locally.
README/tmp stay outside that commit. No live grant, request, allocation reset,
benchmark, push/CI change or G9 work. The live complete workflow remains unverified.
