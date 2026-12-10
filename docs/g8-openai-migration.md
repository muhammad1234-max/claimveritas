# G8 OpenAI offline migration — 30 November 2026

Branch `codex/g8-openai-migration` starts at `3ce2289`, which preserves the verified
Groq execution documentation after code checkpoint `2f6acb9`. README/tmp are
unrelated and retained. G0–G7, benchmark material, Groq adapters and all consumed
allocations/results remain in history and on disk. No Groq allocation is reused.

## Compatibility and configuration

Preferred provider/model: OpenAI / `gpt-6.1-sol`. Responses endpoint:
`POST https://api.openai.com/v1/responses`. The official model page confirms
Responses, structured output and `reasoning.effort: low`. Reused the existing
`openai_preparation.request_body`, adding an explicit low-effort option while
retaining the old protocol fixture default. Strict schemas reuse the established
schema conversion, followed by structural and original Pydantic validation.

Wire format uses `text.format` with `type: json_schema`, `strict: true`, required
fields and closed objects. `store: false`, `tools: []`, `stream: false`,
`service_tier: default`, `max_output_tokens: 1024`; no background mode, hosted tools,
agent delegation, HTTP retry or provider fallback. LangGraph owns orchestration.
Reasoning tokens are included in output usage/cap. Refusals, incomplete status,
unexpected message/tool/model/tier, invalid JSON/schema, unknown/inconsistent usage,
HTTP errors and timeout all stop. Usage detail objects are validated when present.

Settings defaults, `.env.example` and ignored local provider/model selection now
prefer OpenAI. Use `OPENAI_API_KEY` in ignored `.env`; no key was requested in chat,
printed or copied. The legacy `LLM_API_KEY` exists only for old protocol fixtures;
the new live readiness check explicitly requires `OPENAI_API_KEY`. Main
`LIVE_LLM_ENABLED` remains false and the public application remains mock-only.
Legacy Groq preparation explicitly selects its historical model independently of
the new default; no historical manifest or reservation is rewritten. Changed code
bindings mean historical manifests must be inspected at their original checkpoint,
not recycled as new authorizations.

## Workflow reuse and isolation

`OpenAIOfflineModel` implements the same ModelClient boundary. It reuses existing
lossless window/alias packing, complete persisted source provenance, G3 retrieval,
audited references and G4 checks. The Groq helper's deterministic transformation
is reused, but its model client is never invoked. The graph now recognizes the
provider-neutral `AuditedModelClient` protocol instead of a Groq-specific class.
`OpenAIOfflineService` reuses G7 transactional persistence, reload/G4 checks and
review behavior with a distinct, explicitly offline OpenAI model ID and audit.
Public frontend contracts and verdict states are unchanged.

Diagnostic workflow: decomposition → G3 retrieval/reference traversal → selection
→ G4 verification → assessment → verdict/persistence. One atomic claim, three
requests maximum, no reformulation only in this diagnostic profile. Established
normal graph reformulation policy remains unchanged. Embeddings stay local.

The new client accepts only the fake Responses transport, exercising the production
HTTPS sender through injected in-memory connections: fixed host, POST path,
authorization construction, UTF-8 serialization, deadlines and bounded responses.
`OpenAIHTTPTransport` is implemented but never wired to live dispatch by the
application. The offline client has no live grant writer and cannot spend credits.
The existing isolated G5 worker
remains available; its established hard deadline is unchanged. This migration
does not claim an operational live OpenAI CLI or account access.

## Durable request and dollar budget

Each allocation exclusively creates an OpenAI-specific consumed record. Every
dispatch reserves its stage/input/cost/payload hash durably before fake exchange;
outcomes record safe status, latency and usage. Restarting/reopening the same
directory fails. A pending reservation cannot be refunded or used for redispatch.
Failures block further calls; the lock enforces concurrency one. The shared bounded
HTTP helper enforces 15 seconds. No live authorization was created.

Official published standard short-context pricing: $2/M input and $10/M output.
Cached input discounts are not assumed. Planning instead reserves **$5/M input**
to cover the published short-context cache-write rates, and $10/M output, without
claiming the resulting ceiling is an invoice or actual spend. Rates require
revalidation before live execution. Default/global standard tier only; other
tiers/regions, long-context billing or tool charges are not authorized.

| Stage | Input token planning ceiling | Output cap | Conservative USD ceiling |
|---|---:|---:|---:|
| Decomposition | 2,048 | 1,024 | $0.02048 |
| Evidence selection | 24,064 | 1,024 | $0.13056 |
| Assessment | 7,168 | 1,024 | $0.04608 |
| Total | 33,280 | 3,072 | **$0.19712** |

These are conservative wire UTF-8-byte-plus-512 input bounds, not tokenizer
measurements or actual provider tokens. They differ from the Groq tokenizer
estimates; they reserve the whole Responses schema/envelope without claiming a
GPT-6 tokenizer match. Over-cap evidence fails before dispatch; no legal text is
silently pruned. Actual returned usage must be internally consistent, within its
reserved input bound/output cap and recorded separately. At standard uncached
rates the same maximum usage would be $0.09728. The implemented allocation ceiling
is $0.20 and is not increased on failure; no discount is relied upon.

No remaining credit balance has been verified. Approximate $5 reported by owner
is not a fresh balance observation. `live_blockers` requires a fresh finite
verified credit amount, account/model access and limits, a separate OpenAI
allocation/approval and an enabled approved sender. Budget notifications at the
provider are not hard caps. Unknown usage preserves the full reservation and
blocks recovery/continuation. Usage-derived dollar accounting is a conservative
estimate, not provider billing confirmation.

