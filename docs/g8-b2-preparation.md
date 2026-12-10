# G8-B2 controlled Groq trial — preparation only

**Offline follow-up:** Safe bounded error diagnostics were added after the failed
trial. Historical no-error-body-reading descriptions below refer to the original
attempt. Its allocation/receipt are unchanged. No request-parameter defect has been
confirmed and no second request is authorized; see `groq-400-diagnosis.md`.

**Execution update, 29 November 2026:** The owner subsequently approved the exact
single request. It was executed once and returned HTTP 400 (`invalid_request`),
without accepted model output or usage data. The one-shot reservation is consumed
and remains in place. Do not rerun/reset it. See `g8-verification.md`; preparation
instructions below are historical.

29 November 2026. Starting checkpoint: `7c111a7628fafd876af38f4d61948719ae153fb9`.
Branch: `codex/g8-b2-groq-trial-preparation`. Unrelated README/tmp changes are
preserved. No hosted request, push, CI change, tier upgrade or G9 work is approved
by this preparation. Dispatch requires separate explicit owner approval.

## Concrete pending request

| Parameter | Fixed value |
|---|---|
| Provider / model | GroqCloud / `openai/gpt-oss-120b` |
| URL | `https://api.groq.com/openai/v1/chat/completions` |
| Task | One synthetic claim decomposition, no legal assessment |
| Claim | `A documented assessment is required.` |
| Contract | Existing `Decomposition` strict JSON schema + original Pydantic validation |
| Reasoning effort | high |
| Requests / retries / concurrency | 1 / 0 / 1 |
| Reserved input | 1,452 allocation units (envelope bytes plus framing, not measured tokens) |
| Maximum output | 1,024 completion tokens including reasoning |
| Reserved total / ceiling | 2,476 / 4,096 units |
| HTTP deadline | 15 seconds with remaining-time socket deadlines |
| Worker deadline | 20 seconds, then at most 2.2 seconds forced cleanup |
| Tools / streaming / redirects | None / false / forbidden |

The request format follows the [official API reference](https://console.groq.com/docs/api-reference).
Exact account quotas require the owner's console check; public
[rate-limit documentation](https://console.groq.com/docs/rate-limits) does not
establish remaining allowance. No model/account authentication test has occurred.

Inspect the exact prompt/schema without networking:

```powershell
.\backend\.venv\Scripts\python.exe scripts/groq_trial.py
```

This dry run was executed. It confirmed key presence as a boolean without printing
the key, reserving a request or starting a network worker.

## Secure local configuration

The ignored, untracked local `.env` is read by absolute project path and already
contains a Groq key. Replace any key posted in chat with a fresh key privately in
the Groq console, then edit only `GROQ_API_KEY` in the local `.env` using an editor.
Never send its value in chat, shell arguments, documentation or screenshots.
Do not copy it into `.env.example` or frontend variables. Keep
`LIVE_LLM_ENABLED=false` and ordinary application budgets at zero. A later approved
trial uses a fixed allocation only in its worker; it never edits `.env` or enables
the application. Confirm existing credits/quota and model permissions without
upgrading the tier or enabling paid billing.

## Transport, reservation and accounting

The standard-library HTTPS sender verifies certificates and hostnames, uses only
the fixed Groq host/path, ignores proxy environment configuration and disables HTTP
debug printing. It sends at most one POST. Payload is capped at 4 KiB and the
identity-encoded response at 64 KiB. Non-200 bodies are not read or retained;
redirects and retries are forbidden. Safe rate metadata passes through the existing
Groq adapter; authentication, quota, usage and schema failures remain fail-closed.

Socket timeouts tighten against the HTTP deadline. DNS and slow headers also need
the outer worker deadline; the parent terminates/kills that process if necessary.
A timed-out request may already have reached Groq and must never be retried silently.

Before worker startup, exclusive creation plus flush/fsync reserves the sole trial
at `artifacts/groq-trial/initial-reservation.json`. Other processes/runs fail on that
file. There is no reset, alternate trial-ID or alternate ledger-path CLI option.
Do not delete the reservation to retry. Crashes remain reserved/unknown. The
reservation is immutable and contains only safe plan metadata. A separate exclusive
`result.json` holds the outcome. This is a durable guard for this project-local
trial, not an account-wide financial ledger or protection against manual deletion
or execution in a separate worktree.

Actual prompt/completion usage is recorded when supplied, including rejected
outputs where known; missing usage and crash/timeout usage remain unknown. The
reservation is never refunded. Allocation bytes are not represented as actual
usage or an invoice. Accepted output must preserve the sole synthetic claim with
offsets `[0,36)` and `ambiguous=false`; other generated text is discarded.
No source quotation is generated by this trial. Existing G4 verification remains
mandatory for later workflow evidence. API/UI/graph operation remains mock-only.

## Approval boundary

Only after explicit approval, the one-shot command would be:

```powershell
# DO NOT run until the owner approves this exact request.
.\backend\.venv\Scripts\python.exe scripts/groq_trial.py --execute-approved
```

That command has not been run. No live reservation/result exists in the real
project. No OpenAI request or full 20-case evaluation is part of this trial.
After an approved attempt report schema/mapping acceptance, model identity,
HTTP/rate metadata, latency and actual usage, then stop on success or failure.

## Verified offline preparation

26 fake-transport/trial cases passed (0.95 s). Full backend regression passed
348 cases (220.80 s), including local PostgreSQL and cached CPU model checks.
Default suite passed 286 cases / 62 opt-in skips (31.41 s). Ruff lint/format
(89 Python files), source/OpenAPI, frontend lint/types/render and Docker operational
smoke passed. Seven before/after frozen table fingerprints and migration head match
G8-B1. The existing LangGraph/G4 implementations, corpus, embeddings, classifications,
API/frontend contracts and benchmark candidates are unchanged. No live-trial record
exists and `.env` still has application live calls disabled.
