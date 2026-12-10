# Exact exploratory benchmark execution handoff — no dispatch authorized

**Actual outcome, 5 December 2026:** the owner authorized all three exact manifests
and supplied fresh account confirmation. Execution stopped safely in batch 1:
CV-01 completed; CV-07 failed decomposition input-offset validation. Eighteen cases
were not executed. Four HTTP-200 calls used 2,281 tokens ($0.007986 standard
estimate; $0.013545 conservative settlement). All scopes are closed/nonresumable,
mock mode is restored and no further paid request is authorized. See
`g8-real-benchmark-partial.md` and `evaluation/results/exploratory-v1-partial/`.
Prepared-manifest approval instructions below are historical: do NOT rerun them
for these stopped allocations. Full G8 evaluation remains incomplete.

4 December 2026. Source-grounded dual-model AI-annotated exploratory references are
frozen. No real benchmark result exists yet. No paid request was made by preparation.

Frozen file: `evaluation/frozen-ai-exploratory-v1.json`.
Benchmark checksum: `2f702fc238a068539d5d65eab9419b53e93d876be24b2f15c4eec4e8c4789c53`.
Protocol/provenance: `dual-model-ai-exploratory-v1` /
`ai_annotated_exploratory_not_human_validated`. Full original lineage and decisions
are described in `evaluation/exploratory-v1/README.md`.

## Prepared immutable manifests

| Batch | Cases | UUID | Manifest SHA-256 |
|---|---|---|---|
| 1 | CV-01/07/14/16 | 9cedee8e-56f7-45b9-a056-9a16ee41fb7e | 85e16b984e37103ff0163e7aaf8b2af80db133cb145851211b24561497e7106c |
| 2 | CV-02/03/08/11/12/17/18/19 | 179a7737-b666-4590-85e7-d39a0282444b | a1c3758ffc6a468917b339527ee671239c77d518a7b5e39a1857b5ba5d157f46 |
| 3 | CV-04/05/06/09/10/13/15/20 | 4181740c-0605-4281-92c8-e3258fdc26b7 | 40ac1f11f2001aeab600a668bdb28338cea159c4d8886e0acf9477f097bd1b1b |

Actual manifests are `artifacts/openai-sessions/<UUID>/manifest.json`; each has a
separate immutable case/run-ID list in `benchmark.json`. A public pointer/limits
receipt is `evaluation/exploratory-v1/batch-manifests.json`. All three bind current
application source files, source SHA, exact frozen payload and allowed claim hashes.
All were verified with **zero consumed slots, zero grants and permission false**.
Do not regenerate them, reuse consumed historical allocations or alter their caps.

## Exact caps

- Batch 1: four cases, **$1.00 / 104 requests / 200,000 allocation units**.
- Batch 2: eight cases, **$1.00 / 208 requests / 200,000 allocation units**.
- Batch 3: eight cases, **$1.00 / 208 requests / 200,000 allocation units**.
- Aggregate authorized ceiling, only if later approved: **$3.00 / 520 requests /
  600,000 allocation units**. Approximate remaining $2.00 is **not authorized**.
- Per case: **$0.30 / 26 requests / 100,000 allocation units**. Up to five atoms
  and one evidence-driven reformulation each; no artificial one-atom restriction.
- Model `gpt-6.1-sol`, low reasoning, strict Responses schema/Pydantic; **1,024
  output tokens including reasoning**, zero HTTP retries/fallback, concurrency one.
- Input unit ceilings: decomposition 4,096; selection 24,064; assessment 7,168;
  reformulation 4,096. Actual serialized reserves are checked before each request.
- HTTP **45 seconds**, worker **300 seconds**; existing 65-second rolling rate
  window and 90% account admission remain, without an unconditional 65-second gap.

Input allocation units are conservative byte/framing bounds, not measured provider
tokens. Actual provider input/output/reasoning usage and usage-derived estimates
are recorded separately. Missing/inconsistent usage stays unknown/reserved and
stops further dispatch. No reserve is reported as an invoice or refunded silently.

Current recorded standard prices are $2/million input and $10/million output;
conservative journal reserve/settlement remains $5/million input and $10/million
output. Official model pricing was checked 4 December; owner reconfirms unchanged
before dispatch. Two historical simple development runs extrapolate to roughly
$0.24–$0.26 standard for twenty similarly small cases, but compound/evidence/retry
sizes can cost much more. That is an analogy, not a benchmark forecast or guarantee.
Do not reduce evidence quality to make a case fit. Exhausted caps are visible stops.

## Required preflight and separate owner authorization

The local OpenAI key is configured (boolean only). Main application live inference
is false. Approximate $5 credit is an owner report, not a queried exact balance.