## First proposed experiment — NOT authorized or executed

One decomposition request only, same Article 11 claim:

> The technical documentation of a high-risk AI system shall be drawn up before that system is placed on the market or put into service and shall be kept up-to-date.

Use OpenAI `gpt-6.1-sol`, low effort, strict Decomposition schema, output 1,024,
input planning ceiling 2,048, cost ceiling $0.02048, zero retries, concurrency one
and 15-second HTTP deadline inside the existing isolated worker. A 1,024-token
reasoning/output allowance may produce incomplete output; fail safely rather
than automatically increasing it.

Before execution: owner enters the key using a local editor in ignored `.env`
(`OPENAI_API_KEY=...` locally only), confirms the current credit balance and account
model entitlement/rate limits from the OpenAI console without sharing a key,
confirms standard billing/tier and no unexpected charges, and reviews a newly
prepared independent manifest/digest. Review and wire the bounded sender behind
fresh-credit and digest-bound OpenAI authorization separately before approving it.
Neither an environment flag nor any historical Groq approval grants access.
No executable live command is provided by this offline-only migration.

After a separately approved successful one-request diagnostic, a full workflow
needs another independently approved allocation. Do not jump to the benchmark.

## Official sources checked

- [Model support and low effort](https://developers.openai.com/api/docs/models/gpt-6.1-sol)
- [Responses request format](https://developers.openai.com/api/reference/resources/responses/methods/create)
- [Strict schemas, refusals and supported subset](https://developers.openai.com/api/docs/guides/structured-outputs)
- [Reasoning and output budgets](https://developers.openai.com/api/docs/guides/reasoning)
- [Published pricing and cache-write tiers](https://developers.openai.com/api/docs/pricing)

No live OpenAI or Groq requests, benchmark, account upgrade, GitHub push, CI change
or G9 work is authorized or performed in this phase.

## Verification evidence

- New OpenAI unit cases: **16 passed (6.65 s)**, including wire strict/low/default
  tier/no-tool/no-store settings, cost arithmetic, durable no-reopen, usage details,
  credit gate, live-factory denial, malformed output, refusal/incomplete, usage
  mismatch, output cap, rate/auth errors, unexpected model/tier and timeout.
- Final four-verdict real-corpus/local-DB tests: **4 passed (100.42 s)**. Only model
  responses were fake. Actual G3, audited-reference exclusions, G4 original slices,
  graph transitions, persisted audit, saved-result reload and reviewer history pass.
- Ruff lint/format passed (129 files), OpenAPI matches, snapshot check passes
  (347 sections, 124 resolved occurrences including 12 reviewed; 57 diagnostics).
- ESLint, TypeScript and both frontend render suites pass, including rejected
  quotation variants, four verdicts, review controls and error states.
- Backend/frontend Docker builds, final backend rebuild, local DB/migration and
  HTTP/frontend operational smoke pass with live inference disabled. No volumes
  removed. Frozen table fingerprints/migration match the pre-migration baseline.
- Final scoped secret check: 19 changed/new files, no signature or actual-key matches;
  main live flag false, preferred provider OpenAI, local OpenAI key absent. Eight
  historical artifact hashes plus README hash match. Latest consumed Groq manifest
  digest/stop state and single request reservation match; no reset/reuse.

Failures were retained rather than hidden: initial fake output omitted required
`ambiguous`; initial graph attachment was Groq-type-specific; two test files shared
a collection name; the inherited fixture mapped contradiction to support; a legacy
Groq helper relied on the old default. Corrected those defects without weakening
contracts. A restricted default run stalled and was terminated. A concurrent unit
deadline case failed before reservation during cold startup; isolated rerun passed
unchanged (one passed, 15.13 s), retaining its original hard deadline assertion.
All provider tests run under pytest-socket's disabled-network default; only local
PostgreSQL integration fixtures allow loopback. No real-model accuracy is measured.

Final unit regression checkpoint: **509 passed / one failed / one deselected
(120.40 s)**. The remaining failure was a second legacy Groq fixture relying on
the former default; selecting Groq explicitly fixed it (**one passed, 3.87 s**).
The deselected hard-deadline case separately passed unchanged as recorded above.
Together these checks verify all **511 current unit cases**, without claiming
that the first broad run was clean. No production guard was relaxed for a test.

Full opt-in run (local DB/cached CPU model, fake hosted transports): **554 passed,
34 failed (1,232.51 s)**. It had loaded the old Groq-default-dependent fixtures
before they were corrected. Every failure was a unit case affected by those two
fixtures. Full failed-case rerun after correction: **34 passed (16.23 s)**. The
five cases added after initial collection (two new units and three additional
OpenAI verdict paths) passed in the targeted runs above. Thus current coverage is
**593 verified cases across full and targeted runs**, not a claim that one final
fresh full-suite invocation passed. No failing check remains unresolved. All
82 current integration cases are covered by the full run plus the added paths.

Remaining blockers: no local OpenAI key, no verified current credit balance, no
account model entitlement/rate-limit confirmation, and no enabled live sender or
new digest-bound OpenAI approval. These are live-readiness blockers, not simulated
account proofs. No live experiment is authorized by this offline migration.

Final transport refinement after the first migration commit: added the fixed-origin
bounded HTTPS sender and routed fake tests through that exact serializer using
in-memory connections. It is not enabled for live dispatch. All **16 OpenAI unit
cases passed again (2.54 s)** and **four end-to-end cases passed again (19.49 s)**.
Final backend image rebuilt and operational smoke/database hashes checked again.
No new model contract or request budget changed and no hosted request occurred.
