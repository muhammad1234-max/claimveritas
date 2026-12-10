# Hosted providers — current configuration and preserved history

Current final integration uses OpenAI `gpt-6.1-sol` / low in the normal local
application **only after separate session authorization**. Default Compose remains
mock-only. No new provider call is authorized by the completion sprint. Read
[normal hosted mode, budgets and configuration](hosted-application.md) for current
operation. Groq adapters and all consumed experimental allocations remain intact.
Earlier entries below are historical evidence, not current live permission or a
statement that the newly implemented normal API remains incapable of hosted mode.

# Hosted model configuration — G8-B1, 28 November 2026

**Current presentation checkpoint, 2 December 2026:** OpenAI `gpt-6.1-sol` / low
is preferred; Groq and historical trials remain preserved. The accepted one-case
OpenAI workflow completed three actual stages and is now visible read-only at
`/presentation`, with fresh stored-source/citation/path validation and no dispatch.
The normal UI remains explicitly mock-only; Compose hard-disables hosted access.
No key, fresh credit proof or provider call is needed to demonstrate the recorded
result. Historical grants remain consumed; any new live test needs a fresh,
separate authorization and account checks. See [runbook](presentation-demo-runbook.md)
and [measured historical evidence](presentation-evidence.md). Earlier preparation
entries below are historical records, not current live-execution permission.

**Full OpenAI workflow preparation, 2 December 2026:** Independent v2 allocation
uses the normal graph, live-capable Responses adapter and existing G3/G4/persistence
without cached/mock decomposition. Fake-provider verification only; no live grant
or dispatch. Proposed 45 s HTTP / 360 s scoped worker, three requests, 65 s spacing,
low reasoning and $0.20 ceiling. Owner reported 1M TPM / 5K RPM / 1.35M TPD;
remaining daily quota/credit still need fresh verification. Reasoning-token counts
are retained when available, without reasoning content. See
[manifest, limits and validation](g8-openai-workflow-preparation.md).

**First OpenAI diagnostic preparation, 1 December 2026:** Local key availability
is true, preferred provider/model are correct and main live inference stays off.
An independent digest-bound one-request manifest and pending authorization record
are prepared; no dispatch approval exists. Fresh credit/model-access/limit proof
and explicit approval of that exact manifest are required. See
[request parameters and approval procedure](g8-openai-first-diagnostic.md).

**Current preference, 30 November 2026: OpenAI `gpt-6.1-sol`, low effort.** Owner
reports approximately $5 credits; balance/access remain unverified. Responses
strict-schema integration and a separate OpenAI dollar/request ledger are tested
offline only. Main inference remains disabled. Historical Groq records below are
preserved; their authorizations cannot enable OpenAI. See
[migration, cost ceilings and proposed one-request test](g8-openai-migration.md).
Configure `OPENAI_API_KEY` only in ignored local `.env`, never in chat/GitHub.
Live sender/admission require separate review and explicit authorization.

**Scoped CLI preparation, 29 November:** The owner confirmed account caps of
30 RPM / 1,000 RPD / 8,000 TPM / 200,000 TPD; split caps and available headroom are
still unknown. A separate host CLI now provides response-end pacing, isolated
execution, durable admission/accounting and shared G4-checked persistence, with
explicit mock/hosted CLI labels. Main application stays offline and its public
contract remains mock-only. No project live grant/request was created. See
[runner design, quota proof and proposed commands](g8-scoped-cli-trial.md).

**Offline context/token optimization, 29 November:** New injected three-request
profile retains all original offered source coverage while deduplicating parent/
child text and compacting metadata. Pinned GPT-OSS ordinary token estimates replace
the byte-as-token proxy for a separate version-2 authorization plan; version-1
guards and all historical trials stay intact. The profile has no reformulation,
zero HTTP retries, 1,024 completion tokens per call, 65-second planned spacing and
10% token-quota headroom. Main application remains mock-only. No live allocation,
request or scheduler was activated. See [measurements and remaining gates](g8-groq-optimization.md).

**Workflow safeguards, 29 November:** Optional durable per-request journal and
spawn-isolated worker boundaries are implemented/tested offline. The read-only
quota/context preflight is deliberately blocked: account input/output limits and
headroom are unconfirmed, current evidence context exceeds the conservative
allowance, and byte/framing units are not measured Groq tokens. No new live
allocation or request exists. Main factory/UI remain mock-only. See
[safeguards, precise limits and offline command](g8-workflow-safeguards.md).

**G8-B3 offline workflow preparation:** `PreparedGroqModel` uses fixed 120B/low
through in-memory HTTPS only, with real serialization/parsing and unchanged four
workflow contracts. Both hosted keys are cleared from this model's settings;
live/other-provider/other-model configurations are rejected. Default application
factory and `.env`/Compose remain mock-only. Provider audits are closed, validated
mock metadata persisted alongside G4-verified evidence, never source quotations.
See [verification](g8-b3-verification.md) and [the proposed live trial](g8-b3-live-trial-plan.md).
No new live allocation or authorization is created by this preparation.

