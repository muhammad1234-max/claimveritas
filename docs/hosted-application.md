# Local OpenAI application mode and budget policy

**Verified operation, 3 December 2026:** one separately authorized normal frontend
submission completed real decomposition/selection/assessment, G3/G4 and PG read-back.
Its one-use session is closed; the default app is mock-only again. See
`live-web-smoke-2026-12-03.md`. Historical grants do not enable future sessions.

Offline/mock mode is the default in `.env.example` and `compose.yaml`. The
historical `/presentation` view remains read-only and spends no credits. This
sprint authorizes **no** provider requests. The API key remains in ignored `.env`,
never a `NEXT_PUBLIC_*` variable or frontend response.

## One pipeline, three explicit modes

Normal submissions use the existing G5 graph, G3 hybrid retrieval and twelve-edge
audit allowlist, G4 span verification, deterministic routing, and G7 PostgreSQL
finalization/read/reviewer code. `ApplicationModel` reuses `request_body`,
`validated_output`, `validated_usage`, `OpenAIHTTPTransport`, `bounded_exchange`
and the existing lossless evidence packer. It does not copy the old three-request,
single-claim trial restrictions. Groq and all old allocators remain untouched.

`GET /api/v1/mode` identifies mock, live OpenAI, or explicitly injected **fake HTTPS**
test mode. Hosted reads require the OpenAI model identity and validated provider
audit. Mock results retain mock identity; there is no fallback. Hosted responses
omit `mock_scenario`. Historical presentation parsing still pins its accepted UUID.

The Responses configuration is `POST https://api.openai.com/v1/responses`, model
`gpt-6.1-sol`, low reasoning, strict `text.format` JSON Schema, `store:false`,
`tools:[]`, `service_tier:default`, `stream:false`. Pydantic bounds and original
offset checks remain mandatory after structural validation. Provider tools are
disabled; LangGraph orchestrates the local tools.

