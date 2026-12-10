# Offline diagnosis of the first Groq HTTP 400

29 November 2026. No further provider request is authorized or executed here.
The consumed `initial-groq-decomposition-v1` allocation and its receipt remain
byte-for-byte unchanged. Branch: `codex/groq-error-diagnostics`, based on `4b2fada`.
The uncommitted first-trial documentation is preserved in this checkpoint; unrelated
README/tmp work is excluded.

## Finding

The root cause is **not established**. The original non-200 body was discarded,
so its provider message/code cannot be recovered offline. The receipt's
`invalid_request` is our mapping of HTTP 400, not an observed provider error code.
Do not treat any synthetic diagnostic fixture as the original provider's response.

The actual builder was reconstructed against the saved prompt/schema/model and
allocation. Serialized input allocation still matches 1,452; no credentials are
part of the request JSON. No incompatible field has been confirmed. Consequently,
the request builder, model, schema, Pydantic models and trial limits are unchanged.

| Check | Offline finding |
|---|---|
| Method / endpoint | POST, fixed Groq HTTPS `/openai/v1/chat/completions` |
| Model | `openai/gpt-oss-120b`, documented for strict output; account access unproven |
| Body | model, messages, response_format, max_completion_tokens, reasoning_effort, stream only |
| response_format | json_schema, named Decomposition schema, strict=true |
| JSON Schema | Object root, array of AtomicClaim objects; required matches every property; objects closed |
| References | Local `$defs` / `$ref` syntax explicitly documented |
| Other keywords | Only type/properties/required/additionalProperties/items/$defs/$ref present |
| Limits / reasoning | 1,024 output tokens, high reasoning; documented names and supported effort |
| OpenAI-specific options | No Responses `input`/`text.format`, store, logprobs or provider tools |
| Authentication | Bearer header assembled privately, debug disabled, verified TLS; formatting tested with fake credential only |

[Groq API reference](https://console.groq.com/docs/api-reference) documents the
endpoint, completion cap and GPT-OSS high reasoning. [Structured-output docs](https://console.groq.com/docs/structured-outputs)
document strict closed objects and reusable subschemas. [Reasoning docs](https://console.groq.com/docs/reasoning)
explicitly distinguish GPT-OSS from Qwen: GPT-OSS does not support reasoning_format,
but our request never sent it. Do not apply the Qwen raw/parsed/hidden workaround
to this model. A schema structurally matching documentation is not proof that the
deployed service accepted it.

## Ranked hypotheses, not conclusions

1. Provider-side request/schema acceptance or deployment mismatch. HTTP 400 is
   consistent with request rejection; all inspected public parameters look valid.
   No particular schema keyword or parameter is implicated by retained evidence.
2. Provider generation/limit handling rejected completion. High reasoning and the
   1,024 cap make output-budget interaction worth checking, but no finish reason,
   usage or generation code was returned to us. Strict-mode documentation reduces
   confidence in an ordinary schema-generation-failure explanation. It is not
   evidence to increase tokens or relax strict validation.
3. Account/model policy or other undocumented combination constraint. Public model
   support does not establish per-account access. HTTP 400, rather than typical
   authentication/permission/not-found statuses, makes a simple credential/model
   entitlement error a lower-priority hypothesis. Authentication remains inconclusive.

The only established defect is lost diagnostic visibility, not a proven bad payload.

## Corrections

Non-200 errors (4xx/5xx) now read at most 4,096 bytes plus one oversize-detection
byte under the existing deadline. Redirect bodies remain unread and unfollowed.
Malformed/duplicate-key/nonstandard JSON, excessive bodies, encoding/type anomalies
and read failures produce fixed diagnostic-status labels without raw content.
Known HTTP statuses remain recorded even if reading diagnostics reaches its deadline.
Success-response deadline behavior and the 20-second process boundary are unchanged.

Only optional error.code, error.type and parameter paths from finite allowlists
are retained. Parameter paths are at most 128 characters and use known request/
schema components and bounded array indices. Unknown/injected/overlong identifiers
are omitted, not truncated into plausible identifiers. The parser is intentionally
not exhaustive: missing/unknown codes stay unknown. Provider error.message,
failed_generation, arbitrary headers, complete prompts and bodies are always ignored.
Human summaries are local constants, never provider prose. The client re-sanitizes
even injected transport diagnostics before adding them to telemetry. Reports stay
under 512 characters in tests. Error categories, failed reservations, client blocking,
no retries/fallback, credential isolation, request caps and strict G4 safeguards remain.

No new dependency was added. JSON-schema tests check the actual wire subset,
local reference resolution and original Pydantic constraints; they do not claim
execution of an external full JSON Schema metaschema engine. Both current payload
and historical receipt reconstruction are tested, along with fake HTTP 400 replies.

## Proposed second trial — not implemented or authorized for dispatch

After separate approval only: one independently recorded allocation, e.g.
`second-groq-decomposition-diagnostics-v1`, with its own immutable reservation/result.
Keep the first reservation consumed; do not rerun/reset its existing CLI. Review
the new allocation before dispatch. Use the same primary model, synthetic claim,
strict schema, high reasoning, 1,024 cap, one request, zero retries/concurrency one,
15-second HTTP / 20-second worker limits. The meaningful change is safe error
diagnostics, not a speculative parameter tweak. If a recognized error identifies
an unsupported parameter, fix it offline and seek new approval rather than retry.
Human annotation and the 20-claim live benchmark remain outside this task.

## Verification record

Initial targeted protocol tests passed 95 cases. A new late-diagnostic fixture then
failed once because its GroqReply import had been removed as unused before the
fixture was added (95 other cases passed). The missing test import was restored;
the focused set passed 96 cases. After adding independent schema/serialization
coverage, all 18 diagnostic-specific cases passed (3.09 s). Formatting findings
were corrected. No assertion was relaxed to hide an implementation failure.
The final full regression passed **366 tests in 551.20 s**, including all local
DB/model opt-ins. The saved-payload audit confirms no request change. Provider
failures remain fail-closed; safe telemetry is the only new output surface.

Final `scripts/verify.py` completed successfully: default backend regression,
Ruff lint/format, OpenAPI contract comparison, frozen snapshot validation,
ESLint, TypeScript and both frontend render checks. `scripts/docker_smoke.py`
passed against local PostgreSQL/API/frontend. All seven before/after database
fingerprints and migration `0004_workflow_runs` match (347 sections, 375 chunks,
347 section embeddings, 124 reference rows and 57 diagnostic rows). The original
reservation, result receipt and unrelated README retain their recorded SHA-256
values. No corpus, embedding, reference classification or application live-mode
configuration was changed. No second allocation or network dispatch was made.
