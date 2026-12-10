# Proposed final benchmark configuration — not authorized

**Current selected method, 4 December 2026:** exploratory AI-only references are
adopted/frozen with explicit non-human-validated provenance. Original human methods
and their unmet criteria remain historical, not falsely fulfilled. No more READ
attestations or human annotation cycle is required for this selected exploratory
benchmark. Three exact unapproved manifests and current commands are in
`docs/g8-exploratory-execution.md` (from docs: `g8-exploratory-execution.md`).
Paid execution/results are still pending. Earlier human-freeze or draft-manifest
instructions below are preserved checkpoint context, superseded for this study.

4 December 2026. Use `scripts/benchmark_run.py`, the normal application/production
G5 workflow and existing read-only `scripts/evaluate.py score`. This is planning,
not a new allocation or execution grant. References are still unfrozen.

## Exact proposed batches and caps

| Batch | Case IDs | Request cap | Session cap | Total token allocation cap |
|---|---|---:|---:|---:|
| 1: four categories | CV-01, CV-07, CV-14, CV-16 | 104 | $1.00 | 200,000 |
| 2 | CV-02, CV-03, CV-08, CV-11, CV-12, CV-17, CV-18, CV-19 | 208 | $1.00 | 200,000 |
| 3 | CV-04, CV-05, CV-06, CV-09, CV-10, CV-13, CV-15, CV-20 | 208 | $1.00 | 200,000 |
| All, if separately authorized | Each of the twenty exactly once | **520** | **$3.00** | **600,000** |

These request maxima are upper bounds, not goals or predictions. Each case supports
one to five atoms, decomposition and up to five calls per atom: selection/assessment,
one optional reformulation, second selection/assessment. Hence at most 26 requests
per case. A simple no-reformulation one-atom path uses three; failures or lack of
evidence may stop earlier. Do not impose a three-request profile on compound claims.

Per case: **$0.30**, **100,000 aggregate allocation units**, **26 requests** maximum.
Per request: OpenAI `gpt-6.1-sol`, low reasoning, Responses strict JSON Schema,
**1,024 output tokens including reasoning**, zero HTTP retries, concurrency one,
no fallback/paid tools. HTTP **45 s**, worker **300 s**. Input ceilings remain
Decomposition 4,096 / Selection 24,064 / Assessment 7,168 / Reformulation 4,096.
Required context is never pruned to satisfy spending limits. A cap can stop a case;
it does not guarantee complete processing of five expensive atoms.

Financial/token/request caps are all enforced independently. The $1.00 session
cap can stop a four-case batch before all four $0.30 case allowances are spent.
Unused reserve is released only after known usage is settled; missing usage stays
reserved and stops execution. Never authorize extra replacement sessions that could
exceed the remaining $3.00 envelope. Only one session/worker is active at a time;
close or finalize the previous session before preparing the next. Reconcile prior
known costs **plus outstanding/unknown reservations** before each continuation.

## Prices, observations and rate limits

