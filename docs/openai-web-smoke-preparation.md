# Prepared normal-web OpenAI smoke — no execution authorization

**Execution follow-up, 3 December 2026:** the owner subsequently authorized this
exact UUID/digest. One normal-web run succeeded with three actual HTTP-200 requests,
3,931 tokens, $0.012006 standard estimate and exact G4/PG read-back. The session is
now **closed and consumed**; new submissions are mock-only again. See
[actual result](live-web-smoke-2026-12-03.md). Everything below is the preserved
pre-execution preparation record; its zero-use/absent-approval statements describe
that earlier state. The old authorization wording cannot grant another execution.

Prepared offline on verified integration commit
`ee5a3f1ac40eb94b992272eedcb866981d9e8cde`, after the clean **786 passed / zero skipped**
DB/cached-model regression and final frontend/proxy/build checks. The normal G5
pipeline is used; no successful historical output is replayed and no one-atom
restriction is imposed. All historical allocations remain unchanged.

| Binding | Prepared value |
|---|---|
| Session/allocation UUID | `19df691d-8b64-4b87-b664-b4da6e0f1806` |
| Immutable manifest SHA-256 | `829b299aff94c963db68fedd6606065234f477bbeb5cb4b8f7d23fdffc2bec76` |
| Local manifest | `artifacts/openai-sessions/19df691d-8b64-4b87-b664-b4da6e0f1806/manifest.json` |
| Provider/model/reasoning | OpenAI / `gpt-6.1-sol` / low |
| API/schema | Responses, strict JSON Schema + Pydantic |
| Approved-input scope if later authorized | Exact claim below; hash allowlist rejects different input |
| Runs/requests/HTTP retries/concurrency | 1 / ≤6 / 0 / 1 |
| Financial ceiling | $0.20 per run and total session |
| Token policy | 60,000 aggregate actual-or-reserved units; 1,024 completion tokens per call including reasoning |
| Stage input ceilings | D 4,096; S 24,064; A 7,168; R 4,096 byte/framing allocation units |
| HTTP / worker deadline | 45 / 300 seconds |
| Reformulation | Normal G5: at most one per atom; no HTTP retry or fallback |
| Rate policy | 65-second rolling admission below 90% of fresh confirmed limits; provider headers can restrict further |
| Current request/financial accounting | 0 slots; $0 committed; no run/worker admission |
| Owner approval / dispatch permission | **Absent / false** |
| Main app / local key | Mock mode; live flag false; key configured (boolean only) |

Exact development input, **not an official quotation substituted by the frontend**:

> The technical documentation of a high-risk AI system shall be drawn up before that system is placed on the market or put into service.

The normal graph must genuinely decompose, retrieve, traverse the audited source
links, select spans, pass G4, assess, route a verdict, persist and independently
read back. Budget/context/provider/usage/schema/timeout failures stop; no replacement
session is created automatically. A completed status alone is not success. All
required stages and final quotation checks must be verified. Multiple legitimate
atoms are supported within the approved caps; no prompt is changed to force one.

The actual offline serialized measurements and estimates are in
`final-mvp-verification.md`. A three-stage measured-bound reserve was $0.128505;
actual future usage/context is unknown. $0.20 is an enforced admission allocation,
not a promise of completion or a provider-side hard billing cap. Known actual usage
settles reservations; unknown usage retains the full reserve and stops execution.

## Separate approval required

No live request has been dispatched or authorized for this UUID. Inspection is safe:

```powershell
.\backend\.venv\Scripts\python.exe scripts/openai_session.py inspect --session 19df691d-8b64-4b87-b664-b4da6e0f1806
```

It must report blocked until the owner supplies fresh account confirmation and
separate explicit approval of **this UUID and digest**. Confirm available credit
at least $0.20, at least 66,667 daily token headroom and eight available requests,
current model access/pricing, actual applicable limits/split-limit status and no
other intentional requests during the smoke. These are conservative confirmed
minimums, not invented exact balances. Old dashboard confirmations are not reused.
If the console cannot establish a required condition, keep the gate blocked and
report it rather than inventing data or borrowing the old Groq assumption.

Suggested owner authorization, **only if those statements are freshly true**:

“I authorize one normal-web smoke for session
`19df691d-8b64-4b87-b664-b4da6e0f1806`, SHA-256
`829b299aff94c963db68fedd6606065234f477bbeb5cb4b8f7d23fdffc2bec76`,
using the exact prepared Article 11 claim, at most six requests and $0.20,
with all manifest limits. I freshly confirm sufficient credit/headroom, model
access, unchanged pricing and applicable limits. No other intentional requests
will run. Do not run a benchmark or additional experiment.”

Only after that approval: complete ignored local account evidence, record the
digest-bound approval using `scripts/openai_session.py record-owner-approval`, set
the exact session ID/hosted flags locally, choose **one** host or Docker deployment,
submit the exact claim once through the web UI and retain the run UUID. See
`hosted-application.md` for the secure configuration/commands. Do not paste keys in
chat. Stop after that one run, read saved result/accounting and disable hosted mode.

The human-frozen benchmark still needs a **separate** batch manifest/authorization.
Proposed initial financial envelope: $0.20 smoke plus up to $3.00 of staged
evaluation, conditional on fresh credit. Begin with a $1.00 representative batch
only after actual gold is frozen; review measured usage before further allocations.
Nothing here grants benchmark spending or assumes the original ~$5 remains.
