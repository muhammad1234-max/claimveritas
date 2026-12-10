# First scoped end-to-end Groq execution — stopped safely

30 November 2026. Owner explicitly authorized one execution of allocation
`art11-low-activity-once-v1`, UUID `a7c62f60-24d9-402f-b510-6f4df3438502`,
manifest SHA-256 `8fab7dd95950fbeaf5c199533ac3ab21747e1918f1942d2bdf072ebf0e5edabb`.
Execution code checkpoint: `2f6acb9`. No production code or request settings changed.

## Preflight and dispatch

Exact identity/digest, source/code/schema bindings, unused UUID, cached G3/G4
dependencies, healthy local PostgreSQL, credential presence and main live flag
false were checked. All seven frozen table hashes/migration matched. Historical
allocations and README hashes matched. Owner-approved unverified low-activity quota
assumption remained explicit; no current available balance was invented.

Separate digest-bound owner approval was written, then the CLI was invoked once.
Authorization, invocation and worker claims remain durably consumed. The journal
contains exactly one reservation/outcome/validation, no second/third reservation,
and a terminal stop. No retry, fallback or replacement allocation occurred.

## Observed result

| Item | Result |
|---|---|
| Run | Failed during decomposition |
| Hosted requests | Exactly 1; zero HTTP/graph retries |
| Model/effort | `openai/gpt-oss-120b` / low |
| HTTP | 400 |
| Provider code/type | `json_validate_failed` / `invalid_request_error` |
| Sanitized category | `output_validation` (transport category `invalid_request`) |
| Request journal latency | 2,797 ms |
| Client operation latency | 3,593 ms, including additional client processing |
| Persisted run duration | 19,948 ms, including workflow initialization/finalization |
| Actual prompt/completion/total usage | Unknown; provider did not supply usage |
| Schema/Pydantic acceptance | No accepted structured output; validation recorded false |

The CLI exited zero because it successfully returned a persisted failure response;
this does **not** mean the verification succeeded. The 400 does not establish a
quota rejection or its underlying schema-generation cause. No raw provider message,
failed generation, prompt or sensitive headers were retained for diagnosis.

Safe provider headers reported token limit 8,000, remaining tokens 7,073, request
limit 1,000 and remaining requests 999. These are provider observations at that
response, not a live quota guarantee or a substitute for missing usage. Do not infer
token consumption by subtracting them from a limit.

## Claim, evidence and persistence

Claim: The technical documentation of a high-risk AI system shall be drawn up
before that system is placed on the market or put into service and shall be kept
up-to-date.

There is **no model verdict**: assessment never ran. The persisted `NEEDS_REVIEW`
is the deterministic failure route, with `model_failure`, zero retries, zero tool
calls, no retrieval attempts, no evidence and no quotations. G3 retrieval,
reference traversal, G4 verification and assessment were not reached. No citation
integrity success is claimed; no unverified quotation was emitted.

Saved-result retrieval through the existing read-only CLI matched the original
execution response exactly. Hosted mode/model provenance and safe provider audit
were persisted. The inherited response still carries `mock_scenario: insufficient`
and a generic reasoning prefix saying "Groq model assessment" even though the audit
correctly records failure before assessment. These presentation fields are
misleading in this failure case; no assessment actually occurred. No fix was made
during this one-shot execution.

## Limits and integrity

Decomposition reserved 828 estimated input tokens (316 serialized tokens + 512
framing), below its 1,024 ceiling, and 1,024 completion tokens. Byte/framing units
were 1,752, separate from token estimates. Provider usage is unknown, so actual
token consumption/completion size cannot be verified. Unknown usage and HTTP
failure stop further dispatch; no reservation is refunded or reusable.

One request is below the three-request maximum, within the 15-second request and
240-second worker deadlines. No second request occurred, so the 65-second spacing
requirement was never exercised live. Concurrency remained one, no retries or
reformulation. No evidence-selection/assessment allocation was used.

Post-run seven frozen database hashes and migration match the immediate pre-run
baseline. Manifest digest/bindings, eight historical artifact hashes and README
hash match. Local scan of 13 trial/output files found no actual credential value;
no credentials, raw messages or full request payloads were printed. Main live
inference remains disabled. README/tmp work was preserved. No paid upgrade,
OpenAI request, additional trial, benchmark, push/CI change or G9 work occurred.

This allocation is **consumed, stopped and not resumable**. Further diagnosis or
another independently allocated live trial requires separate owner instructions.