Official documentation checked 4 December: standard input **$2/million**, output
**$10/million**, cache writes **$2.50/million**. Low reasoning/Responses remain
supported. [Official GPT-6.1 Sol model documentation](https://developers.openai.com/api/docs/models/gpt-6.1-sol).
The existing conservative journal retains **$5/million input + $10/million output**
reservations/settlements. No cache discount, alternate service tier or paid tool is
assumed. These are token-derived estimates, not an invoice or a balance query.

The two observed single-obligation development workflows used 3,931 and 4,165
actual tokens, costing $0.012006 and $0.013098 at standard rates. Multiplying those
observations by twenty gives **$0.24012–$0.26196 standard**, or **$0.44490–$0.47610**
under their conservative settlements; 78,620–83,300 tokens. This is an illustrative
simple-run analogy, **not a reliable benchmark prediction**: compounds, larger
evidence and reformulation can cost substantially more. The $3.00 ceiling remains
a conservative proposal, not an assertion about available credit or guaranteed
completion. A request must fit its actual serialized reservation before dispatch.

The existing 65-second **rolling admission window** remains; there is no inherited
mandatory 65-second sleep between each call in the normal application. Reservations
remain counted until response completion plus 65 seconds. Admission uses at most
90% of freshly confirmed RPM/TPM and applicable split limits, further restricted
by numeric provider headers. Reported account limits were 1,000,000 TPM / 5,000 RPM /
1,350,000 TPD; **remaining headroom is not established by configured limits**.
For each proposed 200,000-token session the existing 90% daily gate requires at
least 222,223 remaining daily tokens. Request headroom must be at least 116 for
batch 1, or 232 for each later batch. Fresh credit ≥ that session's $1.00, model
access, unchanged pricing, applicable/split limits and no other intentional account
requests must also be genuinely confirmed. Daily/session caps can stop continuation.

## Prerequisites and exact preparation procedure

1. Settle owner decisions for every final case, adopt exact candidate version,
   validate/freeze the references with actual provenance and retain final checksum.
2. Confirm the evaluation model/prompts/retrieval/G4/policy are unchanged; record
   code/source/reference hashes before execution. Keep answers out of prompts.
3. Keep local credentials ignored and live flags false during preparation.
4. **Only after references are frozen**, prepare the first manifest:

```powershell
$python = '.\backend\.venv\Scripts\python.exe'
& $python scripts/benchmark_run.py prepare --dataset evaluation/frozen-ai-v3.json --ids CV-01 CV-07 CV-14 CV-16 --max-micro-usd 1000000 --max-run-micro-usd 300000 --max-requests 104 --max-tokens 200000 --max-run-tokens 100000
```

The frozen filename is a proposed destination, not an existing completed reference
set. The command creates a digest-bound manifest, not permission to spend. The
current draft cannot pass it. No UUID/digest/grant is invented in this report.

5. Owner supplies separate approval for that exact UUID/digest and fresh minimum
   account evidence, for example: **“I authorize one execution of batch 1, UUID
   [actual UUID], SHA-256 [actual digest], only CV-01/07/14/16, at most $1.00 total,
   $0.30/case, 104 requests, 200,000 token allocation, unchanged 45/300-second,
   zero-retry/concurrency-one controls. I confirm fresh sufficient credit,
   quota, model access, pricing and applicable limits.”** Placeholder text is not
   an actual approval. Overall $3.00 is still a proposal; later batches need review
   and separate authorization within the remaining envelope.
6. Only after approval, use existing `scripts/openai_session.py record-owner-approval`
   and ignored account-evidence JSON as documented in `hosted-application.md`;
   enable the single scoped local backend and verify its mode. Never expose keys.
7. Execute once with `scripts/benchmark_run.py execute-approved --dataset
   evaluation/frozen-ai-v3.json --session [UUID]`. Disable hosted mode and close
   the session afterward. Do not run host and Docker hosted backends together.

## Failures and artifacts

Stop further provider dispatch on authorization/source/usage/budget/schema/provider
failure, refusal, timeout or rate limit. Zero automatic HTTP retries. One bounded
evidence-driven reformulation remains a different, accounted model operation.
Record a failed/incomplete case before stopping; preserve unknown usage/reserves
and interruption guards. Read-back is permitted; POST redispatch is prohibited.
No automatic replacement allocation or model switch. A later batch may cover
unattempted IDs only after separate approval. Never selectively rerun failed cases.

Each session saves immutable manifest/authorization, pre-dispatch reservations and
sanitized outcomes, case run UUIDs, original-input top-five retrieval probes,
per-atomic retrieval/audited paths/G4 citations, PostgreSQL saved results and
independent read-back, accounting receipts, failures and `records-index.json`.
Combine unique batch index entries once, retaining incomplete/failure records and
never adding historical development successes as benchmark predictions. Score:

```powershell
& $python scripts/evaluate.py score --dataset evaluation/frozen-ai-v3.json --records artifacts/final-benchmark-records-index.json --output artifacts/final-benchmark-score
```

Index/output names are proposed destinations. Metrics retain every case in the
defined denominators; missing cases are failures, zero quotations is N/A, partial
batches are not final twenty-case scores. Publish confusion matrix, hit@5 and
macro/micro recall, insufficient recall, G4 integrity, tool success, per-category
and necessary-evidence-group coverage, abstention/failures, actual tokens/reasoning,
unknown accounting, cost estimates and latency. Targets are unchanged, not promised.
