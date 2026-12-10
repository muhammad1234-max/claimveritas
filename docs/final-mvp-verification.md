# Final MVP integration verification

**Current update, 4 December 2026:** the web smoke described below as prepared
was subsequently executed successfully and closed; see `live-web-smoke-2026-12-03.md`.
Both actual proposed-v3 AI reviews are now consolidated with explicit historical
lineage. Actual owner adjudication/adoption/freeze and the real twenty-case
benchmark remain pending; see `g8-v3-consolidation.md` and
`g8-final-benchmark-execution.md`. Earlier pending-smoke/forty-missing-judgment
statements below are checkpoint history. No new paid request is authorized.

**Subsequent authorized live validation:** the normal web smoke succeeded on
3 December with all three OpenAI stages, one exact G4 quotation, SUPPORTED and
independent PostgreSQL/API/browser read-back. Session `19df691d-8b64-4b87-b664-b4da6e0f1806`
is closed; main mode is mock again. Usage 3,931 tokens, standard estimate $0.012006.
See [actual execution](live-web-smoke-2026-12-03.md). The earlier offline sprint
and its no-spend statements below remain chronological evidence, not the current
status of that subsequently authorized smoke. No benchmark has been run.

3 December 2026. Branch `codex/final-mvp-completion`, based on accepted `37b7162`.
The working demonstration, accepted real OpenAI result, all earlier goal history,
consumed Groq/OpenAI allocations, source/vectors and reviewer records are preserved.
No provider request, paid service, GitHub push or CI setting change is authorized
or performed by this sprint. The complete project is **not yet finished**.

## Original requirements and implemented scope

The [117-item acceptance inventory](final-requirements-audit.md) classifies original
proposal/plan definition items, goal tasks and exits. D1 lacks independent teammate
laptop evidence; legal multi-hop necessity requires human review; G8 final gold/
metrics and G9 final measured report/recording/release remain open. Current plan
status supersedes the old presentation scheduling without deleting historical logs.

Normal hosted mode now reuses the existing Responses adapter, strict schemas,
Pydantic, G5 graph, actual G3/audited references, G4, G7 persistence and G6 reviewer
contracts. It accepts 1–5 atoms and the original one-reformulation-per-atom policy.
No old single-atom experiment profile or replayed model output is substituted.

The frontend displays mode/model provenance, omits scenario controls in hosted
mode and polls saved running results after HTTP 202. GETs never dispatch. The
default Compose stays mock-only; the historical viewer is fixed-run/read-only.
Local hosted mode requires a separate digest-bound session approval and ignored
key/configuration. There is no unrestricted public paid endpoint or fallback.

The shared session journal durably admits runs/worker/request reservations and
settles actual known usage conservatively, retaining unknown reserves. OS locking
enforces project concurrency one. Per-run/session request/token/money limits,
45-second HTTP/300-second isolated worker deadlines, zero HTTP retries, source/
code bindings and fail-stop behavior remain mandatory. Normal policy supports up
to 26 requests; a smaller owner cap can stop early. See [policy](hosted-application.md).

The general benchmark runner is a client of that normal API. Human-frozen gold is
required for hosted preparation/execution. Only original claim text and control
IDs/mode reach the workflow. It measures original-input initial top five, retains
per-atomic attempts, independently reads saved results/G4, records failures and
usage, prevents duplicate dispatch and feeds the existing read-only scorer.
Actual fake-provider tests are not final accuracy results.

## Verification evidence

| Check | Observed result |
|---|---|
| Earlier accepted presentation regression | 619 passed / 139 explicit opt-in skips; not comprehensive |
| Targeted normal API + benchmark integration | 12 passed in 481.51 s before final compatibility/read-back refinements |
| Historical read-path/API regression after correction | 11 passed in 23.61 s |
| Actual frontend client → Next proxy → FastAPI → isolated G5 → real G3/G4 → fake Responses → PG/read-back/review | Passed; 3 fake calls, 0 hosted calls; runs `f576a9ec-27a2-4ff2-af7d-7fab7ab81842` and final bounded-polling repeat `fc78b802-8abc-4e1a-bdf5-39010eb2ebe8` |
| New default browser submission / reviewer reload | Passed; mock run `92ec477d-0504-4ec7-874c-4750d41909c3`, 9.27 s, 3 mock calls, 2 G4 quotations; engineering-only NEEDS_REVIEW override persisted, machine SUPPORTED unchanged |
| Authentic historical viewer | Original UUID/3 HTTP-200 stages/4,165 tokens/$0.013098 estimate/2 original quotations displayed after correction; no dispatch |
| Responsive inspection | At 390-pixel viewport, document scroll width 375; no horizontal overflow; override reset |
| Production Docker builds | Backend and Next.js optimized build passed; normal mock-only startup/health and frontend available |
| Docker operational smoke | PostgreSQL 17.10, pgvector 0.8.2, migration 0004, 347/347/375 source/vector/chunks, real CPU cache, health/frontend passed |
| Static/contracts/source | Ruff lint/format, deterministic snapshot/OpenAPI, ESLint/TypeScript and quote/workspace/historical render checks passed; final rechecks pass |
| Backup restoration | Actual 1,986,718-byte dump restored in new network-disabled tmpfs PG container; seven frozen plus four historical full-row hashes matched baseline; container removed without volume deletion |
| Comprehensive final regression | **786 passed, zero skips, 2,262.53 s (37:42)**; both PostgreSQL and cached-model opt-ins enabled |

