# Corrected full benchmark: exact preparation handoff

5 December 2026. **Execution closed.** Batch 1 completed, batch 2 stopped at CV-17, and batch 3 never started. These commands document the original procedure. All three scopes are nonresumable. [Measured results](../evaluation/results/recovery-v2/README.md).

## Historical preparation
Implementation checkpoint: `bebeba41a0df09cd0eae5fe7f5c44358a8b99c4a`.
Cohort: `b4d042b7-8f4a-4506-a0c7-2aead3a2fbf1` (`exploratory-recovery-v2`).
The following documentation/manifest commit changes no bound application code.

Read [recovery findings and verification](g8-decomposition-recovery.md). The old
partial benchmark and its three closed scopes are historical; do not resume them
or mix their predictions into this evaluation. This full twenty-case rerun follows
a generic development correction discovered during the partial benchmark, so it
is not an untouched independent held-out evaluation.

## Exact new manifests

SHA-256 uses the existing canonical JSON policy digest, not arbitrary file formatting.

| Batch | Cases | UUID | Manifest SHA-256 |
|---|---|---|---|
| 1 | CV-01/07/14/16 | 72a15b97-331c-42b4-a910-93f290fc7ccb | 5f62e8575b7aeb3aa1c2c39ef5e82f13c883b3cf1919530343a4b3284c0a67f4 |
| 2 | CV-02/03/08/11/12/17/18/19 | f96bb869-b74c-4947-bd89-736232aa077f | e47dcd081d45523456a56a3670bfc78defc8b503d67c22a6ee8b51d33195ef6d |
| 3 | CV-04/05/06/09/10/13/15/20 | 8d59aaf1-138a-4a01-a5d7-e5286accc018 | ec6efc1bb1299552c48eda8c3d29d407e8c512ead28f025ec5fba70cf52d6684 |

Public exact policy/case-hash copies: `evaluation/recovery-v2/batch-{1,2,3}/`.
Receipt: `evaluation/recovery-v2/batch-manifests.json`.
Private single-use journals: `artifacts/openai-sessions/<UUID>/`; zero reservations,
zero grants at preparation. Immutable case lists contain fresh saved-run UUIDs.
These are new complete-evaluation scopes, not automatic failed-case replacements.

Independent offline validation passed: public/private policies and batch lists
match, all code/source/reference bindings match, twenty distinct case/run IDs,
exact $3/520/600,000 aggregate caps, zero slots/grants. Missing owner approval
correctly blocks live readiness. The validator initially used the small bounded
journal reader for the larger frozen dataset and caught its size limit; it was
corrected to the existing dataset reader without weakening journal limits.
It also caught a digest-format mismatch in the new summary receipt. Only that
uncommitted receipt was corrected to the existing evaluator dataset digest; all
three immutable manifest UUIDs/digests and the frozen file remained unchanged.
The receipt explicitly names both existing digest conventions.

Unchanged reference input: `evaluation/frozen-ai-exploratory-v1.json`;
benchmark checksum `2f702fc238a068539d5d65eab9419b53e93d876be24b2f15c4eec4e8c4789c53`;
canonical payload checksum `cfa7903fc8f57cfddf1d6e4621ab2b10e0e4eecc125541c5f6117c835908048b`.
Provenance remains `ai_annotated_exploratory_not_human_validated`.

## Bound configuration and failure policy

- Batch caps: **$1 each**, 104/208/208 requests, 200,000 allocation units each;
  aggregate **$3 / 520 requests / 600,000 units**. No contingency authorized.
- Each case: $0.30 / 26 requests / 100,000 units; 1–5 atomic claims and at most one
  evidence-driven reformulation per atom. Byte/framing allocation units are not
  actual model tokens. Provider input/output/reasoning usage is recorded separately.
- Model `gpt-6.1-sol`, low reasoning, strict Responses schemas/Pydantic. Maximum
  1,024 completion tokens including reasoning; input ceilings D=4,096, S=24,064,
  A=7,168, R=4,096. 45-second HTTP / 300-second worker deadlines, one worker,
  zero provider retries/fallback; unchanged 65-second rolling 90%-quota admission.
- Explicit policy: **continue_contained_decomposition_only_v1**. A terminal
  decomposition-only output rejection or explicit ambiguity can permit the next
  case only after exact known-usage/ledger/read-back checks and worker release.
  Preserve the failure and never retry it. No valid verdict is invented for it.
- Session safety/provider/usage/authorization/budget/deadline/source failures stop
  immediately. Selection/assessment validation failures also stop this conservative
  policy. A stopped or incomplete batch returns nonzero after saving its index.
  Do not interpret saved records or a completed API response as benchmark success.
- All twenty predictions must come from this implementation/cohort. Normal G3,
  twelve audited reference occurrences, G4, verdict routing, saved read-back and
  unchanged scorer remain mandatory. The application receives only claim text.

Simple historical successes imply roughly $0.15–$0.27 standard cost for twenty
similarly small runs; compound, large-context and reformulated cases may cost more.
This is not a cost guarantee. Hard caps can prevent completion of a case or batch;
deadline/provider failures can also stop early. Preserve and report all outcomes.
Rates checked 5 December: standard input/output $2/$10 per million; journal reserves
and conservative settlement remain $5/$10. Reasoning is included in output, not
charged twice. Current credit balance and quota are **unverified for this cohort**.

## Required fresh confirmation and separate owner approval

Confirm at least **$3 available credit, 666,667 available daily tokens and 578
available requests**, current model access/pricing, applicable TPM/RPM/TPD and the
actual separate input/output limit status, and no other intentional requests.
Previously reported 1,000,000 TPM / 5,000 RPM / 1,350,000 TPD are historical account
limits, not remaining headroom. Enter no key in chat or an account-evidence file.

