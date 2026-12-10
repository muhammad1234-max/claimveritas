# Second controlled Groq diagnostic trial

29 November 2026. Owner separately authorized one additional request after review
of `34902a5c2afab1f4bd0ed9f31b4cda59c998bfa9` on
`codex/groq-error-diagnostics`. Unrelated README/tmp edits remain excluded.

## Preflight and authorization boundary

The new fixed allocation is `second-groq-decomposition-diagnostics-v1`, stored
under ignored `artifacts/groq-diagnostic-trial2/`. `allocation.json` is created
exclusively and fsynced before execution. A second exclusive, fsynced
`dispatch-reservation.json` consumes dispatch permission before the worker starts.
Neither guard has a reset/refund path. A deadline/spawn failure still consumes
dispatch permission. `result.json` is an additional exclusive file.

The original `artifacts/groq-trial/initial-reservation.json` and `result.json`
are read-only inputs. New records contain their SHA-256 digests, configuration
and a payload digest, never the original prompt, raw body, credential or headers.
The original request builder and strict schema remain unchanged. The new preflight
compares the complete reconstructed request against the saved first allocation.

| Parameter | Approved configuration |
|---|---|
| Provider/model | GroqCloud / `openai/gpt-oss-120b` |
| Endpoint | POST `https://api.groq.com/openai/v1/chat/completions` |
| Task | Same synthetic single-claim decomposition |
| Schema/reasoning | Strict Decomposition schema / high |
| Output limit | 1,024 tokens |
| Requests/retries/concurrency | 1 / 0 / 1 |
| HTTP/worker deadlines | 15 / 20 seconds |
| Input reservation | 1,452 allocation units; not actual usage |
| Payload SHA-256 | `24d77095bd4d7efd0e45a3cff2addee3038fe838278a8b76745b0926d1f6bc79` |
| Main application | Live flag false; factory remains offline |

## Diagnostic readiness

Specific allowlisted error codes map to fixed categories. Generic errors can
also be categorized using start-anchored local message patterns for unsupported
parameters, invalid schema, output-budget and model-access failures. Messages
longer than 2,048 characters are not classified. Unmatched messages remain unknown.
No message or substring is copied into telemetry. Specific codes take priority
over heuristic message hints. Categories describe provider assertions, not an
independent proof of the cause. The existing 4 KiB parser bound, malformed/oversize
handling and static HTTP failure behavior remain unchanged.

The second runner drops all response headers from its saved result, including
numeric rate-limit metadata. Only schema/Pydantic/input-mapping-validated output
may be retained as decomposition. Credential/config errors never print a traceback.

Before dispatch: the focused offline set passed 70 cases (second-trial lifecycle,
message/code classification, original transport/parser/schema tests), with sockets
disabled. Ruff initially found import ordering and a long pattern line; these
were corrected before passing verification. No request parameters were changed.
Preflight verifies the four common failure classes at runtime as well as in tests.
Exclusive-allocation, duplicate-dispatch, deadline and header-redaction tests use
fake HTTP/process contexts; none makes a provider request.

The first broader run stalled in the restricted execution environment and was
interrupted without a test result. Rerunning with Windows loopback access passed
**330 default tests, 62 explicit DB/model opt-ins skipped (56.38 s)**. The focused
set collected exactly 70 cases and passed. These are offline tests, not live
provider or benchmark measurements.

## Live result

Final preflight passed: default regression, Ruff (94 files formatted), OpenAPI,
frozen snapshot (347 sections / 124 resolved occurrences / 12 reviewed / 57
diagnostics), ESLint, TypeScript and both frontend rendering checks. The separate
allocation was then exclusively created, read back and compared to the validated
plan before dispatch. The original consumed artifacts remained byte-identical.

Exactly one additional live request was executed. It returned:

| Observed field | Result |
|---|---|
| HTTP status | 400 |
| Local HTTP category | `invalid_request` |
| Safe provider code/type | `json_validate_failed` / `invalid_request_error` |
| Sanitized diagnostic category | `output_validation` |
| Diagnostic body status | `parsed` |
| Safe parameter identifier | Not supplied/retained |
| Adapter latency | 2,672 ms |
| Request count / retries | 1 / 0 |
| Actual input/output token usage | Unknown; no usage returned |
| Accepted decomposition/schema/Pydantic result | None; no successful model content |
| Authentication | Inconclusive; no explicit authentication failure, but HTTP 400 is not proof |
| Monetary cost / credits | Unknown; no accounting returned, not assumed zero |

The provider explicitly reported a structured-output generation/validation failure.
This is more specific than the first attempt's lost error body. It supports an
output-generation failure as the leading diagnosis for this second attempt,
rather than establishing an unsupported parameter or invalid supplied schema.
It does not identify the failing schema constraint, prove whether the completion
cap/high reasoning contributed, or establish the first attempt's exact cause.
No raw provider message or failed-generation text was retained or exposed.
No payload, model, schema, reasoning or cap was changed after the response.

Read-only postflight and an exclusive-open check confirmed the second dispatch
guard remains consumed; the runner was not invoked again. The saved result contains
one telemetry record with request_number=1, and no response headers, full prompt,
raw error message/body or exact private key. The first reservation/result and
unrelated README hashes still match. Main application live flag remains false.
No full live workflow, benchmark, OpenAI call, tier upgrade, push/CI or G9 occurred.
No further request is authorized. The new code and documentation remain local
working-tree changes on the reviewed checkpoint; nothing was pushed.

Subsequent offline wire audit: the verified second-trial code and records were
saved locally as `565ccb7`, preserving this historical result. Production sender
bytes reconstructed through a fake connection match the saved payload digest and
contain strict=true. No additional live request was made; see
[strict-mode audit](groq-strict-wire-audit.md).
