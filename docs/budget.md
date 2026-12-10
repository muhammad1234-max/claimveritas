# Current budget status

**Subsequent separately authorized web smoke, 3 December 2026:** one normal-web run,
three actual OpenAI HTTP-200 requests, 3,413 input / 518 output / **3,931 total**
tokens, including 339 reasoning tokens within output. Standard usage-derived
estimate **$0.012006**, conservative settlement **$0.022245**, outstanding reserve
**$0**. Session `19df691d-8b64-4b87-b664-b4da6e0f1806` is closed. Owner confirmed
sufficient credit/headroom before execution; no exact remaining balance or invoice
was queried or inferred. No benchmark spending is authorized. The $3.00 evaluation
allowance and initial $1.00 batch remain proposals. See
`live-web-smoke-2026-12-03.md`; earlier zero-spend entries describe their own phases.

Final integration sprint, 3 December 2026: **zero new OpenAI/Groq requests and
$0.00 new project API/hosting expenditure**. Fake-response token counts are synthetic
and never included in real usage. Current credit balance is unknown and must be
freshly owner-confirmed. Historical estimates below are not invoices/balances.

The accepted real Article 11 workflow used 4,165 actual provider tokens and a
$0.013098 standard historical estimate ($0.023805 conservative accounting).
Current standard pricing checked from official docs is $2/M input, $10/M output;
new reservations conservatively use $5/M input, $10/M output. Reasoning is part
of output. Unknown usage retains outstanding reserves; actual known usage settles
unused reserves. Sequential admission avoids reserving twenty worst cases at once.

Proposed only: $0.20 normal web smoke, then $1.00 representative three-case batch,
with further small allocations subject to review. A $3.20 overall initial envelope
requires at least that fresh available balance and does not guarantee all twenty
cases finish. No additional credit, recharge or paid tool is enabled. Exact per-run
and cumulative session caps are immutable in the separately approved manifest.
See `evaluation.md` and `hosted-application.md`. The original $100 project ceiling
is not permission to spend, and original ~$5 credit is not assumed unchanged.

---

# Budget record

| Date | Provider/category | Reason | Actual USD | Cumulative USD |
|---|---|---|---:|---:|
| 2026-11-08 | Local G0 development | Public package/docs access; no paid model or hosting calls | 0.00 | 0.00 |
| 2026-11-11 | G1 public source preparation | Official source download, offline parsing and tests; no model/hosting calls | 0.00 | 0.00 |
| 2026-11-16 | G0/G1 readiness | Local Docker images, DB/migration checks, source recheck and offline tests; no paid calls or hosting | 0.00 | 0.00 |
| 2026-11-16 | G2 local storage | Public model weights/dependencies; local CPU inference, PostgreSQL and tests; no hosted model calls or hosting | 0.00 | 0.00 |

Hard project ceiling: $100. Allocations: model $40, hosting/database $25,
optional domain $10, storage/monitoring $5, contingency $20. Allocations do not
authorize spending. User approval is required before any paid API usage.
This record covers actions performed for ClaimVeritas, not the user's Codex subscription.

G8-A (22 November 2026) used local CPU inference, Docker, offline tests and public
provider documentation. Paid model/hosting spending by these actions: $0.00.
G7 was pushed with explicitly approved temporary CI disable and restoration.
No G8 CI run, API inference request or hosting purchase was triggered. The live
trial estimate in `g8-verification.md` is a proposal, not spending authorization.

G8-B1 (28 November 2026) changed the preferred provider to GroqCloud using public
documentation and fake HTTP replies only. Local CPU regression tests and Docker
public image/dependency refreshes used no hosted inference or paid services.
Groq/OpenAI API requests: zero. Paid API/hosting spend for this phase: $0.00.
No CI workflow settings or account tier were changed. Account credit balance and
limits remain unverified; the older OpenAI trial estimate is historical, not a
current provider selection or authorization to spend.

29 November, G8-B2 preparation: local/fake transport tests and no-network planning
only. Zero live provider requests or paid API/hosting costs. The proposed one-shot
trial may consume Groq credits and requires a new explicit approval; no request is
reserved or sent by preparation. Reserved units are not actual token usage/billing.

29 November, approved single G8-B2 trial: one Groq request returned HTTP 400.
Actual token usage, credit consumption and monetary cost are unknown because no
usage was returned. Do not record quota counters/reservations as billed tokens or
assume zero cost. No retry, new paid service or tier change occurred.

