# First end-to-end Groq manifest — prepared, not authorized

30 November 2026. Starting checkpoint `91fda14`. The owner confirmed Free tier/no
billing until upgrade, 30 RPM / 1,000 RPD / shared 8,000 TPM / 200,000 TPD, no
separate input/output limits shown, and historical console totals of three requests
/ 3,025 tokens. Those totals are owner-reported history, not current remaining quota.
The owner explicitly accepts unverified low-activity headroom for ONE experiment
and will avoid intentionally concurrent account requests.

## Immutable identity

- Allocation: `art11-low-activity-once-v1`
- UUID: `a7c62f60-24d9-402f-b510-6f4df3438502`
- Manifest digest (canonical existing `digest` function):
  `8fab7dd95950fbeaf5c199533ac3ab21747e1918f1942d2bdf072ebf0e5edabb`
- Ignored directory: `artifacts/groq-cli/art11-low-activity-once-v1/`
- State: `prepared_not_authorized`. Only manifest/plan exist; no owner approval,
  invocation claim, consumed authorization, worker claim or request reservation.

Exact claim:

> The technical documentation of a high-risk AI system shall be drawn up before that system is placed on the market or put into service and shall be kept up-to-date.

Model remains GroqCloud `openai/gpt-oss-120b`, low effort, strict JSON schema and
existing Pydantic validation. G3/G4, frozen source, embeddings and reference data
are unchanged. Application-wide live inference remains disabled.

| Stage | Fixture estimated input | Input ceiling | Completion ceiling |
|---|---:|---:|---:|
| Decomposition | 828 | 1,024 | 1,024 |
| Selection | 4,953 | 5,632 | 1,024 |
| Assessment | 1,343 | 2,048 | 1,024 |

Max three requests; estimated total ceiling **11,776** (8,704 input + 3,072
completion). Fixture estimate with full completions is **10,196**. Estimates include
512 framing tokens per request and are separate from actual provider usage and
byte allocations. The separate wire cap remains 28,160 bytes per request.
Completion caps include reasoning. No caps or deadlines were increased.

Planning allowance remains 7,200 tokens/minute. Peak declared stage is 6,656 input
plus completion tokens. Wait at least 65 seconds after the previous response
finishes; zero HTTP retries, concurrency one, 15-second request wall/socket limits
and 240-second isolated-worker deadline. Reformulation stays disabled only here.

## Minimal policy adjustment

`AccountProof.quota_policy=owner_low_activity_assumption` requires explicit matching
acknowledgement in the version-2 quota plan and the fixed single-use allocation
scope. Exact minute/day balances and observation timestamp remain **null**. No
remaining balance is calculated from the historical total. The unavailable balance/
fresh-observation gates are waived only for this acknowledged assumption. Unknown
split limits, a nonexclusive account, missing key, main live flag, paid-overage
uncertainty, changed code/source/schema bindings and missing execution approval
still block. A reported insufficient balance is not ignored.

Daily admission arithmetic uses account ceilings only when balances are unknown
under this explicit policy; that is a planning bound, not proof of availability.
The normal verified-headroom policy retains its original freshness/balance gates.
The exception is not a new default or reusable blanket permission. Preparation
requires this exact allocation name and exclusive creation; no consumed allocation
is reset or edited. Existing usage/header validation, 429 handling, request/token
caps, durable accounting and failure stops remain unchanged.

Residual risks: unnoticed organization traffic, daily activity not reflected in the
observed dashboard, provider-side admission/token-estimation differences, validation
errors and latency can still cause failure. There is no guarantee of sufficient
quota or a completed verdict. Any 429, unknown/inconsistent usage, invalid output,
budget violation or timeout stops with no retry/fallback. Partial accounting stays
unknown where necessary. Real interpretation accuracy remains unmeasured.

## Approval and execution procedure — NOT performed

1. Owner reviews this UUID/digest and explicitly authorizes ONE verification with
   at most three requests, reaffirming the low-activity assumption/no intentional
   concurrent traffic for the experiment.
2. Operator rechecks manifest digest, code/source bindings, key availability and
   main offline flag. `approve_live_once(ROOT, directory)` then writes the separate
   digest-bound owner approval. No approval has been written in this phase.
3. Only after that authorization, execute once from the project directory:

```powershell
.\backend\.venv\Scripts\python.exe scripts/groq_workflow_trial.py --execute-approved --allocation art11-low-activity-once-v1
```

4. Retrieve/recover using `--read --allocation art11-low-activity-once-v1`; never
   rerun/reset the allocation after failure or interruption. Model quotations still
   require G4 and persistence/read validation. Provider usage and safe rate headers
   are recorded separately from estimates; no raw messages/headers/keys are logged.

No live requests, benchmark, push, CI changes or G9 work occurred. Historical trial
records and unrelated README/tmp work remain preserved. The prepared files are
ignored local artifacts; this document records their identity for review.

## Focused verification

`pytest tests/unit/test_groq_quota_assumption.py tests/unit/test_groq_cli_trial.py
tests/unit/test_groq_workflow_guard.py --run-model -x`: **58 passed (47.24 s)**,
including seven new cases. Tests cover explicit/null observations, missing
acknowledgement, incompatible proof labels, unknown split limits, nonexclusive
account use, default-policy gates, exclusive named preparation without approval,
three fake dispatches and denial of a fourth.

Ruff lint/format passed (124 files), OpenAPI matches and snapshot validation passed
(347 sections, 124 resolved occurrences including 12 reviewed; 57 unresolved).
All seven frozen full-row database hashes and migration match the prior checkpoint.
Credential scan found zero matching signatures/actual-key values in six scoped
changed/new files; eight historical artifact hashes plus README hash still match.
Local key presence was confirmed without printing it; main live flag is false.

The first database test attempt was denied loopback access in the restricted
environment. An elevated attempt then timed out because Docker Desktop was
stopped. Started the existing per-user Docker Desktop installation and existing
database service without pulling images, deleting volumes or changing data.
These operational failures are retained; no provider call was involved.

Elevated rerun of `pytest tests/integration/test_groq_cli_runner.py --run-db
--run-model -x`: **7 passed (172.09 s)**. Actual local G3 retrieval, audited
references, G4 source slices, transactional persistence/reload, three paced stages,
rate-limit/invalid-output/missing-usage stops, deadline handling, interruption
recovery and concurrent invocation exclusion passed using fake transports only.
This phase ran 65 focused cases, not a repeat of the previous 566-case full suite.
No actual provider usage was generated or inferred from synthetic usage values.
