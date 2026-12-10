# G8 scoped local Groq trial runner

29 November 2026. Starting checkpoint `74f0654`, branch
`codex/groq-error-diagnostics`. **Preparation/offline verification only. No live
request is authorized or sent.** The owner confirmed base 120B account caps of
30 RPM / 1,000 RPD / 8,000 TPM / 200,000 TPD. Separate input/output caps and available
headroom remain unknown; confirmation of base limits does not establish either.

## Execution design

`scripts/groq_workflow_trial.py` is a host-local CLI, independent of Next.js and its
120/125-second proxy/browser deadlines. It uses the actual G5 isolated LangGraph,
unchanged G3 retrieval/audited traversal, G4 source verification and the existing
`WorkflowService` transactional PostgreSQL persistence. The exact input remains:

> The technical documentation of a high-risk AI system shall be drawn up before that system is placed on the market or put into service and shall be kept up-to-date.

One atomic claim is admitted. The normal success route is decomposition → G3
retrieval/traversal → span selection → G4 → assessment → final G4 serialization →
stored result. The existing optimized prompts/source windows and original strict
JSON schemas/Pydantic output models are reused. Reformulation is disabled only
for this experiment; normal graph settings retain one. Empty evidence may end
after two provider calls; errors can stop earlier. Three is a maximum, not a
requirement to spend three calls on a failed run.

The CLI uses a separate `TrialService` and CLI response model. Small persistence
hooks select model identity, assessment mode, audit validator and reasoning label;
SQL writes, immutable rows, provenance validation, source serialization and result
retrieval remain shared. No migration is needed. Fake results remain `mock` and
`offline-scripted-mock`; a separately authorized hosted result uses `hosted` and
`groq:openai/gpt-oss-120b`, with a strict hosted-provider audit. The regular API's
contract remains mock-only and refuses hosted rows instead of mislabelling them.
There is no web live switch, endpoint expansion or frontend timeout increase.
The inherited `mock_scenario` storage field is an unused legacy request selector
for hosted trials; it is not a preset verdict. Actual execution is identified by
the explicit assessment mode, model identity, audit and dispatch receipts.

## Request and token limits

| Stage | Paired fixture input estimate | Input estimate ceiling | Completion cap |
|---|---:|---:|---:|
| Decomposition | 828 | 1,024 | 1,024 |
| Evidence selection | 4,953 | 5,632 | 1,024 |
| Evidence assessment | 1,343 | 2,048 | 1,024 |
| Total | 7,124 | 8,704 | 3,072 |

The fixture requires **10,196 estimated tokens including maximum completions**;
the experiment ceiling is **11,776**. These are estimates using the pinned local
GPT-OSS ordinary tokenizer and 512-token framing allowance, not actual provider
usage. Wire bytes/byte-framing allocation units remain separate fields. Completion
caps include reasoning and final output together. Hidden reasoning is not saved.
Actual provider usage is retained separately if returned and valid. Missing,
inconsistent or over-reservation usage stops execution; it is never assumed zero.

The complete input/quote preservation and known bounded-window limitations from
[the optimization report](g8-groq-optimization.md) remain in force. No quote, legal
qualification, corpus section, embedding or reference classification was changed.
Real model span choices and output sizes may differ; over-cap context abstains/
routes to review instead of being silently shortened.

## Pacing and deadlines

A request pacer waits **before** model-client/HTTP timing starts. It enforces at
least 65 seconds **after the previous response finishes**, using monotonic timing
and also checking journal timestamps. This clears late output-token charging from
the earlier minute window; start-to-start spacing alone does not establish that
property for separate output caps. The model-wide lock covers pacing and dispatch; overlapping calls are
rejected. It never waits/retries after a provider failure, exhausted budget or
unknown request. Journal receipt validation is checked before the next wait.

Each request has a 15-second socket/HTTP cap and an independent 15-second wall
deadline, including DNS. Python's connection setup resolves DNS before applying
the socket timeout, so that timeout alone is insufficient. The scoped sender runs
in a daemon owned by the disposable worker and binds its original absolute deadline
into the HTTPS sender. If DNS/thread startup returns late, the sender cannot issue
a late POST. A timed-out in-flight request remains consumed/unknown; no subsequent
request is allowed. Worker exit/parent cleanup stops any still-blocked daemon.

The existing parent process enforces **240 seconds** for worker startup, caches,
tools, all waits and requests. A next request is refused if waiting plus its full
15-second allowance cannot fit. Existing process cleanup can add up to 2.2 seconds
plus OS overhead. Parent DB setup/finalization are separate from the worker cap:
the scoped engine uses 5-second connection/pool/statement limits, a 2-second lock
limit and PostgreSQL 17's 10-second transaction limit. This is not a promise that
the entire CLI exits exactly at 240 seconds. No frontend timeout participates.

