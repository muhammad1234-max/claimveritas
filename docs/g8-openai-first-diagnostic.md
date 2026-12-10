# First OpenAI diagnostic — preparation only, 1 December 2026

Starting checkpoint: `74f4f54`, branch `codex/g8-openai-migration`. Owner approved
offline preparation, not API execution. README/tmp and historical Groq trial data
are preserved. No hosted API request, benchmark, push/CI change or G9 work occurs.

## Immutable allocation

- Allocation ID: `openai-art11-decomposition-v1`
- UUID: `83f9b684-fabf-46f0-a85d-7d22c7987ffa`
- Canonical manifest SHA-256:
  `9d57878c19069cf95468768fce15c8015e367cfb75b8ffa2d96b32e0345886b9`
- Ignored directory: `artifacts/openai-diagnostics/openai-art11-decomposition-v1/`
- Prepared files: `manifest.json` and `authorization-required.json` only.
- Authorization record is digest-bound, `awaiting_explicit_owner_approval`, with
  `permission_to_dispatch: false`. It is not an execution grant. No approval,
  consumed record, worker claim, request reservation or outcome exists.

Exact claim:

> The technical documentation of a high-risk AI system shall be drawn up before that system is placed on the market or put into service and shall be kept up-to-date.

This diagnostic tests strict structured decomposition and exact verbatim input
mapping only. Its instruction asks for one claim, no legal analysis or additional
claims. It does not retrieve evidence, assess entailment or generate a verdict.

## Request and budget

OpenAI `gpt-6.1-sol`; `POST https://api.openai.com/v1/responses`; low reasoning;
`text.format.type=json_schema`, `strict=true`, existing Decomposition schema and
Pydantic contracts. `max_output_tokens=1024` includes reasoning; `store=false`,
`tools=[]`, `stream=false`, `service_tier=default`. No fallback or hosted tools.
Maximum one request, zero retries, concurrency one, 15-second HTTP wall deadline
inside a 20-second disposable worker (plus bounded termination cleanup).

Production serialization measures **993 UTF-8 bytes**. The conservative input
planning bound is **1,505** (wire bytes + 512 framing allowance), below the
**2,048-token planning ceiling**. Neither byte counts nor this bound are a verified
GPT-6.1 tokenizer count or provider-reported usage. Request/schema/code/source
hashes are bound; a change blocks execution rather than silently resizing.

Maximum authorized planning reservation is **$0.02048**, using $5/M input and $10/M
output. The input rate conservatively covers published short-context cache-write
rates without discounts. At the actual wire/framing bound and full output cap the
same conservative estimate is $0.017765; the allocation still reserves the full
$0.02048. At standard uncached $2/M input and $10/M output, the declared 2,048 /
1,024 maximum would be $0.014336. These are estimates/ceilings, not actual usage or
an externally enforced provider spending cap. Any unexpected tier, unknown or
inconsistent usage or token/cost violation stops; reservations are never refunded.