Offline HTTP 400 follow-up: no additional provider requests or new paid services.
Diagnostics tests use synthetic HTTP responses and local DB/CPU resources only.
The original request's usage/cost remains unknown. Its allocation is not refunded,
reset or reused, and no second allocation is authorized for dispatch by this work.

Later on 29 November, the owner separately authorized one further diagnostic
request. Independent allocation `second-groq-decomposition-diagnostics-v1` was
consumed once; HTTP 400/json_validate_failed, no retry. Actual usage, credits and
cost remain unknown for this request too. No quota reservation is reported as
actual usage. No paid-tier upgrade or new service was enabled. Both reservations
remain consumed; no additional request is authorized.

Third-trial preparation, later 29 November: owner approved an independent
low-effort allocation only. Reserved input bound 1,451 + output cap 1,024 = 2,475
under the unchanged 4,096 ceiling. This is neither actual usage nor billing.
No third request, hosted call, new paid service or tier change occurred. The
allocation is prepared/dispatch unauthorized; execution requires new explicit
approval. Historical failed-request usage/credits/cost remain unknown.

Third-trial later execution: owner separately approved one request on the existing
prepared allocation. HTTP 200, actual provider usage **221 input / 218 completion /
439 total tokens**, no retry. These are actual tokens, not the 1,451 input bound or
1,024 output cap. Invoice/credit impact was not queried or inferred from token
counts. No tier upgrade or new paid service. All three guards remain consumed;
no further request is authorized. No full workflow or benchmark ran.

G8-B3 preparation: zero additional hosted requests or new paid services. All
model-dependent workflow tests use fake HTTPS with explicitly synthetic usage.
Do not add those fixture tokens to the three historical trials' real accounting.
The proposed six-request workflow allocation is design only and has not been
created or authorized. New provider/total bounds are not permission to spend.
Current account quotas/credits and a durable per-request journal remain live gates.

G3 local retrieval/testing used the existing cached CPU model and local Docker DB;
no hosted model calls, paid API use or new hosting were provisioned. The authorized
G2 GitHub push triggered the existing private-repository CI workflow (successful);
account-level CI allowance/billing attribution was not verified and is not asserted
to be zero. G3 remains a local commit, without another remote workflow trigger.


4 December, exploratory reference freeze/preparation: zero new hosted requests
or paid model usage. Three ungranted normal-runner manifests each cap at $1.00;
aggregate proposed $3.00, 520 requests, 600,000 allocation units. Owner reports
approximately $5.00 available, dedicated to the project; no balance API query was
made and remaining $2.00 is not authorized contingency spending. Fresh minimum
sufficiency/quota/pricing/model evidence and separate execution approval remain
mandatory. All historical costs/unknown usage and consumed allocations persist.
No CI push, tier change, automatic recharge or paid service was enabled.


5 December, exact owner-authorized exploratory benchmark: four actual OpenAI
HTTP-200 requests, 1,853 input/428 output/2,281 total tokens; 239 reasoning tokens
already included in output. Standard estimate $0.007986, conservative settlement
$0.013545, outstanding/unknown usage zero. CV-01 completed; CV-07 offset validation
failure stopped all three scopes. No batch-2/3 call, retry, fallback, contingency,
new allocation, upgrade/recharge or account-balance query. All scopes now closed.
Original $3.00 authorization is not a reusable balance after closure. Private
account evidence records genuine owner-confirmed minima; no exact balance is invented.

## Closed recovery evaluation, 5 December 2026

Batch 1 used $0.034538 and batch 2 used $0.050314 at standard estimated rates. Batch 3 had zero dispatches. The $0.084852 total covers 28 settled requests. The conservative journal charge was $0.157230. Outstanding and unknown reservations were zero. The session stopped before CV-17 selection dispatch. No post-run balance or invoice was read. [Reconciled receipts](../evaluation/results/recovery-v2/README.md).

## Admission-v3 actual usage

64 requests used 57,258 known input and 6,631 known output tokens. Standard usage-derived expenditure was $0.180826. Conservative settlement was $0.352600, with 0 unknown requests and $0.000000 outstanding.

The authorized ceiling was $3 aggregate, with $1 per batch. No contingency was authorized. [Receipts](../evaluation/results/admission-v3/README.md).
