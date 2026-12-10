# Third controlled Groq trial — preparation only

**Subsequent execution:** The owner separately authorized one live request after
this preparation. The added durable guard/worker passed offline tests, and the
single low-effort request completed HTTP 200 with validated content. The original
prepared allocation remains unchanged; authorization/consumption and result are
separate records. See [actual third-trial report](g8-b2-third-trial-result.md).
No further request is authorized. Preparation-only statements below are historical.

29 November 2026. Starting checkpoint `dfe0e054ef8e1f7c15d83c49394895c5646a6566`
on `codex/groq-error-diagnostics`. Owner approved preparation and an independent
allocation only. Dispatch requires a new explicit authorization. Unrelated
README/tmp changes are preserved; preparation code/docs remain local working-tree
changes. No live request is made by this phase.

## Experiment and exact wire comparison

Only request-field difference:

```diff
- "reasoning_effort": "high"
+ "reasoning_effort": "low"
```

The complete client-to-production-transport path was exercised with fake HTTPS
connections and fake credentials. The high-effort bytes match the second consumed
trial's recorded SHA-256. Replacing exactly the serialized effort value produces
the low-effort bytes byte-for-byte; decoded comparisons also confirm the prompt,
schema and every other field are equal. No headers or full prompt/body are saved.

| Field | Prepared value |
|---|---|
| Provider/model | GroqCloud / `openai/gpt-oss-120b` |
| Endpoint | POST `https://api.groq.com/openai/v1/chat/completions` |
| Task | Same synthetic single-claim decomposition |
| Prompt/schema | Unchanged, including local references and original Pydantic contract |
| response_format | json_schema / explicit strict=true |
| Reasoning effort | low |
| Completion cap | 1,024 tokens |
| Requests/retries/concurrency | 1 / 0 / 1 |
| HTTP/worker deadline | 15 / 20 seconds |
| Input/total ceilings | 3,072 / 4,096 allocation units, unchanged |
| Serialized bytes | 939 (previously 940 because low is one character shorter) |
| Input reservation | 1,451 allocation units; 939 bytes + 512 framing reserve |
| Input + output reservation | 2,475; allocation bound, not actual token usage |
| Previous SHA-256 | `24d77095bd4d7efd0e45a3cff2addee3038fe838278a8b76745b0926d1f6bc79` |
| Proposed SHA-256 | `0e797665c8fad224d2ab136497d8a8f274ba3e9c427f806c2d071566a894c59c` |
| Main application's live flag | false |
| Credential | Present in local ignored configuration; value never displayed |

The one-unit lower input reservation reflects byte length, not a measured token
saving. No token limit increased. No streaming, tools, schema inlining, prompt
change, include_reasoning or reasoning_format option was added.

Official documentation checked during preparation:
[API reference](https://console.groq.com/docs/api-reference) and
[reasoning guide](https://console.groq.com/docs/reasoning) list low as supported
for GPT-OSS 120B; [structured outputs](https://console.groq.com/docs/structured-outputs)
lists strict mode for this model. This experiment tests a single supported effort
change for the trivial synthetic task. It does not establish that high effort or
the completion cap caused the prior json_validate_failed, or guarantee success.

## Implementation and durable boundary

The shared request builder/client accepts an explicit per-client high/low effort
argument. Default remains high; no environment variable, application factory,
provider/model, schema, quotation verification or workflow behavior was changed.
Unapproved effort values fail before dispatch. Existing high-effort wire-digest
tests pass unchanged. Low-effort fake success/failure tests use the same original
usage/schema/Pydantic checks, sanitized error parser, budget and retry blocking.

`app.core.groq_third_trial` only prepares/allocates; it exports no worker or
execute_once. `scripts/groq_third_trial.py` offers dry-run and
`--allocate-approved-preparation` only, with no execution flag. It checks the
consumed historical allocations, unchanged high-effort digest, main offline flag,
private key presence and the one-field request difference before allocation.

The fixed new ID is `third-groq-low-effort-decomposition-v1`. Its separate ignored
`artifacts/groq-diagnostic-trial3/allocation.json` is created with exclusive open,
flush/fsync and preparation timestamp. Status must remain
`prepared_awaiting_explicit_dispatch_authorization`, with dispatch_authorized=false.
Existing allocation files are never overwritten or reset. No third dispatch guard
or result should exist at this preparation gate. The new record contains only
configuration/digests, not credentials, prompts, headers or raw provider data.

After a later explicit authorization, execution still needs a separate exclusive,
durable dispatch guard consumed before starting one bounded worker. No such
execution code or authorization is supplied here. Both earlier reservations and
their five allocation/dispatch/result artifacts remain unchanged.

## Verification and final gate

Initial focused provider/wire/trial tests passed 157 cases before the additional
low-effort failure fixture was added. Initial formatting findings were corrected;
no behavioral fixture failed. Final regression/static, preservation and allocation
results are recorded below when actually verified. G8 remains PARTIAL; no benchmark,
OpenAI/Groq request, paid service, push/CI, account upgrade or G9 is authorized.

Final preflight passed: **365 default tests / 62 explicit DB/model opt-ins skipped
(32.43 s)**, including all 12 new third-preparation/effort cases; targeted local
Groq fake-protocol/G4 database integration **13 passed (5.98 s)**. These counts
overlap neither each other nor indicate hosted accuracy. Remaining opt-in cases
were not rerun; the prior checkpoint's full suite remains recorded in the wire
audit. Ruff lint/format (98 Python files), OpenAPI, source snapshot validation,
ESLint, TypeScript and both frontend render checks passed.

The real independent allocation was created and read back with the exact approved
plan. Exclusive-open checks reject replacement. Status remains prepared, with
dispatch_authorized=false and no dispatch-reservation/result. All five historical
trial artifact hashes and unrelated README match before/after. All seven database
fingerprints and migration `0004_workflow_runs` match before/after (347 sections,
375 chunks, 347 section embeddings, 124 references, 57 diagnostics). Source/model
records unchanged. Local key availability and disabled app live flag were checked
privately. The allocation contains no key, full prompt, headers or provider body.
No provider call, third dispatch, model download or cost-incurring action occurred.
Stop at this gate and request explicit authorization before any live third trial.