**Third-trial execution, 29 November:** Separate explicit approval authorized one
low-effort strict request. Guard/worker passed offline checks; HTTP 200, schema/
Pydantic/input mapping passed, 221 input + 218 completion tokens, latency 1,031 ms.
The third guard remains consumed. Main application stays offline and default
effort high; no automatic mode/model change. See
[actual execution report](g8-b2-third-trial-result.md). No further call is approved;
preparation-only statements below describe earlier checkpoints.

**Third-trial preparation, 29 November:** Owner approved preparing a low-effort
comparison only. Per-client effort can explicitly select high/low; existing
clients still default high and the main application stays offline. An independent
allocation is recorded, with no dispatch authorization or execution entrypoint.
See [preflight and exact parameter difference](g8-b2-third-trial-preparation.md).
Earlier hypothetical/unallocated statements below describe historical checkpoints.

**Offline wire audit, 29 November:** Captured production sender bytes through a
fake connection: 940 bytes, explicit JSON boolean strict=true, identical digest
to the second consumed allocation. No schema/request defect is confirmed; server
constrained-decoding behavior remains unknown. Production request configuration
stays high/1,024. Low/1,024 with the same strict schema is a test-only comparison
and a proposed future diagnostic, requiring separate approval and a new allocation.
No live request or allocation is made by the audit. See
[wire evidence and compatibility review](groq-strict-wire-audit.md).

**Second diagnostic trial, 29 November:** Subsequent separate owner approval
authorized one independently allocated request with identical parameters.
HTTP 400/json_validate_failed (output_validation), 2,672 ms; usage unknown.
No retry or model switch. Main application remains mock-only. Start-anchored,
bounded local message patterns now emit fixed categories only; raw messages and
all response headers are omitted from second-trial records. See
[preflight and second-trial result](g8-b2-second-trial.md). Earlier approval/status
statements below describe their historical checkpoints. No further call approved.

**Offline diagnostic update:** Non-200 JSON errors can now be inspected within a
4 KiB bound, retaining only finite allowlisted code/type/parameter metadata and
fixed summaries. Raw messages/bodies are never retained. The first consumed receipt
is unchanged and its discarded error cannot be recovered. No payload/model change
or second live request has been authorized. See [HTTP 400 audit](groq-400-diagnosis.md).

**29 November update:** A bounded transport and one-shot trial runner are prepared
in G8-B2. Historical no-sender statements below describe G8-B1. The application
remains mock-only. A later explicitly approved single request returned HTTP 400
(`invalid_request`), without accepted model output or usage. No retry is authorized;
see the live-trial record in `g8-verification.md`. Preparation details:
[the exact pending trial](g8-b2-preparation.md).

The owner changed the preferred provider to **GroqCloud**, because Groq access is
available and OpenAI API credits are unavailable. This is Groq, not xAI's Grok.
The `openai/` prefix in these Groq model IDs identifies the model family, not an
OpenAI API account. This change does not require OpenAI credits or embeddings.

## Documented compatibility

