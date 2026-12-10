# Admission-v3 execution handoff

5 December 2026. **Execution closed. 20/20 saved, 20 valid completions, 0 failed and 0 unexecuted.** All grants closed and mock mode restored. These commands are historical. [Measured results](../evaluation/results/admission-v3/README.md).

## Original preparation

Implementation checkpoint `9a4b3108a358abee33b897f88423fc8f3f053b8e`. Cohort `15ebfd7e-6e4e-4a49-b3a4-c4b77cb88d98`.
[Admission rationale and verification](g8-admission-recovery.md) includes the
secondary transport limit, exact sizing, finite capacity and failure policy.

## Immutable allocations

| Batch | Cases | UUID | Canonical policy SHA-256 |
|---|---:|---|---|
| 1 | 4 | `a9189bd2-af1c-4f23-b039-7c036905224b` | `214d9188d8174e9e2507867fcb92812188ae8e0ed10c2d3f505ed2e338284bfe` |
| 2 | 8 | `5d479153-35f1-4030-bdd8-7ec33389e05a` | `7793c5f3842da403acd35cd96214a5b1910d0f716b2f868e3778558a22fea781` |
| 3 | 8 | `42d8d7de-a0fb-462c-99f0-89cacd9322f9` | `d21804358b464a7a36770b0ecb59fb4c6e86dba01724ba8ff119e556224478fe` |

The public copies are under `evaluation/admission-v3/batch-1/` through `batch-3/`.
Private run lists and journals are under `artifacts/openai-sessions/<UUID>/`.
The SHA-256 values use the established canonical policy JSON encoding.

All three use `continue_accounted_case_failures_v1`. Completed, accounted local
failures remain failed cases and can allow the next scheduled case. Provider,
unknown-usage, authorization, global budget/rate, timeout and source/citation
failures stop execution. No failed case is retried. See the full allowlist in the
admission report. Neither prior cohort supplies observations for this study.

## Limits and available capacity

| Bound | Per request | Per case | Per batch | Aggregate |
|---|---:|---:|---:|---:|
| Requests | 1 | 26 | 104 / 208 / 208 | 520 |
| Maximum completion tokens, including reasoning | 1,024 | Subject to case budget | Subject to batch budget | Subject to total budget |
| Input bound / usage-and-reservation counter | ≤57,952 | Usage + outstanding ≤100,000 | Usage + outstanding ≤200,000 | Usage + outstanding ≤600,000 |
| Conservative spending | Measured input × $5/M + output reserve × $10/M | $0.30 | $1.00 | $3.00 |

A single maximum request reserves the whole $0.30 case ceiling. Prior case usage
reduces what a later request may reserve. The 57,952-unit ceiling includes 512
framing units. Actual serialized body bytes are capped at 57,440. Proxy tokenizer
estimates and provider usage are recorded independently.

Model `gpt-6.1-sol`, low reasoning, strict Responses schemas, zero retries,
concurrency one and no fallback. HTTP/worker deadlines remain 45/300 seconds.
The existing rolling 65-second rate window and 90% quota limits remain enforced.
A run can still fail locally when context or actual usage exhausts its case
allowance. An incomplete provider response, 429, timeout or global allowance
failure can still stop the session. These limits permit twenty attempts unless
a genuine session safety condition intervenes. Twenty valid predictions are
not guaranteed.

