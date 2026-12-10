# Single-obligation Article 11 experiment — offline preparation, 2 December 2026

Branch `codex/g8-openai-art11-single-obligation`, based on accepted checkpoint
`92c6bae9f72a3511431bae83461f2dae86ab3661`. Verified scoped implementation commit:
`7f05bf05683b838d4b27c990481d4388baaca1db`. README/tmp are preserved separately.
No live request or owner execution grant has been made. G8 remains partial.

## Immutable allocation awaiting owner approval

- Allocation: `openai-art11-single-obligation-v1`
- UUID: `a93313c1-0a16-48d2-ab8a-f2850d89b7a6`
- Manifest SHA-256:
  `eacffa0b039267b2936dd082ad56e73269bcf8302126a6e6d73460121dbac5fb`
- Ignored directory: `artifacts/openai-workflow/openai-art11-single-obligation-v1/`
- Only three files: immutable manifest, measured preparation evidence and
  `authorization-required.json` with permission_to_dispatch=false. No owner
  approval, consumption, worker claim, request reservation or live result exists.
- Preparation-evidence SHA-256:
  `ca320731c2d558c71c727a3ce9b4776c0a721f5bcdac01ef0b77bb98ed98184a`
- Seven-table/migration fingerprint-record SHA-256:
  `6bec9e6a7ee4b921898feefc0102b2c7ac4786d69e9f31eec0d19863f5ebb303`

Exact input:

> The technical documentation of a high-risk AI system shall be drawn up before that system is placed on the market or put into service.

The manifest binds this literal input, the accepted base checkpoint, verified
implementation commit, relevant code/dependency/source fingerprints, model,
constraints and the freshly measured preparation evidence. Verification checks
commit ancestry and that bound implementation files match that commit. A later
documentation-only commit does not change the bound implementation or digest.
Old compound-claim/Groq allocations and historical results remain untouched.

## Execution path and diagnostics

Reuse the actual scoped CLI → normal G5 decomposition → G3 lexical/semantic/RRF
retrieval → audited reference traversal → OpenAI span selection → G4 original-text
verification → OpenAI assessment → deterministic verdict → PostgreSQL save →
saved-result read-back and citation verification. The runner now submits the
manifest claim instead of the old compound-claim constant. Legacy manifests still
bind their original input. No API, G3/G4 code, normal G5 prompts or production
response schemas were changed.

The hosted request remains `POST https://api.openai.com/v1/responses`,
`gpt-6.1-sol`, low reasoning, strict JSON Schema, local Pydantic validation,
service_tier=default, store=false, stream=false and tools=[]. Local FastEmbed
embeddings remain unchanged. No fallback or global live-inference selector.

The normal prompt still allows 1–5 verbatim atomic claims. No saved diagnostic
output is reused and no instruction forces one claim. This experiment proceeds
only after exactly one unambiguous, offset-valid claim. Invalid provider output,
schema/Pydantic rejection, offset/coverage mismatch, ambiguity and multiple valid
claims retain the precise safe classifications added in `92c6bae`. Only closed
status/category fields, counts and booleans persist; no raw rejected output,
hidden reasoning, exception input values or credentials.

## Fresh sizes, estimates and limits

Measured twice using the exact revised input and real local corpus: inline and
isolated-worker fake HTTPS executions produced identical measurements. The fake
decomposition is a test response to the current normal prompt, not a replay of
the earlier live diagnostic. These measurements are conditional on the fixture's
selected evidence; actual model selection/assessment sizes may differ.

| Stage | Wire bytes | o200k proxy input tokens incl. framing | Byte/framing input bound | Declared input ceiling | Completion cap |
|---|---:|---:|---:|---:|---:|
| Decomposition | 1,148 | 778 | 1,660 | 2,048 | 1,024 |
| Evidence selection | 14,512 | 3,220 | 15,024 | 24,064 | 1,024 |
| Assessment | 2,361 | 1,081 | 2,873 | 7,168 | 1,024 |

Pinned o200k BPE is a **proxy, not a verified GPT-6 tokenizer**. Proxy inputs total
**5,079**; with full completion caps, 8,151 proxy planning tokens. UTF-8 wire bytes
+ 512 are separately labelled conservative allocation units: 19,557 measured input
units, or 22,629 with completion caps. Neither is provider-reported usage. New live
usage is zero because no request was dispatched. Fake fixture usage is not a real
model measurement. Actual output caps include reasoning; available reasoning-token
usage is recorded separately without retaining its content or double counting.

The changed retrieval produces five initial candidates: Article 11, Article
14(3)(a), Article 6(1), Article 11(2) and Article 11(1). Audited traversal reaches
Annex IV and Annex I at one hop and Article 9 at two. Only the existing 12 reviewed
occurrences participate; 112 unreviewed and 57 unresolved remain excluded.

Existing lossless packing merges 8 offered windows to 6 by removing only exact
contained duplicates, preserving coverage hash
`3bf84216e112660b5201dddb5ccbc539749fdc2a9f89038d0a99236c67bf8462`.
No new relevance pruning, quotation truncation or source edit was introduced.
The existing bounded evidence-window policy remains a limitation: preserved
offered coverage does not prove complete legal context. Required context exceeding
the ceiling fails safely rather than being silently removed.

G4 verifies the full official first sentence at Article 11 offsets **[176:339]**
(equivalent paragraph-1 offsets [30:193]), including the second update obligation,
the NBSP and original `up-to date` spelling. It differs from the narrower user
claim. The original quote equals its exact stored slice on save and reload.