Primary `openai/gpt-oss-120b` and explicit alternative `openai/gpt-oss-20b` are
listed as production models. Account-specific availability remains untested.
[Official model catalogue](https://console.groq.com/docs/models).

Both are listed for strict JSON-schema output. We send Chat Completions
`response_format.type=json_schema`, `json_schema.strict=true`, every property in
`required`, and `additionalProperties=false` for objects. Pydantic still validates
the original contracts and their bounds locally. Provider tools/streaming are
omitted; LangGraph owns orchestration. This is structural compatibility, not a
claim about model accuracy or an account-level inference test.
[Structured outputs](https://console.groq.com/docs/structured-outputs).

The adapter uses `/chat/completions` under the configured Groq API base.
[OpenAI-compatible endpoint](https://console.groq.com/docs/openai).
`max_completion_tokens` and high reasoning are requested; unsupported parameters
such as `store`, log probabilities and Responses-API `text.format` are omitted.
[API reference](https://console.groq.com/docs/api-reference).

## Offline configuration

Copy the relevant placeholders from `.env.example` into the ignored local `.env`
when configuring later; do not overwrite existing credentials or commit that file.
No real key is needed for this phase.

```dotenv
LLM_PROVIDER=groq
LLM_MODEL=openai/gpt-oss-120b
GROQ_API_BASE=https://api.groq.com/openai/v1
GROQ_API_KEY=
LIVE_LLM_ENABLED=false
LLM_MAX_CALLS=0
LLM_MAX_TOTAL_TOKENS=0
LLM_MAX_TOKENS_PER_CALL=4096
LLM_MAX_INPUT_TOKENS=4096
LLM_MAX_OUTPUT_TOKENS=1024
LLM_TIMEOUT_SECONDS=30
LLM_MAX_RETRIES=0
```

`LLM_API_KEY` is reserved for the preserved OpenAI adapter. Groq never falls back
to it. `GROQ_API_BASE` accepts only the official HTTPS URL. An existing `.env`
containing the historical OpenAI selection overrides new defaults until its owner
updates it; this phase does not edit the real `.env`. Compose still runs the mock
application and does not forward a Groq key. No live switch is exposed in the UI.

`build_model(settings)` returns the existing mock. Explicit `mode="groq-offline"`
requires an injected fake transport and the Groq selection. No automatic provider
or model fallback exists. The factory rejects LIVE_LLM_ENABLED=true and all live
modes. Standalone `GroqClient` implements the existing `ModelClient` contract;
without offline mode it also requires the existing live gate and Groq credential,
but no HTTP sender is supplied. This phase cannot enable hosted application runs
merely by changing environment variables. Future activation requires separately
approved implementation/testing of transport and non-mock output contracts.

The transport contract is `(body, url, api_key, timeout, retries) -> GroqReply`.
Fake mode passes no credential, even when a local key is configured. A future
sender must honor the deadline, send one request without redirects/retries or
payload logging, and return status/headers/data without exposing provider bodies.

## Limits, error handling and telemetry

Call/token reservations are charged before each attempt and never refunded on
failure. Input envelope UTF-8 bytes plus 512 framing units provide a conservative
allocation; this is not a provider tokenizer or measured usage. Oversize requests
fail before dispatch; no silent truncation of evidence occurs. Output is capped
in the request and returned usage is checked against both allocations. Counts
default to zero; the configuration ceiling is 26 calls. Per-request timeout is at
most 30 seconds, retries zero. A shared `CallBudget` shares both atomic reservations
and a nonblocking request lock across clients. Use one client/budget per workflow.
Separate budgets/processes are not a durable project-wide spending limit.

HTTP failures (including 400/401/403/404/413/422/429 and server errors) block that
client, with no retry, sleep or fallback. A successful reply reporting exhausted
request/token allowance also blocks subsequent calls. Only numeric/time-like
allowlisted rate headers are retained. Unknown headers and provider error text
are discarded. Timeouts and transport exceptions are sanitized. Missing content,
tool calls, wrong model, incomplete output, duplicate JSON keys, nonstandard JSON,
missing/inconsistent usage and Pydantic failures never produce a validated result.

`client.records` retains provider/model identity, `offline_fake` or hosted mode,
reserved input/output, request count, measured latency, status/error category,
safe rate headers and known token usage (including unsuccessful parse attempts).
Those records contain no prompts, response text, keys or private reasoning.
This phase's usage numbers are controlled fake values, not billed API usage.
The existing graph report remains mock-labelled; a hosted result must not be fed
into that mock-only API/persistence path without separately approved contracts.

G5's isolated worker remains the hard runtime boundary for a blocking transport;
the client detects late returns but cannot interrupt an arbitrary Python callable
by itself. Do not use an unbounded transport outside that worker for live work.

## GroqCloud account limits and first-test gate

The checked free-plan table lists both models at 30 RPM, 1,000 RPD, 8,000 TPM and
200,000 TPD. Limits apply to the organization, with the first exhausted limit
governing. The owner's actual plan, credit balance, remaining quota and model
permissions have not been inspected. Check the console's Limits page; do not
substitute Developer-plan limits for free-tier availability. 429 and `retry-after`
mean stop this run, not automatically upgrade or retry.
[Rate limits and header definitions](https://console.groq.com/docs/rate-limits).
Existing full-workflow prompts can exceed a small account's token allowance;
the first isolated trial must not be taken as proof that a full workflow fits.
Measure usage before proposing any allocation increase or context-window change.

After separate approval, the minimum proposed trial is one synthetic decomposition
on the primary model, one process, one request, zero retries, a small input fitting
the account's remaining TPM and a 512–1,024 output-token cap including reasoning.
First privately configure a project key and inspect plan/credit/quota permissions.
Approve exact reservation and credit/cost limits, install/test a bounded sender,
and establish a durable project usage ledger before enabling shared live work.
Record actual identity/usage/latency and G4-check any later source citations. Stop
on refusal, truncation, malformed JSON, quota/authentication error or missing usage.
For the first decomposition trial, also check that returned claim offsets map
exactly to the synthetic input; structural validity does not prove interpretation.
No fallback to 20B occurs automatically; selecting it requires an explicit setting.
No 20-claim live benchmark, tier upgrade or G9 work is authorized by G8-B1.