The previously observed ten attempts cost $0.084852 standard estimated usage,
suggesting roughly $0.17 for twenty similarly sized attempts. Higher complexity
and reformulation can increase usage. $3.00 remains the maximum proposed spend.
No contingency is included. Standard input/output prices remain $2/$10 per
million tokens. [Official pricing](https://developers.openai.com/api/docs/pricing)

## Fresh account confirmation and exact approval

Before recording a grant, the owner must freshly confirm at least $3.00 available
credit, 666,667 available daily tokens and 578 available requests, continued model
access, current TPM/RPM/TPD, applicable separate input/output limit values or their
actual unavailable/not-shown status, unchanged applicable pricing and no competing
intentional account requests. Previously reported limits are historical evidence.

One message may authorize all three UUID/digest pairs in the table, the explicit
continuation policy, exactly one sequential execution per allocation and all
financial/execution limits above. It must include fresh account confirmation.
No further per-batch owner checkpoint is required while those conditions hold.
Recorded approvals expire within two hours. An expired approval stops execution.

## Procedure after owner authorization only

Revalidate this cohort's immutable policies, source/reference checksums, application
bindings, absence of owner grants/slots/stopped markers, account evidence and
current pricing. Confirm the normal app is in mock mode and the current image
matches every policy's source bindings. Readiness was verified during preparation.
The available credit balance and model access were not tested through a provider call.

Create a new ignored `artifacts/g8-admission-v3/account-evidence.json` from
`docs/openai-account-evidence.example.json` using only actual fresh owner facts.
Keep keys out of this file. Keep `LIVE_LLM_ENABLED=false` in the local .env.

```powershell
$claimVeritasPython = '.\backend\.venv\Scripts\python.exe'
& $claimVeritasPython scripts/evaluate.py validate --dataset evaluation/frozen-ai-exploratory-v1.json
& $claimVeritasPython scripts/openai_session.py record-owner-approval --session a9189bd2-af1c-4f23-b039-7c036905224b --manifest-sha256 214d9188d8174e9e2507867fcb92812188ae8e0ed10c2d3f505ed2e338284bfe --account-evidence artifacts/g8-admission-v3/account-evidence.json --owner-authorized
& $claimVeritasPython scripts/openai_session.py record-owner-approval --session 5d479153-35f1-4030-bdd8-7ec33389e05a --manifest-sha256 7793c5f3842da403acd35cd96214a5b1910d0f716b2f868e3778558a22fea781 --account-evidence artifacts/g8-admission-v3/account-evidence.json --owner-authorized
& $claimVeritasPython scripts/openai_session.py record-owner-approval --session 42d8d7de-a0fb-462c-99f0-89cacd9322f9 --manifest-sha256 d21804358b464a7a36770b0ecb59fb4c6e86dba01724ba8ff119e556224478fe --account-evidence artifacts/g8-admission-v3/account-evidence.json --owner-authorized
```

The prepared local driver reuses the previous recovery driver and normal batch
runner. Its expected SHA-256 is `c400763d3c3b52e18b1130230bc97e3e6ff083488ad23366fd550ba9143304d2`. Verify that hash before invocation.
It checks the three grants and minimum aggregate credit/quota evidence, mounts
only the scoped journal, switches the normal backend between sessions, reconciles
known costs and outstanding reservations, and closes all scopes/restores mock
mode in its finalization path.

```powershell
Get-FileHash -Algorithm SHA256 artifacts/g8-admission-v3/execute_authorized.py
& $claimVeritasPython artifacts/g8-admission-v3/execute_authorized.py
```

The driver has been syntax-checked and inspected during preparation. Its provider
dispatch path has not been executed for this cohort. Fake API/runner integration
tests verified the production path and continuation behavior. A failed preflight
must stop without a replacement allocation or a silent budget increase.

Read-only scoring afterward combines only this cohort's unique case records.
Preserve all twenty scheduled cases in denominators. Verify saved citations and
read-back independently, report failures, usage and unknown reservations, then use
the existing evaluate.py and render_evaluation.py tools. Preserve the original
AI-only provenance and disclose both earlier attempts and intervening corrections.

## Readiness evidence

- All twenty claim-only graph simulations completed 120 synthetic requests.
- 70 targeted admission/application/decomposition unit checks passed.
- 23 affected API/runner/Unicode checks passed with database and cached model.
- Independent assessment-failure continuation and the full 26-call five-atom
  path passed. The latter completed in a 133-second test.
- 15 legacy migration checks passed, with one explicit model opt-in skip.
- 50 scoring/runner checks passed.
- Ruff, format, OpenAPI and frontend TypeScript checks passed.
- Seven frozen tables, source files, original review/evaluation artifacts and
  historical database rows matched the preserved checkpoint.
- Migration remains `0004_workflow_runs`. Corpus counts remain 347 sections,
  347 embeddings, 375 chunks, 124 reference records and 57 unresolved diagnostics.
- The backend image rebuilt. Source bindings match the new policies. Local API
  mode is mock, readiness succeeds, key_present=false in the container, and the
  accepted historical real result remains readable. Unmounted accounting is 503.
- No new OpenAI/Groq request, paid usage, hosted grant, GitHub push or CI change.

The benchmark is prepared for owner review. G8 remains incomplete until actual
authorized execution and transparent scoring. The presentation viewer and
previous measured reports retain their historical status.