The clean final regression used **both** `--run-db --run-model`; external sockets are
blocked by pytest. Fake HTTPS tests exercise success, two/five atoms, insufficiency,
one reformulation, 429, timeout, invalid output, missing usage, budget exhaustion,
interruption/single-use guards, reviewer history and sequential batch read-back.
No scripted response is represented as genuine model accuracy or human annotation.

Reproduce the comprehensive command from `backend/`:

```powershell
.venv\Scripts\python.exe -m pytest --run-db --run-model -ra
```

Private evidence paths: `artifacts/final-mvp-full-tests.log`,
`artifacts/final-mvp-proxy-result.json`, `artifacts/final-mvp-backup-restore.json`,
`artifacts/final-mvp-before.json`. These are ignored; credentials/model weights/
private journals/backups are not committed.

## Measured serialized context and financial planning

The actual production-wire offline Article 11 proxy run measured:

| Stage | UTF-8 wire bytes | Input byte/framing allocation | Ordinary-token proxy including framing |
|---|---:|---:|---:|
| Decomposition | 1,148 | 1,660 | 778 |
| Evidence selection | 14,512 | 15,024 | 3,220 |
| Assessment | 2,361 | 2,873 | 1,081 |

The proxy uses pinned ordinary `o200k`, **not a confirmed GPT-6 tokenizer**. These
are estimates/bounds; the fake responder's synthetic 100/40 usage is not real API
usage. With 1,024 completion tokens per stage, the measured serialized-bound
reserve totals **$0.128505** (19,557 input units at $5/M + 3,072 output at $10/M).
The standard proxy estimate with all output caps is **$0.040878**; it is not a
promise. Future selected quotations/decomposition can change context sizes.

Current stage ceilings are 4,096 decomposition/reformulation, 24,064 selection,
7,168 assessment, 1,024 output including reasoning. A three-stage **all-ceiling**
theoretical reserve is $0.20736; therefore a $0.20 smoke is admitted dynamically
and may stop safely rather than guaranteeing completion. Sequential settlement
uses known actual usage before reserving the next request, instead of charging
all worst cases up front. The accepted historical run's $0.013098 standard cost
is one observation; it is not a twenty-case estimate or a verified current balance.

At the owner-reported 1,000,000 TPM / 5,000 RPM / 1,350,000 TPD, a normal maximum
five-atom/reformulation envelope is 363,520 allocation units, below 90% of shared
TPM. The new policy's 65-second rolling window replaces fixed response gaps only
when freshly confirmed limits/headroom fit; numeric provider headers can further
restrict. Separate limits not shown are recorded as such, not inferred unlimited.
Fresh account/credit/day headroom remains a live gate.

## Preserved state and human handoff

Baseline: 1 document, 347 sections, 124 resolved (12 audited/112 unreviewed),
57 diagnostics, 1 embedding profile, 347 vectors, 375 chunks; migration 0004.
It also records 599 original runs, 556 atomic results, 710 evidence spans and
53 reviewer decisions. New offline engineering tests append clearly identified
records; all baseline row hashes must remain unchanged. File inventory protects
380 existing source/evaluation/private-history/assets files. Post-test comparison passed: all seven frozen tables, every original historical row,
and all 380 protected files match. Two regenerated **fake** fixture reports were
retained separately under `artifacts/final-mvp-regenerated/`, then their prior
versions were restored from the pre-test archive. No actual live record/allocation
was changed. Current counts after append-only engineering tests: 704 runs /
667 atomic results / 795 evidence spans / 89 reviewer decisions. Credential scan
found zero matching signatures/local API-key values across 306 intended project
files; the final staged integration scan covered 41 files with zero findings. The
documentation/handoff staged scan covered 24 files with zero findings.