Before executing a batch, verify manifest/code/source/reference bindings, key/model
configuration, no other active worker, no unfinished/unknown previous accounting,
fresh sufficient minimum credit/daily headroom, unchanged pricing and applicable
limits. Previously reported limits: 1,000,000 TPM, 5,000 RPM, 1,350,000 TPD; no
separate limits shown. Confirm these remain applicable. No credential/model-access
probe call is authorized or necessary.

For batch 1 alone, confirm at least **$1.00**, **222,223 daily tokens** and **116
available requests**, plus applicable minute/split limits and model access. The
90% gates explain the larger headroom than the manifest caps. If authorizing all
three together, confirm at least **$3.00**, **666,667 daily tokens**, **578 available
requests**, and the reported minute limits so aggregate reservations also fit.
Approximate $5 is not substituted for these minimum sufficiency declarations.

One explicit authorization message can name all three immutable digests and the
overall $3.00 ceiling; three extra approval conversations are not inherently needed.
Alternatively authorize only the first $1.00 batch. No extra source-inspection or
human-annotation approval is required by this AI-only protocol. Existing grants
expire after two hours; expired/changed prerequisites require fresh confirmation,
not an automatic extension. Execute sequentially; review accounting between batches.

Example authorization for **batch 1 only**:

> I authorize one execution of batch 1, UUID 9cedee8e-56f7-45b9-a056-9a16ee41fb7e,
> SHA-256 85e16b984e37103ff0163e7aaf8b2af80db133cb145851211b24561497e7106c,
> only CV-01/07/14/16, maximum $1.00 total/$0.30 per case, 104 requests and
> 200,000 allocation units, with unchanged model/schema, 1,024 output cap,
> 45/300-second deadlines, concurrency one and zero HTTP retries/fallback.
> I freshly confirm sufficient minimum credit, daily and minute headroom, model
> access, unchanged pricing/applicable limits and no other intentional requests.

This example is **not** the owner's actual execution approval.

## Commands — run only after actual execution approval

Use the existing ignored account template; enter confirmed values locally, no key:

```powershell
Copy-Item docs/openai-account-evidence.example.json artifacts/g8-exploratory-v1/account-evidence.json
```

Complete its null fields only with genuine owner declarations. Do not overwrite an
existing evidence file. **After explicit approval**, record the first scoped grant:

```powershell
$python = '.\backend\.venv\Scripts\python.exe'
& $python scripts/openai_session.py record-owner-approval --session 9cedee8e-56f7-45b9-a056-9a16ee41fb7e --manifest-sha256 85e16b984e37103ff0163e7aaf8b2af80db133cb145851211b24561497e7106c --account-evidence artifacts/g8-exploratory-v1/account-evidence.json --owner-authorized
```

The flag is a record of prior owner permission, not permission to grant yourself
access. For later batches use their exact UUID/digest only if included in the actual
authorization. Then enable one local hosted backend using `hosted-application.md`;
Docker uses the existing `compose.openai.yaml`. Never print expanded environment
or run host and Docker hosted backends together. Confirm `/api/v1/mode` and execute:

```powershell
& $python scripts/benchmark_run.py execute-approved --dataset evaluation/frozen-ai-exploratory-v1.json --session 9cedee8e-56f7-45b9-a056-9a16ee41fb7e
```

After the authorized batch, finalize accounting, close its scoped session and
disable live flags. Only continue with subsequent already-authorized batches if
all conditions still hold; otherwise stop. No failure is selectively rerun, no new
replacement allocation is automatic, and no contingency is spent.

## Read-only scoring and presentation exports after real execution

Keep all failed/incomplete results. Combine unique actual batch index entries into
`artifacts/final-benchmark-records-index.json`; never add historical development
successes as benchmark predictions. Preserve all twenty denominators, with missing
cases counted explicitly. The normal runner sends **claim text only** to the API.

```powershell
& $python scripts/evaluate.py score --dataset evaluation/frozen-ai-exploratory-v1.json --records artifacts/final-benchmark-records-index.json --output artifacts/final-benchmark-score
& $python scripts/render_evaluation.py --dataset evaluation/frozen-ai-exploratory-v1.json --scores artifacts/final-benchmark-score --output artifacts/final-benchmark-presentation
```

Expected actual artifacts: per-case PostgreSQL saves/read-back, original-input and
per-atomic retrieval probes, audited paths, G4 citations, immutable accounting,
cases JSON/CSV, summary JSON, metrics/per-category SVGs, confusion-matrix SVG and
complete HTML table. Export validates scorer checksums and recalculates unchanged
metrics; it rejects mock, empty, inflated or mismatched data. No real result/graph
has been generated yet. Use “agreement with AI reference labels”, not independently
validated legal accuracy. Targets remain comparison goals, not promised results.
