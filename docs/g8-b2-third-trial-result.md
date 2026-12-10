# Third controlled Groq trial — separately authorized execution

29 November 2026. Owner explicitly authorized exactly one live request using
`third-groq-low-effort-decomposition-v1` after reviewing its preparation. Code and
documentation are local uncommitted changes on `dfe0e05`; README/tmp preserved.
This approval does not extend to retries, another model, full workflow, benchmark,
paid-tier changes, push/CI or G9.

## Approved configuration and execution gate

GroqCloud `openai/gpt-oss-120b`, low effort, original synthetic decomposition
prompt and strict Decomposition JSON schema, output cap 1,024, max requests 1,
retries 0, concurrency 1, HTTP deadline 15 s and worker deadline 20 s. Payload is
939 bytes with SHA-256
`0e797665c8fad224d2ab136497d8a8f274ba3e9c427f806c2d071566a894c59c`.
The original prepared allocation stays immutable, including its historical
dispatch_authorized=false preparation metadata. New authorization and consumption
are recorded separately in the exclusive dispatch guard; this is not a reset or
replacement allocation.

The new execution guard is written with exclusive open, flush and fsync, then
read back before worker start. It binds the fixed trial ID, owner-approved scope,
prepared allocation SHA-256 and approved payload SHA-256. The worker rechecks the
allocation, offline main-app flag and consumed guard before constructing the
transport. A missing/inconsistent guard, changed preparation or failed fsync
prevents network use. Uncertain process/transport failures leave permission consumed.

One single-use HTTPS transport/client runs in an isolated spawned process with
the existing limits. Parent waits at most the remaining 20-second worker deadline
and terminates/kills an overrun; no retry/fallback. Only safe telemetry and an
original-input-mapping-validated decomposition can be returned. Raw error bodies,
messages, headers, reasoning and private credentials are not retained. A separate
exclusive result file records the outcome without modifying the guard/allocation.

## Offline verification before dispatch

Focused provider/transport/schema/trial tests: **171 passed (27.66 s)** before two
additional fsync/process-setup failure cases were added to the broader suite.
The new worker cases cover real fsync-before-fake-request ordering, schema/
Pydantic/input mapping, HTTP failure, missing/tampered guard, concurrent dispatch,
unchanged history, deadline and blocked reuse. Formatting findings were corrected
before acceptance; no behavioral test failure occurred.

Final default backend regression: **380 passed / 62 explicit DB/model opt-ins
skipped (58.00 s)**, including all 15 execution-guard cases and both additional
failure cases. Ruff lint/format (99 Python files), OpenAPI and frozen snapshot
checks passed. Credential scan found no exact local key or matching signatures in
scoped code/tests/docs. Prepared allocation/digest/caps and disabled main live flag
passed private validation; all six prior/prepared artifacts and README hashes match.
Final frontend checks and actual outcome are recorded below only after completion.
No request is dispatched by writing this report.

## Actual authorized outcome

All final frontend lint/type/render checks passed before dispatch. The CLI was
then invoked exactly once with the separately approved execution flag. The guard
was exclusively written and fsynced, read back by the parent and checked again
by the worker before transport construction. No safeguard failed during preflight.

| Observation | Actual result |
|---|---|
| HTTP status / outcome | **200 / completed** |
| Model/effort | `openai/gpt-oss-120b` / low |
| JSON-schema validation | Passed |
| Original Pydantic model validation | Passed |
| Synthetic input text/offset mapping | Passed |
| Provider-reported input tokens | **221** |
| Provider-reported completion tokens | **218** |
| Total tokens | **439** |
| Adapter latency | **1,031 ms** |
| Requests / retries | **1 / 0** |
| Error code/category | None |
| Authentication | Accepted for this request (HTTP 200) |

Accepted model content, without raw reasoning/envelope:

```json
{
  "claims": [
    {
      "text": "A documented assessment is required.",
      "start": 0,
      "end": 36
    }
  ],
  "ambiguous": false
}
```

Usage is actual provider accounting, not the input reservation/output cap. No
reasoning-token breakdown or invoice/credit consumption was requested; completion
tokens must not be equated to visible answer length or monetary cost. The latency
is the adapter's connection/request/response handling, not whole process startup.

Postflight verified one telemetry record with request_number=1. The exclusive
dispatch guard remains consumed and matches allocation/payload hashes; an
exclusive-open check blocked reuse without invoking the trial runner again.
All six historical/prepared artifact hashes (including the third prepared
allocation), plus unrelated README, match before/after. Main live flag remains
false. No credential, full prompt, response headers, raw error/failed generation
or reasoning is saved in the new allocation/guard/result files. Result and guard
are additional ignored files; earlier records were not rewritten.

This establishes one successful low-effort strict synthetic decomposition. It
does not prove why the earlier high-effort attempts failed, measure verdict
accuracy or establish full-workflow readiness. No retry, model switch, raised
limit, further provider/OpenAI call, full workflow, benchmark, tier change,
push/CI or G9 work occurred. G8 remains PARTIAL. All three dispatch allocations
are consumed; no additional request is authorized. Stop for owner review.