The original candidates/blank review-v2 forms remain unchanged. The separately
versioned `evaluation/proposals/candidates-mh-v2.proposed.json` preserves IDs/buckets
but proposes stronger CV-11–15 wording, with **no** adopted gold or owner approval.
See [three-person handoff](final-annotation-actions.md). Forty independent judgments,
twenty adjudications, genuine linked-evidence necessity and a new freeze are human
tasks. They are never completed by fabricated names/declarations or model labels.

## Failures found and corrected

- Initial new API test exposed a list/map mismatch in lossless source packing;
  corrected to stable-ID mapping. Normal reformulation bypasses only the old
  diagnostic packer's intentional reformulation prohibition, using unchanged G5
  production instructions and schema.
- Benchmark stopped-session read-back exposed a fake/live label ordering issue;
  transport identity is now retained even when admission is blocked.
- The new hosted response's omitted mock metadata initially broke the older
  `ScopedResponse` string field in the historical viewer. Restrict omission to
  normal `RunResponse`, preserving the older excluded string contract. Historical
  data never changed. Browser and eleven targeted tests confirm the correction.
  The preliminary comprehensive attempt was interrupted, not reported as passed.
- The frontend smoke assertion still required the old mock-only page heading;
  updated to the mode-aware heading plus an explicit default-mock mode check.
- A final frontend build caught an overly narrow result-card prop type after adding
  the explicit hosted explanation label. The prop now includes optional assessment
  mode; TypeScript, renderer checks and the optimized Docker build pass. This was
  a frontend-only correction; the 786-test backend source remains unchanged.
- A test-only Node module loader recursively resolved its own import; pre-resolve
  that path before installing hooks. The actual proxy chain then passed.

## Remaining gates and proposed separate authorization

No new live web execution has occurred. Proposed next smoke: exact single-obligation
Article 11 development claim, one new session/run, **≤6 requests, ≤$0.20**, 60,000
aggregate token allocation, stage ceilings above, 1,024 completion each, low reasoning,
zero HTTP retries/fallback, concurrency one, 45/300-second deadlines and rolling
rate admission. Normal graph decomposition is not forced to one atom. Required
context/usage/budget failure stops; no replacement run is automatic.

The prepared manifest still requires fresh account confirmation and separate
owner approval of its UUID and digest, flags explicitly enabled, and the claim
submitted once through the web UI. This report is **not** an execution grant.
Then propose a human-frozen representative three-case batch capped at $1.00 /
≤$0.30 per case / ≤78 requests / 200,000 aggregate units. A conditional initial
overall $3.20 envelope requires fresh confirmed credit and staged review; it does
not guarantee twenty completions or authorize spending now.

Final tasks: owner revision decision; genuine human review/freeze; separate paid
smoke/batch approval and measured twenty-case scoring; teammate setup/rehearsal;
final measured report/slides/actual recording and release/tag. Current demo remains
available independently. No final G0–G9 completion or benchmark accuracy is claimed.


## Final local checkpoint and prepared owner handoff

Integration implementation is committed locally as
`ee5a3f1ac40eb94b992272eedcb866981d9e8cde`. Documentation/human handoff follows in
a separate local commit. Unrelated README prefix/tmp work remains unstaged; no push.
The final frontend-only type correction was rebuilt successfully and operational
smoke passed. The actual proxy repeat passed all three fake stages with saved review.

Owner selected fresh proposed-v2 blind forms for review, not adoption. Generated
all three null-judgment forms; exact template checks pass and incomplete human
freeze is rejected. Two separate minimal ZIPs contain only their own form and
neutral source material, and both list 347 sections in Python standard-library-only
checks. Original candidates/packets/forms remain unchanged. Forty judgments and
twenty adjudications remain outstanding.

A new **unapproved** one-run web smoke manifest is prepared at session
`19df691d-8b64-4b87-b664-b4da6e0f1806`, digest
`829b299aff94c963db68fedd6606065234f477bbeb5cb4b8f7d23fdffc2bec76`.
It has zero slots/committed cost and no owner approval or worker admission. The
local key is configured (boolean only), but main inference stays mock/live=false.
See `openai-web-smoke-preparation.md` for exact financial/configuration bounds and
separate authorization text. No live benchmark allocation is prepared from unfrozen
human gold. No paid API call occurred during this sprint.