## Cost, quota and deadlines

[Official pricing](https://developers.openai.com/api/docs/pricing), checked
2 December: standard short-context input $2/M, output $10/M. The existing ledger
conservatively reserves **$5/M input and $10/M output**, with no cache discounts.

- Declared maxima: 33,280 input units and 3,072 completion tokens;
  **$0.197120**, below the **$0.20** allocation.
- Stage declared reservations: $0.020480 / $0.130560 / $0.046080.
- Fresh measured inputs with full completion caps: **$0.128505** conservative
  reservation. Standard uncached arithmetic at declared ceilings is $0.097280;
  at the proxy estimate plus full outputs it is approximately $0.040878. These
  are planning calculations, not predicted actual charges or receipts.

Maximum **three** requests, zero HTTP retries, concurrency one; no reformulation
only in this experiment. HTTP deadline **45 s**, worker deadline **360 s**, at
least **65 s after each response finishes** before the next dispatch. Three
maximum HTTP periods and two waits consume 265 s, leaving 95 s of worker allowance
for startup/local processing. Admission stops if another wait/request cannot fit.
The parent worker deadline remains enforced; persistence/read-back is separate
local finalization. Timed-out requests are not automatically retried.

Preserved owner-reported configured limits: 1,000,000 TPM, 5,000 RPM and
1,350,000 TPD. Largest declared request including output is 25,088 units; full
experiment is 36,352, below the 90% configured planning allowances. 65-second
response-end spacing is conservative for these configured shared limits. RPD and
separate input/output limits remain not-shown/null, not unlimited.

**Remaining credit and daily quota are not freshly confirmed.** Require owner
confirmation of at least $0.20 credit, 40,392 available daily tokens and four
requests (10% margin), plus current model access, unchanged standard/global
pricing, sufficient relevant limits and no other intentional requests. These are
confirmed minimums, not an exact balance observation. No credential/model/account
API probe is used. Budget warnings are not hard spending caps. Provider 429,
invalid output, missing/inconsistent usage, budget errors and timeout stop dispatch
without refunding the reservation or permitting an automatic replacement run.

## Verification and preservation

- **142 targeted unit/provider/normal-workflow tests passed (71.86 s)**, including
  nine new preparation/immutability/commit-binding cases.
- **30 targeted PostgreSQL integration tests passed (388.31 s)**, including 13 new
  profile cases, an isolated-worker success, exact citations/read-back, multiple
  claims, ambiguity, malformed fields, offsets, provider/rate/usage/timeout errors,
  budget denial, insufficient evidence and nonresumable interruption. Existing
  scoped allocations and prior rejection diagnostics regressions also pass.
- Ruff lint/format (145 Python files), OpenAPI consistency and frozen snapshot
  validation pass. No shared production contracts changed; the accepted clean
  669-test checkpoint is retained, and a new full suite was not needed for this
  scoped runner/profile/CLI preparation.
- All seven frozen table fingerprints and migration match. All 564 protected
  source/artifact/README/tmp files match. All pre-existing 540 runs, 501 atomic
  results, 695 evidence spans and 52 review rows retain their complete row hashes.
  Test records use new UUIDs; persistent volumes and historical data are retained.
- Actual-key scan of the implementation and new local artifacts found no matches;
  main live flag stays false and local OpenAI key is configured (boolean only).

The first targeted integration run had four incorrect test assertions about
run-level status: late failures follow existing per-claim NEEDS_REVIEW routing,
while decomposition failure aborts the run. Corrected tests, not G5 behavior;
the final clean run above passes. A run labelled completed with NEEDS_REVIEW after
only two model calls is **not** a successful three-stage experiment. Check all
three validated stages, assessment, G4 evidence and read-back before declaring
success. Scripted fixture SUPPORTED outcomes establish wiring, not model accuracy.

## Separate owner approval and future execution

Read-only manifest verification now:

```powershell
.\backend\.venv\Scripts\python.exe scripts/openai_workflow_trial.py --single-obligation
```

The only current blockers are separate exact-manifest execution approval and
fresh credit/daily-headroom confirmation. After reviewing, the owner can state:

> I freshly confirm sufficient credit, daily quota, model access, unchanged
> standard pricing and relevant limits, with no other intentional account
> requests. I authorize exactly one execution of allocation
> openai-art11-single-obligation-v1, UUID a93313c1-0a16-48d2-ab8a-f2850d89b7a6,
> SHA-256 eacffa0b039267b2936dd082ad56e73269bcf8302126a6e6d73460121dbac5fb,
> maximum three requests/$0.20, with the recorded safeguards and no retries.

Only after that separate approval: revalidate exact bindings, ignored credentials,
main-app gate, source/database fingerprints and available headroom; record a fresh
digest-bound owner grant, then invoke **once**:

```powershell
.\backend\.venv\Scripts\python.exe scripts/openai_workflow_trial.py --single-obligation --execute-approved
```

The command does not create its own grant. Authorization is consumed durably
before admission/worker startup, and each dispatch is separately reserved before
network access. Interruptions remain nonresumable. Read-only recovery afterward:

```powershell
.\backend\.venv\Scripts\python.exe scripts/openai_workflow_trial.py --single-obligation --read
```

No execution command or live grant was used during preparation. Stop for owner
review; no benchmark, push, CI change, paid upgrade or G9 work.
