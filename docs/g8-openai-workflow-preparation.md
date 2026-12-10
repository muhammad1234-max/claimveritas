# OpenAI full-workflow experiment — offline preparation, 2 December 2026

The successful one-request diagnostic and its nine local audit files remain
unchanged. Its result documentation was preserved in `128dfed`; new work is on
`codex/g8-openai-workflow-trial`. Original Groq trials, G0–G8 work, README and tmp
are retained. No provider request, benchmark, push/CI change or G9 work is made.

## Manifest for owner review — not authorized

- Allocation: `openai-art11-workflow-v2`
- UUID: `5ebad174-3844-44e3-bee1-ccbf48f2fce7`
- Canonical manifest SHA-256:
  `a7ea30fb1608ad8fed2bdb34219b2c114f76402351f3315e53cfd2448ed4a892`
- Ignored directory: `artifacts/openai-workflow/openai-art11-workflow-v2/`
- Files: immutable manifest and digest-bound pending authorization only. No live
  grant, consumption, worker claim, reservation or outcome exists.

Claim:

> The technical documentation of a high-risk AI system shall be drawn up before that system is placed on the market or put into service and shall be kept up-to-date.

The earlier unapproved v1 draft (`180095dc-85f5-46c6-ab0b-d1e9f0d21939`, digest
`577000e160b95e0201114bff99f5883d5d6bdfc5abbaf2e743c2e4cbac887f4e`)
is preserved byte-for-byte at its original directory. Final review added guards
against hosted test-clock/fake-transport/executor/database injection. Its code
bindings are therefore superseded; it was never authorized or dispatched. No
manifest was overwritten or reservation reset to create v2.

## Complete runtime path

Scoped local CLI → G5 LangGraph's normal decomposition prompt → real OpenAI
Responses adapter → G3 hybrid search → only audited reference traversal → span
selection → G4 exact stored-text verification → OpenAI assessment → deterministic
four-state verdict/review routing → shared G7 PostgreSQL persistence → saved-run
read-back with G4/provenance validation again. No frontend timeout dependency.

The hosted path constructs no MockModelClient/OfflineWorkflowModel, and never
injects the successful diagnostic's saved decomposition. Pure, lossless evidence
packing was extracted from the existing Groq helper; original offered source
coverage, aliases/offsets and audited links remain intact. Normal prompts/contracts
and G3/G4 tools remain unchanged. No corpus text, embeddings or references changed.

The prior diagnostic asked the model to copy a single claim. That success does not
prove normal-prompt decomposition or entailment accuracy. Offline tests verify the
normal routing/adapter using fake replies; real behavior remains unmeasured here.
Three requests are feasible for **one** unambiguous atomic claim. Multiple atomic
claims, ambiguous decomposition, over-cap context or provider failure stop safely.
Reformulation is zero only in this experiment; original normal retry policy stays.

Hosted results have a distinct model ID, `assessment_mode=hosted`, a neutral
workflow prefix and no serialized `mock_scenario`. Legacy database scenario column
uses `openai_hosted_trial`, not a scripted outcome. Offline test runs use
`offline_fake` audit mode and explicit fake labels. Main web application remains
mock-only and live inference stays disabled globally.

## Deadlines and pacing

The successful diagnostic took 13.453 s, close to its 15 s bound; one observation
cannot predict the larger requests. Proposed HTTP wall limit **45 s**, no retries;
worker **360 s**, concurrency one; minimum **65 s from response completion** to
next dispatch. Three maximum HTTP intervals plus spacing consume 265 s, leaving
95 s for spawn, cached embedding initialization, local tools and finalization.
Worker admission stops if the next wait plus request cannot fit. Parent process
termination and underlying pre-POST/read deadlines bound late DNS/HTTP activity.

A validated scoped Limits subclass permits 360 s; the original graph Limits
300 s ceiling and the old diagnostic's 15/20 s bounds remain unchanged. Hosted
entrypoints reject injected clocks, fake transports, inline executors and alternate
database engines before consumption. None of the proposed limits is activated
for a live request by this preparation.

## Serialized size, token planning and cost

| Stage | Measured wire bytes | o200k proxy tokens incl. framing | Byte/framing input bound | Declared input ceiling | Output cap |
|---|---:|---:|---:|---:|---:|
| Decomposition | 1,177 | 785 | 1,689 | 2,048 | 1,024 |
| Evidence selection | 22,690 | 4,618 | 23,202 | 24,064 | 1,024 |
| Assessment | 2,390 | 1,088 | 2,902 | 7,168 | 1,024 |

These measurements come from actual normal graph requests over the local corpus
with deterministic fake replies. Selection includes the losslessly packed offered
windows. Assessment size depends on actual selected/verified evidence; this row is
one fixture, not a guarantee of future size. No legal text is pruned to force fit.
If required context cannot fit, fail/review before dispatch rather than resize.

Pinned o200k ordinary BPE is a **proxy, not a verified GPT-6.1 tokenizer**. Its
6,491 estimated input tokens plus 3,072 completion caps total 9,563 proxy tokens.
Byte/framing units (UTF-8 wire bytes + 512) are distinct conservative planning
bounds and are used for financial/rate admission. Future actual usage is recorded
separately and must stay within its reservation. No actual tokens were consumed.

