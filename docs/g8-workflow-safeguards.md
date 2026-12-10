# G8 workflow authorization and Free-plan preflight

**Subsequent offline optimization:** A separate version-2 three-request profile
now uses a pinned GPT-OSS ordinary tokenizer estimate, lossless window deduplication
and 65-second spacing checks. The version-1 limits/observations below remain the
historical verified checkpoint. No old plan was reset/reinterpreted and no live
gate was enabled. See [current measurements and open prerequisites](g8-groq-optimization.md).

29 November 2026. **Offline preparation only. Live execution is BLOCKED.**
Starting checkpoint: `365c0f3a54272e1f62f9438675b6a7f95636bfb0`, branch
`codex/groq-error-diagnostics`. Owner explicitly says the Groq console has not
been checked and the live gate must remain blocked. No new live grant, worker
authorization or hosted request is created by this work. README/tmp are unrelated.

## Implemented boundaries

`groq_workflow_guard.py` provides a closed, validated experiment plan and separate
exclusive, flushed/fsynced preparation, authorization-consumption and worker-claim
files. A worker can claim a consumed grant only once. Every dispatch must first
create and fsync its numbered reservation; an fsync failure prevents transport use.
Request reservations bind operation, payload digest, input allocation, completion
cap and time. The plan binds claim/source/schema/code/profile hashes, provider,
model, low effort and fixed limits. No prompt, quote, credential or raw header/body
is stored. Separate safe outcome and Pydantic-validation receipts follow dispatch.

Maximum **six** serial calls: D → S → A → R → S → A, with shorter failure/review
routes allowed. Only one decomposition and one reformulation are admitted by the
journal, independently of the graph. This experiment is for one atomic claim;
the normal graph's one-reformulation-per-claim limit is unchanged. Multi-claim
hosted admission is not enabled. Each request uses the original strict schema,
`openai/gpt-oss-120b`, low effort, 1,024 completion tokens, 15-second HTTP timeout,
zero retries and no fallback. Single-client and journal locks reject concurrent
requests. No shared-application provider factory or API route was changed.

`PreparedGroqModel` can optionally use this journal around its existing fake HTTPS
sender. It still clears both provider keys, rejects live settings, runs the real
serializer/parser/Pydantic pipeline and preserves G3/G4. Tests do not turn fake
usage into model accuracy or measured token estimates.

`groq_guarded_runner.py` wraps the existing spawn-isolated runner with a maximum
**240-second worker deadline**, including factory/tools/provider work. Requests
retain their independent 15-second cap. Parent process termination has the existing
bounded cleanup allowance of up to 2.2 additional seconds plus process/OS overhead;
240 seconds is not a proven whole browser/API/database-finalization deadline.
The existing application still uses its 90-second worker and 120/125-second proxy/
browser limits. The prospective 240-second experiment is a CLI worker boundary,
not an activated frontend timeout change or a complete hosted frontend route.

Any non-200 response (including 429/authentication/schema failures), missing or
inconsistent usage, deadline, invalid structured output, input/rate budget failure
stops further dispatch. Provider errors retain only existing allowlisted code/type/
parameter/category diagnostics. There are no automatic sleeps, retries, quota
refunds, resumptions or model changes. A killed worker leaves a consumed pending
slot with unknown usage; read-only `inspect_journal` reports it without starting a
worker. A second worker claim fails even if no response was saved. Historical
allocations are never reset or reused. Local filesystem records are an operational
guard, not protection against an owner deliberately deleting/editing the ledger.

## Allocation is not token accounting

| Quantity | Guard ceiling / observation |
|---|---:|
| Requests | 6 total; 3 on scripted direct path |
| Input allowance per request | 6,144 UTF-8 serialized-byte/framing units |
| Completion per request | 1,024 provider tokens |
| Combined reservation per request | 7,168 planning units |
| Maximum combined reservation | 43,008 planning units |
| Maximum completion tokens over six calls | 6,144 |
| Expected actual input/output tokens | **Unknown** before real inference |
| Actual provider usage in this phase | None: zero hosted requests |