65-second response-end spacing places the three requests in separate minute windows. Largest
declared window is **6,656** estimated tokens (5,632 + 1,024), below the effective
**7,200** allowance (90% of confirmed 8,000 TPM). Two gaps plus three full HTTP
allowances consume **175 seconds**, leaving 65 seconds in the worker budget for
other work. This is sufficient for the planned shared TPM budget **conditional on
exclusive organization headroom, confirmed split limits and timely local tools**;
it is not a measured live latency guarantee. A 429 or deadline stops the attempt.

[Groq's official documentation](https://console.groq.com/docs/rate-limits) states
that limits are organization-wide and may include ITPM/OTPM. Hover over TPM in the
console to inspect the breakdown; do not assume missing information means none.
The first actual response's allowlisted headers are recorded, and insufficient
reported daily-request headroom blocks a later call. Header token remaining is TPM,
not daily tokens; it is not misused as a TPD measurement.

## Durable authorization and failure recovery

The manifest binds one run UUID, exact claim/source/schema/code/lock/profile hashes,
three-stage plan, mode and quota proof. Exclusive flushed/fsynced records protect
preparation, separate owner approval, invocation claim, authorization consumption,
worker claim and every numbered request/outcome/validation receipt. Invocation is
claimed before reserving the database run or spawning a worker. Consumed records
are not reset, refunded, deleted or reused, including uncertain failures.

Hosted approval is a separate `owner-approval.json` bound to the manifest digest.
Preparation and `--execute-approved` do not create this approval. The helper that
records it may only be called after explicit owner execution permission and a
passing fresh preflight. A hosted worker requires that approval, owner-scoped
authorization and a worker claim before constructing the real sender. The main
environment remains `LIVE_LLM_ENABLED=false`; live budget permission exists only
in that admitted worker's private in-memory settings. The key is loaded as a
`SecretStr` from ignored local `.env`, never from arguments, prompts or quota JSON.
Offline senders receive no configured key; hosted-branch unit tests use explicit
dummy credentials and fake HTTPS connections only.

A SQL run UUID is reserved before model work; existing unrelated UUIDs are rejected.
Concurrent/repeated invocations cannot claim another worker. The existing G4 and
audited-path checks run on final persistence and saved reads. Failed workers leave
bounded failure/review results or an interrupted running row. `--read` retrieves/
recovers the stored run and journal only, never a model. Expired running rows use
the existing running-to-failed transition; nothing is redispatched. A crash after
DB commit but before the CLI receipt is recoverable from the stored UUID.

Receipts distinguish estimated tokens, byte allocations, synthetic usage and real
provider reports. A reservation is only an upper bound on possible dispatches;
missing response receipts do not prove that zero or one request reached Groq.
The CLI reports possibly-dispatched slots and known HTTP responses separately.
Errors retain only bounded allowlisted metadata, never raw messages, bodies,
headers, credentials or full prompts. Ctrl+C gives a bounded recovery instruction.

## Current account gate

The template `docs/groq-cli-quota.example.json` records the four confirmed base
caps while retaining unknown split/headroom fields. Live preflight requires:

- Owner-confirmed separate ITPM/OTPM or an explicitly checked shared-only cap.
- At least 6,258 input TPM and 1,138 output TPM if split limits apply, for 10% margin.
- At least 7,396 currently available minute tokens, 13,085 remaining daily tokens
  and four remaining daily requests, plus no competing organization traffic.
- Free/no paid overage confirmation and a headroom observation no older than
  300 seconds, checked again before each hosted request. Do not synthesize fresh
  timestamps from old observations or infer remaining quota from base caps.
- Verified local caches/source/code bindings, main app offline, local key present,
  and separate explicit execution approval for this exact new allocation.

The console check supplies headroom; no unapproved API probe is used. If a proof
expires before approval/dispatch, prepare a new allocation/proof and preserve the
old records. No upgrade, automatic fallback or paid-overage setting is changed.

## Commands and proposed future procedure

From the project directory:

```powershell
# Safe default: no model request and no allocation. Currently returns BLOCKED.
.\backend\.venv\Scripts\python.exe scripts/groq_workflow_trial.py

# Entire offline pipeline, fake HTTPS and virtual 65-second waits. Unique ID required.
.\backend\.venv\Scripts\python.exe scripts/groq_workflow_trial.py --run-offline --allocation offline-check-01

# Saved-result/journal retrieval only; never redispatches.
.\backend\.venv\Scripts\python.exe scripts/groq_workflow_trial.py --read --allocation offline-check-01
```

One actual offline CLI probe in this phase used allocation
`offline-scoped-preparation-v1`, saved run UUID
`f7d4e5ee-aa83-4774-9c10-5fabdc3bbb0f`, and completed with three fake requests,
scripted SUPPORTED, actual provider usage null and zero hosted requests. Its consumed
files remain intact even though later code changes invalidate re-execution bindings.
Use `--read`, not re-running or editing that allocation.

**Future only, not authorized or executed here:** after confirming all remaining
quota facts, put the proof in an ignored artifacts file without keys. Prepare:

```powershell
.\backend\.venv\Scripts\python.exe scripts/groq_workflow_trial.py --prepare-live --allocation art11-live-cli-v1 --quota-file artifacts/groq-cli/account-proof.json
```

This writes a pending manifest only if preflight passes. Review its UUID/digest and
fixed limits, then ask for explicit owner approval of **one** verification with at
most three requests. After that permission, `approve_live_once` records the bound
approval; it is not called automatically by the CLI. Only then may the approved
operator dispatch:

```powershell
.\backend\.venv\Scripts\python.exe scripts/groq_workflow_trial.py --execute-approved --allocation art11-live-cli-v1
.\backend\.venv\Scripts\python.exe scripts/groq_workflow_trial.py --read --allocation art11-live-cli-v1
```

Current real `--prepare-live --allocation art11-cli-v1` was rejected with the
unconfirmed quota/free-overage gates, and no project live manifest or approval was
created. These future commands are documentation, not present execution permission.
The host has the pinned tokenizer cache; it is not mounted into the normal web
container, and the CLI needs no web-container configuration change.

## Verification record

Existing workflow/audit/persistence slice: **75 passed (117.00 s)**. New runner and
HTTP-focused suite: **48 passed (177.04 s)**, including fixture-only hosted-wire
execution, pacing/deadline tests, real G3/G4/database persistence, failure paths,
interruption and duplicate/concurrent invocation denial. Unit approval artifacts
are synthetic test data, not project live authorizations.

Initial focused attempts retained two setup failures: editing bound source while
a test was running correctly triggered binding-drift denial (16 passed/one failed);
a cold worker hit the 10-second test-only deadline before any request, invalidating
an assertion that exactly one slot must exist (19 passed/one failed). Tests now
keep bindings stable and report zero/one actual reservations honestly, allowing the
independent HTTP deadline or reduced test worker cap to stop first. Production
240-second and 15-second ceilings were not increased. Ruff findings were corrected.
An initial broad regression was interrupted before a complete result to strengthen
the 65-second anchor from dispatch start to prior response completion. It is not
counted as passing. A virtual-clock test covers three full 15-second requests plus
two complete 65-second waits (175 seconds). The focused response-end timing case
passed independently (**one passed, 6.87 s**); the final complete run follows.

Final complete regression: **566 passed, no skips, in 860.81 s (14:20)**:

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m pytest --run-db --run-model -x
```

This includes the 543 previous cases and 23 new cases. Ruff lint/format (123 Python
files), OpenAPI consistency, frozen snapshot, ESLint, TypeScript and both frontend
renderer checks passed. The final backend source was rebuilt with cached pinned
dependencies and restarted; DB/API/frontend smoke passed with live calls disabled,
PostgreSQL 17.10, pgvector 0.8.2 and migration `0004_workflow_runs`. No dependency,
database schema, public frontend contract, source/embedding or CI change was needed.

All seven frozen full-row DB fingerprints match before/after regression; inventory
remains one document, 347 sections/section embeddings, 375 384-dimensional chunks,
one profile, 124 reference rows (12 trusted / 112 unreviewed), 57 diagnostics.
Application run/review rows are test outputs, not frozen corpus data. Historical
three live-trial allocations/results remain unchanged; the new offline allocation
is consumed and readable, never repurposed for live use. Main inference is disabled.
All eight historical trial-file hashes and unrelated README match their baseline;
tmp was not modified/staged. Scoped scan across **20 changed/new files** found no
local key or credential signatures. Only key availability was checked as a boolean.
The real live manifest and approval paths were checked absent after rejected
preparation. No credentials were exposed or included in the local commit.

Result: scoped CLI path verified offline. **Live gate remains blocked**; no project
live allocation/approval or hosted request was created, and no benchmark, paid
API/service/tier change, push/CI or G9 work occurred. The four base caps are known;
split limits, fresh headroom/no-overage proof and separate explicit execution
approval remain required before the first real workflow request.