One message may authorize all three exact digests and the explicit policy within
the $3 aggregate cap; no extra per-batch approval is needed if all gates continue
to pass. Owner confirmation must be genuine and grants expire within two hours.

Copyable authorization **template, not a grant**:

> I freshly confirm the required minimum credit, daily token/request headroom,
> model access, current pricing, applicable minute/split limits and no other
> intentional account requests. I authorize exactly one sequential execution of
> the three recovery-v2 manifests listed above, explicitly including their UUIDs
> and SHA-256 digests, on cohort b4d042b7-8f4a-4506-a0c7-2aead3a2fbf1.
> Maximum $1 per batch/$3 aggregate, 520 requests and 600,000 allocation units;
> unchanged per-case/request/deadline limits, zero HTTP retries/fallback, one worker.
> I approve continue_contained_decomposition_only_v1: save failed cases without
> retry and continue only after the required known-usage/terminal-run checks.
> Stop on every session-level failure; no contingency or additional allocation.

For an unambiguous approval, include the three UUID/digest pairs from the table
verbatim. This document does not supply missing account facts or owner approval.

## Commands after actual approval only

From the project root, first revalidate code/source/reference and public/private
manifest digest equality, current prices, exact caps, absence of consumed slots,
other workers and expired/unknown reservations. No credential/model probe call.

```powershell
$claimVeritasPython = '.\backend\.venv\Scripts\python.exe'
& $claimVeritasPython scripts/evaluate.py validate --dataset evaluation/frozen-ai-exploratory-v1.json
```

Use the existing `docs/openai-account-evidence.example.json` to create a **new**
ignored `artifacts/g8-recovery-v2/account-evidence.json`, populated only with fresh
owner declarations. Its null template values deliberately fail validation. Preserve
all prior account files/grants. Only after explicit approval, record grants:

```powershell
& $claimVeritasPython scripts/openai_session.py record-owner-approval --session 72a15b97-331c-42b4-a910-93f290fc7ccb --manifest-sha256 5f62e8575b7aeb3aa1c2c39ef5e82f13c883b3cf1919530343a4b3284c0a67f4 --account-evidence artifacts/g8-recovery-v2/account-evidence.json --owner-authorized
& $claimVeritasPython scripts/openai_session.py record-owner-approval --session f96bb869-b74c-4947-bd89-736232aa077f --manifest-sha256 e47dcd081d45523456a56a3670bfc78defc8b503d67c22a6ee8b51d33195ef6d --account-evidence artifacts/g8-recovery-v2/account-evidence.json --owner-authorized
& $claimVeritasPython scripts/openai_session.py record-owner-approval --session 8d59aaf1-138a-4a01-a5d7-e5286accc018 --manifest-sha256 ec6efc1bb1299552c48eda8c3d29d407e8c512ead28f025ec5fba70cf52d6684 --account-evidence artifacts/g8-recovery-v2/account-evidence.json --owner-authorized
```

Use the existing [scoped hosted configuration](hosted-application.md). Build the
verified image and set `OPENAI_SESSION_ID` to the **current batch only**, live flag
true only for that authorized scope. Keep the key in ignored local `.env`, backend
only; use `compose.yaml` plus `compose.openai.yaml`, one deployment only. Never print
expanded Compose environment. Verify `/api/v1/mode` and all bindings before dispatch.

Execute sequentially, switching the scoped backend session between these commands:

```powershell
& $claimVeritasPython scripts/benchmark_run.py execute-approved --dataset evaluation/frozen-ai-exploratory-v1.json --session 72a15b97-331c-42b4-a910-93f290fc7ccb
& $claimVeritasPython scripts/benchmark_run.py execute-approved --dataset evaluation/frozen-ai-exploratory-v1.json --session f96bb869-b74c-4947-bd89-736232aa077f
& $claimVeritasPython scripts/benchmark_run.py execute-approved --dataset evaluation/frozen-ai-exploratory-v1.json --session 8d59aaf1-138a-4a01-a5d7-e5286accc018
```

**Do not paste/run all three unconditionally.** Between batches require exit=0,
all scheduled cases saved, no stopped marker, matching receipts and zero unknown/
outstanding reservations. Reconcile cumulative known conservative cost ≤$3 and
unspent batch reserves, headroom and grant expiry before switching. On failure,
stop and close every remaining scope, preserve records and disable hosted mode.
Never rerun a failed case, extend a grant or create a new allocation automatically.

After authorized completion, combine **only these scopes'** unique case indices
into `artifacts/g8-recovery-v2/records-index.json`. Keep every failed/incomplete
case; do not borrow the old CV-01 success. Reuse read-only scoring/export:

```powershell
& $claimVeritasPython scripts/evaluate.py score --dataset evaluation/frozen-ai-exploratory-v1.json --records artifacts/g8-recovery-v2/records-index.json --output artifacts/g8-recovery-v2/score
& $claimVeritasPython scripts/render_evaluation.py --dataset evaluation/frozen-ai-exploratory-v1.json --scores artifacts/g8-recovery-v2/score --output artifacts/g8-recovery-v2/presentation
```

Close each approved scope using the existing `SessionStore.stop` completion marker,
then restore base Compose/mock mode with live flag false. Verify saved results and
accounting remain readable and no paid endpoint is ready. Update the final report,
tables/graphs and release documentation with actual measurements, failure coverage,
AI-only reference limitations and development exposure. No benchmark result exists
for this new cohort at preparation time.