Rechecked official standard pricing: $2/M input and $10/M output. Reserve $5/M
input to cover published short-context cache-write rates, with no discounts, and
$10/M output including reasoning. Stage maximum cost ceilings: $0.02048,
$0.13056 and $0.04608. Full declaration: **33,280 input + 3,072 output = 36,352
planning tokens**, conservative **$0.19712**, below the **$0.20** allocation cap.
The measured fixture's byte/framing bounds with full output caps reserve $0.169685.
Standard uncached rates at declared ceilings would be $0.09728; at proxy estimates
and full completions $0.043702. All are estimates, not provider billing receipts.
[Pricing](https://developers.openai.com/api/docs/pricing).

## Account evidence and remaining gates

Owner dashboard report (1 December): 1,000,000 TPM, 5,000 RPM, 1,350,000 TPD,
50,000 IPM. RPD and separate input/output TPM are **not shown** and remain null,
not unlimited. No images are requested, so IPM is irrelevant. No account API probe.

With 10% quota margin, available configured planning allowances are 900,000 TPM,
4,500 RPM and 1,215,000 TPD. Largest single input+completion allocation is 25,088;
whole experiment 36,352 and three requests. These fit the reported configured
limits. Response-end 65 s spacing conservatively separates minute windows, even
though the reported shared limits also have room for all three planned calls.

**Current remaining credit and daily quota were not observed.** Configured limits
are not remaining headroom. Live approval requires fresh owner verification of at
least $0.20 credit, 40,392 daily token headroom and four available requests (10%
margin), plus model access, unchanged standard/global pricing and no other
intentional account requests. Limits not shown cannot be silently assumed absent;
if sufficient headroom cannot be established, keep dispatch blocked. External
traffic or provider admission conditions can still cause 429; stop without retry.
Provider project-budget notifications are not hard caps.

## Accounting and authorization

Every request has an exclusive durable reservation before exchange, fixed operation
order and schema, 1,024 output cap and retained safe outcome. Unknown/inconsistent
usage, errors, timeouts or budget exhaustion permanently stop the allocation. No
refund/reuse, fallback, paid tools, pricing-tier/model change or quota assumption.
Reasoning-token and cached-input counts are retained when present, unknown when
omitted/null, bounded by their parent totals. Hidden reasoning content is ignored.
Reasoning is already included in output totals; it is never charged twice. The
old diagnostic's unavailable breakdown is not retroactively invented/backfilled.

Owner must separately authorize **this v2 allocation, UUID and digest**, with fresh
nonsecret account/headroom facts. Operator revalidates bindings/local readiness,
then exclusively records `authorize(...)`. Consumption precedes DB admission and
worker creation; worker claim and per-request reservations precede exchange.
Failure/interruption permits read-only recovery, never another dispatch.

As in existing G5/G7 contracts, run `status=completed` means graph termination,
not a supported claim or successful three-stage experiment. Provider failures may
terminate with `NEEDS_REVIEW`; inspect stopped/usage receipts and the assessment
before declaring success. A successful complete experiment must actually execute
all three validated provider stages and pass final citation/read-back checks.

Future command, **only after all gates and separate explicit approval**:

```powershell
.\backend\.venv\Scripts\python.exe scripts/openai_workflow_trial.py --execute-approved
```

Read-only saved result afterward:

```powershell
.\backend\.venv\Scripts\python.exe scripts/openai_workflow_trial.py --read
```

No live grant or execution command was invoked. G8 remains partial; no G9 work.

## Verification results

Final complete backend invocation: `pytest --run-db --run-model` with cached CPU
weights and fake hosted providers: **634 passed, zero failures/skips, 1,403.37 s
(23 min 23.37 s), exit 0**. One complete run covers final code and includes 24 new
cases (15 unit, nine integration), normal LangGraph routing, actual G3/ref/G4,
PostgreSQL save/reload, source/provenance validation, spawned worker, interruption
recovery, request spacing, denial of hosted test injection, terminal provider and
usage failures, budget exhaustion, insufficient evidence and optional reasoning
details. Fake success explicitly fails the test if an internal mock workflow
client is called. This verifies wiring, not live model quality/latency.

Focused scoped allocation cases: 15 passed (17.85 s). Focused integration: nine
passed (163.90 s); earlier mixed protocol/packing regressions: 54 passed (27.46 s).
Ruff lint/format (138 Python files), OpenAPI and frozen snapshot checks passed.
Frontend lint/types and both render suites passed, including invalid quotations.
Final backend Docker build/start and read-only local operational smoke passed;
no inference, new dependencies, image-tier upgrade or persistent-volume cleanup.

All seven frozen database table hashes/migration match before/after the full suite.
All **82 historical audit/result/README hashes** match; first diagnostic data and
its documentation remain unchanged, tmp retained. Both superseded v1 draft files
match their preserved hashes. v2 manifest/digest/source bindings match and only
the two prepared files exist. Scoped credential scan: 14 project files, zero
signature or actual-key matches; main live flag false, no live grant or dispatch.

Initial fixture failure assumed the user claim was identical to stored Article 11.
Corrected the fixture to select original offsets (including NBSP and "up-to date")
without altering source text, G4 rules or production prompts. A new unit test had
a missing BudgetDenied import, corrected before final verification. The first
pre-hardening full run was deliberately interrupted while tightening the hosted
test-injection boundary; it is not counted as completion evidence. v1 was retained,
not reset or overwritten. Final complete run above has no unresolved test failure.

Remaining live gates: new exact-v2-manifest authorization and fresh owner-confirmed
credit/quota/access/pricing/exclusivity proof. The normal live decomposition may
split the compound input into multiple claims; then the bounded experiment stops
rather than fitting extra requests into the budget. Exact GPT-6 tokenization and
live selection/assessment behavior are unmeasured. RPD/separate caps not displayed
are not evidence of unlimited quotas; provider rejection remains possible. Stop
here for owner review, with zero live requests in this preparation phase.