Official compatibility/pricing references checked 3 December 2026:
[model](https://developers.openai.com/api/docs/models/gpt-6.1-sol),
[Responses](https://developers.openai.com/api/reference/resources/responses/methods/create),
[strict output](https://developers.openai.com/api/docs/guides/structured-outputs?api-mode=responses),
[pricing](https://developers.openai.com/api/docs/pricing),
[rate limits](https://developers.openai.com/api/docs/guides/rate-limits).
Standard input/output prices are $2/$10 per million tokens. Reservations use
$5/$10 to cover the published short-context input/cache-write rates without
assuming cache discounts. These are estimates, not an invoice or verified balance.

## Bounds and asynchronous execution

| Bound | Normal hosted application |
|---|---:|
| User input / atomic claims | 1,500 Unicode code points / 1–5 |
| Reference hops / added sections | 2 / 10 per atom |
| Evidence-driven reformulations | At most 1 per atom |
| Maximum model requests | 26; policy may set a smaller cap |
| HTTP retry / fallback / concurrency | 0 / none / 1 per local project |
| Completion tokens per request | 1,024, including reasoning |
| Decomposition / selection / assessment / reformulation input allocation | 4,096 / 24,064 / 7,168 / 4,096 |
| HTTP deadline / isolated worker deadline | 45 s / 300 s |
| Frontend polling / interrupted-running deadline | 345 s / 330 s |

The input allocations are **serialized UTF-8 bytes plus 512 framing units**, not
actual token counts. Optional pinned `o200k` ordinary-token estimates are recorded
separately and are explicitly an unverified GPT-6 tokenizer proxy. Actual provider
usage is validated separately; reasoning is included in output, not charged twice.
The decomposition/reformulation ceilings exceed the old short diagnostic's 2,048
units so ordinary 1,500-character inputs can fit their production schemas/prompts.
No evidence is removed to reach a ceiling. Oversized necessary context stops safely.
G5's inherited `max_output_tokens` JSON-byte guard remains 8,192 bytes; it is not
the Responses completion-token cap, which remains exactly 1,024.

Hosted POST returns a saved `running` run with HTTP 202. Subsequent GET polling
does not dispatch a provider call. Mock submissions retain synchronous HTTP 200.
Closing/reloading the browser does not resubmit. Reuse the same request UUID for
read-back; failed or interrupted runs are nonresumable. No queue, streaming or
second pipeline was added. Five expensive atoms can exhaust the 300-second or
financial allowance; that is a visible safe stop, not a guaranteed complete verdict.

## Durable session accounting

`artifacts/openai-sessions/<UUID>/manifest.json` binds all application Python
sources, corpus SHA, provider/configuration and per-run/session caps. A separate
digest-bound owner approval expires within two hours and records **fresh minimum
available** credit/day headroom/model/pricing/limits, including the status of split
limits. A flag, key, old experimental grant or project budget warning is insufficient.

An OS project lock spans asynchronous execution. Exclusive fsynced files record
run admission, worker claim, each request reservation **before** network dispatch,
sanitized outcome and completion. A known response settles to conservative actual
usage-derived cost, releasing unused reservation; standard cost is recorded too.
Unknown usage retains the entire reservation and stops the session. No old grant
is reset. Parent interruption blocks further worker dispatch and re-admission.

Admission checks both per-run and session requests, money and tokens before every
call. It does not reserve twenty cases' worst-case cost at once. Separate web/API
processes share the same lock/journal. This is local single-owner protection, not
public multi-user authentication or tamper resistance against the filesystem owner.

The inherited unconditional 65-second gap is replaced only in this new policy by
**65-second rolling admission**: hold each full token/request reservation through
response completion plus 65 seconds; require totals below 90% of freshly confirmed
RPM/TPM and any separate input/output limits. Provider numeric limit/remaining
headers, when present, further restrict admission; they never enlarge it. At the
reported 1,000,000 TPM / 5,000 RPM, one maximum 26-call five-atom reservation is
well below the minute allowance; artificial fixed gaps are unnecessary. A lower
limit blocks dispatch instead of weakening protection or silently waiting/retrying.
Daily limits/headroom and credit still require fresh owner confirmation.

## Future owner-approved operation — do not execute now

1. Keep `.env` at the repository root, edit `OPENAI_API_KEY` locally; never paste it
   into chat, shell history or Git. Leave `LIVE_LLM_ENABLED=false` during preparation.
2. Prepare a policy with `scripts/openai_session.py prepare` and explicit caps. This
   creates only `manifest.json` and `authorization-required.json`, **no grant**.
3. Review its UUID/digest, source/code bindings and exact spending/request limits.
   Obtain fresh dashboard evidence and separate owner approval for that digest.
4. Only after approval, record the matching owner/account JSON with
   `scripts/openai_session.py record-owner-approval --session <UUID> --manifest-sha256 <SHA> --account-evidence <ignored-local-json> --owner-authorized`.
   Copy `docs/openai-account-evidence.example.json` to an ignored local artifact
   file and enter genuinely confirmed values. Its null placeholders deliberately
   fail validation; it contains no key. Do not treat a copied template as approval.
   The JSON follows `OwnerApproval`, with current quota values and genuine owner
   declarations; do not invent a balance or automate confirmation.
5. Set `OPENAI_SESSION_ID`, `APP_INFERENCE_MODE=openai`, `LIVE_LLM_ENABLED=true`,
   `LLM_PROVIDER=openai`, `LLM_MODEL=gpt-6.1-sol` locally. Host development can use
   the ordinary backend; Docker uses `docker compose -f compose.yaml -f
   compose.openai.yaml up -d --build backend frontend`. The override passes the key
   only to the backend and mounts the private session journal. Never print expanded
   Compose configuration containing credentials; use `config --quiet`.
6. Confirm the displayed mode and approved claim, submit once, retain the run UUID,
   read results/accounting, then disable hosted flags and return to normal Compose.
   Do not automatically retry or create a replacement session after failure.

Use one hosted deployment at a time: host **or** Docker. Cross-platform Windows/
container shared-file locking has not been independently validated; do not run
both live deployments concurrently. The per-request exclusive journal and unknown-
usage stop remain additional protection. Legacy `LLM_MAX_*` fields are for older
protocol adapters, not permission to bypass the normal session manifest.

`GET /api/v1/runs/<UUID>/accounting` exposes only sanitized calls, known/unknown
usage, estimates and outstanding reservations. It does not expose a key, prompt,
raw rejected response, hidden reasoning or authorization file. HTTP 429, refusal,
incomplete/invalid output, missing usage, budget/timeout/source failure stop further
dispatch; G5 routes to review or a failed run. One query reformulation is a new
bounded reasoning stage after inadequate evidence, **not** an HTTP retry.

The separately authorized version-2 benchmark policy is narrower than a general
continuation mode: only a terminal, fully accounted decomposition-output failure
can allow the next case, with no retry of the failed case. All other safety stops
remain. Normal web/version-1 policies retain their existing behavior. The normal
OpenAI decomposition wire now requests exact passages; Python derives unique
Unicode offsets before returning the unchanged G5/API contracts. See
`g8-decomposition-recovery.md` for exact matching and policy requirements. Neither
this documentation nor a prepared manifest enables live inference.

## Version-3 benchmark capacity

Prepared capacity policies use `continue_accounted_case_failures_v1`. Each
operation shares a 57,952-unit maximum input allowance, further limited by the
remaining case/session budget. HTTPS accepts at most 57,440 UTF-8 body bytes.
A full 1,024-output-token reserve fits the original $0.30 case ceiling. Earlier
policy versions retain their existing fields and limits.

Terminal cases with completed, fully accounted HTTP 200 model-output failures or
safe local admission denials can permit the next case under this explicit policy.
The scorer retains each such case as failed. Provider, unknown-usage, global
budget/rate, source/citation-integrity and unclassified failures stop the session.
See [capacity and failure definitions](g8-admission-recovery.md).

When private session journals are unmounted, saved results remain readable and
the accounting endpoint returns HTTP 503 with a sanitized unavailable message.
