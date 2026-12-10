# Offline Groq strict-output wire audit

Subsequent owner-approved third-trial preparation is now documented in
[its preflight report](g8-b2-third-trial-preparation.md). Historical recommendations
below were not executions: only a separate low-effort allocation was later prepared,
and dispatch still requires explicit authorization.

29 November 2026. Starting checkpoint `34902a5` on `codex/groq-error-diagnostics`.
This audit makes no hosted request and creates no live-trial allocation. The
verified second-trial changes were still uncommitted at the start; they and this
audit are saved locally, excluding unrelated README/tmp work.

## Wire evidence

`tests/unit/test_groq_wire.py` invokes the real `GroqClient.complete` and
`GroqHTTPTransport.__call__` with the original synthetic input/settings, a fake
credential and an injected fake HTTPS connection. It captures the **bytes** passed
to `HTTPSConnection.request`, after production JSON serialization, without logging
headers or persisting the full prompt/body. The parser decodes these exact bytes
for inspection. The real sender's TLS, fixed endpoint and single-use checks still
run; the fake factory prevents any actual connection.

| Wire finding | Verified value |
|---|---|
| Method/path | POST `/openai/v1/chat/completions` |
| Body length | 940 UTF-8 bytes |
| Payload SHA-256 | `24d77095bd4d7efd0e45a3cff2addee3038fe838278a8b76745b0926d1f6bc79` |
| Allocation comparison | Exactly matches second consumed allocation's payload digest |
| Fields | model, messages, response_format, max_completion_tokens, reasoning_effort, stream |
| Model/effort/cap | `openai/gpt-oss-120b` / high / 1,024 |
| response_format.type | `json_schema` |
| response_format.json_schema.name | `Decomposition` |
| response_format.json_schema.strict | JSON boolean **true**, explicitly serialized |
| Streaming/tools | false / no tools field |
| Credentials in body | None; fake credential remains in the separate unprinted header |

The exact wire fragment includes `"strict": true`. Neither adapter nor serializer
removes it or converts it into a string. False, missing, null, numeric and string
values are tested to fail before connection dispatch. The sender/client/request
builder have no changes since the live attempt. Only safe diagnostics and the
separate runner were added around them.

**Conclusion:** client-side strict mode was explicitly enabled in the reconstructed
transmitted payload. The matching recorded digest is strong historical evidence;
we did not retain an actual TLS packet capture or a server-side mode receipt.
Offline reconstruction cannot establish whether Groq honored constrained decoding.
HTTP 400 alone is not evidence that our client silently used best effort.

## Schema and public-contract comparison

The wire schema is small: two object shapes, five total properties, one array,
one local reference, no recursion. The root requires claims/ambiguous; AtomicClaim
requires text/start/end. Both objects set additionalProperties=false. Current
decomposition has no optional or nullable fields. Only type, properties, required,
additionalProperties, items, $defs and $ref occur. All references resolve locally.
There are no network references, allOf/not/patternProperties, defaults, formats,
numeric/string/array bounds or annotations in the submitted schema.

An independent test checks this exact subset, including negative mutations. It is
not a full JSON Schema metaschema validator or a Groq constrained-decoder emulator.
Separate nullable-field tests verify a required value using anyOf(string,null),
rather than permitting property omission. Original Pydantic bounds (nonempty text,
nonnegative start, positive end, one-to-five claims) remain local and are tested
after structural validation; removing bounds from the wire does not remove them
from the accepted response contract. Input-mapping and G4 checks remain separate.

Official sources checked on 29 November:

- [Structured Outputs](https://console.groq.com/docs/structured-outputs): strict
  mode is listed for GPT-OSS 120B; all properties must be required and all objects
  closed. Nested objects/arrays, nullable unions and local definitions/references
  are documented. Strict uses constrained decoding; the page describes validation
  400s under best effort, while also inviting strict-mode 400 reproductions.
- [API reference](https://console.groq.com/docs/api-reference): Chat Completions
  requires messages/model; max_completion_tokens and high GPT-OSS effort are supported.
  Our omitted n uses the documented one-choice default; no unsupported extras occur.
- [Reasoning](https://console.groq.com/docs/reasoning): GPT-OSS supports low/medium/high;
  reasoning_format is unsupported for this family. It is absent from our wire.
  Reasoning is separate from answer content by default.
- [120B model card](https://console.groq.com/docs/model/openai/gpt-oss-120b): context
  131,072, maximum output 65,536; our small request/cap are below these limits.

No request-schema incompatibility or lost strict flag is confirmed. The second
trial's json_validate_failed remains a provider-reported output validation failure
despite explicit strict=true. A service implementation/combination discrepancy is
plausible. So is a reasoning/output-budget interaction, but usage, finish reason
and failed-generation content are unavailable. No particular constraint or provider
bug is proven. The first attempt's discarded diagnostics cannot be reconstructed.

## Offline comparisons and proposed single future trial

Tests prepare an equivalent schema with AtomicClaim inlined and $defs removed;
valid/missing-field examples behave identically under local structural checks.
This is a comparison fixture only, not an active request-builder change, and does
not establish remote compatibility. The existing schema is already small.

Recommended first controlled comparison, **only after separate owner approval**:
same provider/model, prompt, referenced strict schema and 1,024 output cap; change
only reasoning_effort from high to **low**. This isolates one supported parameter
for a trivial copying task, without increasing the output cap or weakening schema
validation. The local fake-sender comparison verifies all other fields stay equal.
It is a diagnostic hypothesis, not a proven remedy. Do not simultaneously inline
the schema, change the prompt or add include_reasoning/reasoning_format.

Use one newly approved independent allocation, request=1, retry=0, concurrency=1,
HTTP=15 s and worker=20 s. Existing two dispatch allocations remain consumed.
No third allocation, execution CLI, active low-effort switch or fallback was added.
Current production builder and both historical trial runners still use high.
Application inference stays offline; G8 remains PARTIAL, G9 unstarted.

## Verification

Focused wire/parser/transport/runner/provider tests: **146 passed (16.41 s)**,
including **23 new wire-audit cases**. Initial test formatting findings were fixed;
no behavioral test failed. Full regression/static and preservation results are
recorded at final sign-off below. Both live trials remain historical observations;
all comparisons in this audit use fake HTTP and no real credential.

Final sign-off: **415 passed in 606.04 s (10:06)** with `pytest --run-db --run-model`,
no skips, including the existing mandatory G4/G5 checks and cached CPU/fresh-schema
regressions. The long ingestion case uses a disposable test schema, not production
corpus records. Ruff lint/format (95 Python files), frozen-source validation,
OpenAPI, ESLint, TypeScript and both frontend render suites passed separately,
without rerunning the full default backend suite. All seven full-row PostgreSQL
fingerprints and migration `0004_workflow_runs` match before/after: 347 sections,
375 chunks, 347 section embeddings, 124 reference rows, 57 diagnostics; source
document/model profiles unchanged. Both consumed allocations and their five
artifacts, plus unrelated README, retain SHA-256 equality. Main application's live
flag is false. No Groq/OpenAI request, new allocation, benchmark, push/CI, paid
service, model download or G9 work occurred. No runtime request fix was necessary;
the verified correction here is missing wire-level regression coverage and clearer
documentation of the client/server uncertainty. No production payload changed.