Rechecked current official model/pricing documentation on 1 December:
[model and low effort](https://developers.openai.com/api/docs/models/gpt-6.1-sol),
[pricing and cache-write rates](https://developers.openai.com/api/docs/pricing).
Account-specific access, limits and billing conditions are not established by docs.

## Local/account readiness

`OPENAI_API_KEY` availability: **true**. Only this boolean was reported; no key
value or prefix was printed. Correct ignored file:
`C:\Projects\ClaimVeritas\.env`.
Provider/model are OpenAI / `gpt-6.1-sol`; main `LIVE_LLM_ENABLED=false`.
No credential/model-access API probe was made.

Approximately $5 credit was owner-reported earlier, not freshly verified. Model
entitlement, sufficient account rate limits and standard global billing still
require owner verification. No Groq-style quota assumption is used for credit.
Future approval requires fresh (within 300 seconds) owner-observed remaining
credit of at least $0.02048, confirmed model access/limits/pricing and no other
intentional requests. Evidence is saved separately from the immutable manifest;
unknown values cannot create a grant. Project budget warnings are not hard caps.

## Guards and reuse

Preparation uses exclusive creation, preserving any existing allocation rather
than overwriting it. Future digest-bound owner approval is a separate exclusive
record. Consumption is fsynced before worker creation, and worker claim/request
reservation are fsynced before exchange. Concurrent/repeated dispatch is denied;
interruption, failure, timeout or uncertain usage never enables resume or refund.

Reuses the migrated request builder, bounded production HTTPS sender and shared
strict/schema/Pydantic response parsing. Original graph/retrieval/G4 code remains
unchanged. Shared parsing was extracted so offline workflow and diagnostic cannot
drift. Refusal, incomplete output, wrong input offsets, invalid usage, unexpected
model/tier, malformed output, rate/auth errors and timeouts fail safely. No prompts,
headers, raw errors or rejected model text are retained in diagnostic records.

## Separate authorization procedure — NOT performed

1. Review this exact allocation ID, UUID, digest, claim and caps.
2. Owner checks current OpenAI credit, model access, sufficient limits and billing
   in their console, without sharing credentials; provide the fresh nonsecret
   facts alongside explicit authorization for this one manifest. If checks are
   missing, stale or insufficient, execution remains blocked even after a general
   approval message. Main application stays offline.
3. Operator rechecks bindings/local readiness and records the digest-bound grant
   with `authorize(...)`. Preparation/default CLI never writes that grant.
4. Only after those gates, execute **once** from the project directory:

```powershell
.\backend\.venv\Scripts\python.exe scripts/openai_diagnostic.py --execute-approved
```

5. Read without dispatch using the same command without flags:

```powershell
.\backend\.venv\Scripts\python.exe scripts/openai_diagnostic.py
```

Do not rerun `--prepare`, reset a record, or retry execution after consumption.
Read the durable result/reservation instead. Another experiment requires a newly
reviewed independent allocation. No execution is approved by this document.

## Verified results

Final code was frozen before starting a single clean backend invocation:

```powershell
cd backend
.\.venv\Scripts\python.exe -u -m pytest --run-db --run-model
```

**610 passed, zero failed/skipped, 507.67 seconds (8 min 27.67 s), exit 0.** This is
one clean full run, not combined failed-case reruns. It includes PostgreSQL/cached
CPU embeddings, G1–G8 regressions, G3 audited traversal, G4 quotation integrity,
LangGraph/persistence/reviewer history, OpenAI wire/schema/refusal/error/usage/cost
tests and 17 new diagnostic admission/accounting cases. All model/provider
transports for hosted providers are fake; pytest-socket disables network except explicit
loopback access for local integration fixtures. No benchmark runner was invoked.

Focused preflight: 33 diagnostic/migration unit cases passed (10.15 s). New cases
test pending records without permission, exclusive allocation, digest/request
drift, stale/low/invalid account proof, durable reservation before dispatch,
duplicate admission via exclusive records, interruption before startup,
terminal rate/auth/refusal/incomplete/malformed/usage/cap/timeout failures and exact
claim offsets. They never invoke the real transport with a live key.

Ruff lint/format passed (132 files); OpenAPI and frozen snapshot validation passed
(347 sections, 124 resolved occurrences including 12 reviewed, 57 diagnostics).
All seven frozen PostgreSQL full-row fingerprints and migration match before/after
the full suite and the verified migration baseline. Historical artifact/README
baseline: **63 file hashes unchanged**; tmp retained. Credential scan found no
signature/actual-key matches in eight scoped project files or the two local
prepared records. Post-test code/source/request bindings and manifest digest match.

Docker Engine was initially stopped. Started the existing installed Docker Desktop
and existing database container without pulling images, deleting volumes or
modifying persistent source data. There were no backend test failures in this phase.

**Ready for owner review, not live dispatch.** Account verification and exact-manifest
execution approval remain blockers. Only manifest/pending authorization exist;
no live grant, consumption, worker claim, reservation or outcome was created.