Input allowance is `len(json.dumps(body, ensure_ascii=True).encode()) + 512`.
It includes schema/envelope bytes and conservative framing, but has **not** been
proved to match Groq's server token-admission calculation. It is not a tokenizer
estimate, billing value or guaranteed upper bound on all server-side overhead.
No matched GPT-OSS tokenizer is pinned/installed for this project. BGE's tokenizer
does not measure GPT-OSS. No tokenizer or model download was performed here.
Unknown counts remain null; invalid/missing provider accounting stops the run.
Original successful decomposition's 221 input / 218 completion tokens cannot
predict full evidence selection or assessment. Completion allowance also covers
the model's reasoning budget; hidden reasoning is not retained or displayed.

The existing graph separately limits serialized output bytes, steps (40), tools
(64) and its own reservation units. These distinct limits remain in force.

## Rate-limit result: blocked

[Official rate-limit documentation](https://console.groq.com/docs/rate-limits)
checked 29 November lists the requested base 120B Free limits: 30 RPM, 1,000 RPD,
8,000 TPM and 200,000 TPD. Limits are organization-wide; separate ITPM/OTPM and
account exceptions can apply. Hover over TPM in the console Limits page to inspect
the breakdown. No account query was made. Low effort is supported for GPT-OSS in
[official reasoning documentation](https://console.groq.com/docs/reasoning).

The guard checks shared minute reservations, optional separate input/output caps,
daily remaining requests/tokens and exclusive organization headroom. It uses a
65-second rolling window as a margin. If a next request cannot fit immediately,
it **stops permanently** rather than sleeping/retrying. Six maximum reservations
therefore do not fit one 8K window. Even spacing all six maximum calls across
separate windows would require at least five 65-second gaps, exceeding the
240-second worker limit. A six-slot ceiling is not a promise of six dispatches.

Current full-context fake run measures:

| Operation | Input allocation units | Wire bytes |
|---|---:|---:|
| Decomposition | 1,753 | 1,241 |
| Selection | **24,657** | **24,145** |
| Assessment | 4,669 | 4,157 |

Selection exceeds 6,144 and is rejected **before its transport call**. No source
text was shortened, no G3 result count reduced, no schema relaxed and no budget
raised to make this check pass. Original broader G8-B3 fake profile remains usable
offline (28,672 input allowance); it is not accepted as Free-plan proof.

Preflight blockers: separate limits unknown; organization and daily headroom
unconfirmed; selection context above allowance; matched tokenizer/server admission
proof missing. The preflight deliberately always includes that last blocker until
an explicit future offline implementation supplies evidence. Editing quota JSON
alone cannot activate inference.

## Safer next experiment proposal — not activated

First obtain a pinned, offline GPT-OSS token/admission calculation. If that proves
each unchanged full-context request fits the confirmed minute and split limits,
prefer preserving those contexts and limiting the experiment to three calls with
explicitly approved scheduling into separate quota windows. Two 65-second gaps
plus three 15-second HTTP ceilings consume 175 seconds, leaving up to 65 seconds
within the proposed worker boundary for tools/other work. This is a scheduling
budget, not a runtime guarantee; the current guard stops instead of scheduling.
No pacing or tokenizer change was implemented or approved, and a 429 would still
stop immediately. This option avoids changing source context merely to meet a
byte-based proxy for tokens. If measured request tokens still exceed account
limits, the smaller-context alternative below requires separate design approval.

Prefer a single-atomic-claim, **at most three request** direct-path probe; route
insufficient evidence to review instead of dispatching a reformulation. Keep the
existing graph's maximum one reformulation for other approved profiles. Consider
512 completion tokens per call, with proposed input planning targets D ≤1,792,
S ≤2,304, A ≤2,304: combined target **7,936** units. Those are design targets,
**not measured token usage, approved configuration or presently passing payloads**.
The current S/A contexts exceed them. A smaller, explicit evidence context policy
must be designed/tested/approved without changing frozen source text or weakening
G4, and a matched token/admission calculation is still needed. A 512 completion
cap might itself cause reasoning/schema failures; it requires a separately approved
experiment. No request limit, prompt, context, output cap or retry policy has been
silently changed to this proposal. Do not increase limits or upgrade account tiers.

## Exact commands and next authorization boundary

From the project directory, **offline only**, with local DB and cached model ready:

```powershell
.\backend\.venv\Scripts\python.exe scripts/groq_workflow_preflight.py --quota-file docs/groq-free-quota.example.json
```

Expected: sanitized JSON `status: blocked`, `ready_for_live: false`, six explicit
blockers, context measurements and `hosted_requests: 0`. An unsuccessful exit is
intentional. This command has **no execute or authorize flag**, never consumes an
allocation, and never selects the production network sender. Do not run historical
trial execute commands; their guards remain consumed. Keep any future console
confirmation in an ignored artifacts file, with no keys or credentials.

There is **no dispatch-ready live command** to supply yet. Required first: owner
console confirmation; validated rate-compatible context/token admission; scoped
hosted result labels/contracts/persistence and loopback admission already identified
in the prior trial design. No mock result may be mislabeled as a hosted assessment.
After those gates pass, render the exact new plan/commands, then request separate
explicit execution approval and create/consume a new allocation. Preparation
approval and this quota discussion do not authorize live requests.

## Verification record

Focused guard/integration suite: **37 passed in 29.75 s**. Includes exclusive
authorization under contention; fsync-before-dispatch; worker-claim replay rejection;
six-call ceiling; single reformulation; shared and separate quota rejection; 400/
401/403/429/500; missing/malformed/over-cap usage; scope tampering; invalid/oversized
JSON journals; timeout/unknown accounting and hard worker kill; G4 graph success
with virtual inter-request time; actual-corpus oversized selection rejection.

Initial focused attempt exposed a preflight accessor error (`model.records`
instead of `model.client.records`); corrected before the passing run. The CLI
initially failed closed for this error. An earlier synthetic pacing fixture advanced
virtual time inside a request and correctly triggered the HTTP deadline; the test
was corrected to advance time between calls. Formatting findings were corrected.
These failures are not counted as passing checks.

Final complete regression: **516 passed, no skips, in 580.76 s (9:40)**:

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m pytest --run-db --run-model -x
```

Ruff lint/format (110 Python files), OpenAPI consistency, frozen snapshot validation,
ESLint, TypeScript and both frontend render scripts passed. Existing Docker DB/API/
frontend smoke passed: PostgreSQL 17.10, pgvector 0.8.2, migration
`0004_workflow_runs`; main live calls disabled. Images were not rebuilt in this
phase; smoke establishes existing services' operational state, not deployment of
the new CLI modules inside an image.

Seven full-row corpus DB fingerprints match before/after regression: one document,
347 sections, 347 section embeddings, 375 384-dimensional chunks, one embedding
profile, 124 resolved references (12 trusted / 112 unreviewed), 57 diagnostics.
All eight historical trial files and unrelated README match their baseline SHA-256
digests. tmp was not modified/staged. Scoped credential scan across 13 changed/new
files found zero local-key or credential-signature matches. Local key availability
was checked only as a boolean; no key was displayed. No source/corpus/embedding,
G3/G4, model-output schema, dependency lock, migration, frontend/API contract or CI
configuration was changed. No model/tokenizer weights were downloaded.

Result: **offline safeguard verification passed; live preflight BLOCKED**. No new
live allocation was created or consumed, no hosted request sent, and no benchmark,
paid service/account upgrade, push/CI or G9 work occurred. Further execution needs
resolved preflight gates and separate explicit owner approval.
