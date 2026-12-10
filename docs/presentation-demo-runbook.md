# Current measured demonstration

Open [the measured slides](../evaluation/results/admission-v3/presentation.html) and [case outcomes](../evaluation/results/admission-v3/report.html). 20/20 saved, 20 valid completions, 0 failed and 0 unexecuted. Each saved case UUID is in case-status.csv. In mock mode, open http://127.0.0.1:3000/?run=<UUID> to inspect a saved real result without new inference. Explain the AI-only reference methodology and failures.

## Measured four-verdict demonstration

Open these saved actual OpenAI results after normal mock-mode startup:

- SUPPORTED, CV-01 — http://127.0.0.1:3000/?run=1c35b0b6-bcf2-4d99-a113-b470c363dd10
- CONTRADICTED, CV-07 — http://127.0.0.1:3000/?run=d2dda76c-4791-431d-bded-2b23942ce78f
- INSUFFICIENT_EVIDENCE, CV-17 — http://127.0.0.1:3000/?run=9259bf8c-adeb-402c-8634-ba8937be02cb
- NEEDS_REVIEW, CV-13 — http://127.0.0.1:3000/?run=fb16a33e-54b2-4562-93c1-593868d7a7a3

Show the current mock-mode label separately from the saved result's hosted model
provenance. Opening these URLs issues no provider request. Show a source quotation,
offsets and edition, then explain one reference disagreement using the score report.
Rehearse reviewer edits on a fresh, clearly labelled mock run so benchmark records
retain their measured state. Record and play back the actual video before marking
the recording task complete.

## Earlier demonstration routes

# ClaimVeritas demonstration runbook

**Recovery cohort.** Nine verdicts, one failed case and ten unexecuted. The scopes are closed. Use the [measured recovery results](../evaluation/results/recovery-v2/README.md) and [local presentation](../evaluation/results/recovery-v2/presentation.html) for delivery. Full G8 evaluation remains incomplete.

**Earlier pilot, 5 December 2026:** the owner authorized all three exact manifests
and supplied fresh account confirmation. Execution stopped safely in batch 1:
CV-01 completed; CV-07 failed decomposition input-offset validation. Eighteen cases
were not executed. Four HTTP-200 calls used 2,281 tokens ($0.007986 standard
estimate; $0.013545 conservative settlement). All scopes are closed/nonresumable,
mock mode is restored and no further paid request is authorized. See
`g8-real-benchmark-partial.md` and `evaluation/results/exploratory-v1-partial/`.
Prepared-manifest approval instructions below are historical: do NOT rerun them
for these stopped allocations. Full G8 evaluation remains incomplete.

**Current selected method, 4 December 2026:** exploratory AI-only references are
adopted/frozen with explicit non-human-validated provenance. Original human methods
and their unmet criteria remain historical, not falsely fulfilled. No more READ
attestations or human annotation cycle is required for this selected exploratory
benchmark. Three exact unapproved manifests and current commands are in
`docs/g8-exploratory-execution.md` (from docs: `g8-exploratory-execution.md`).
Paid execution/results are still pending. Earlier human-freeze or draft-manifest
instructions below are preserved checkpoint context, superseded for this study.

Presentation mode: **no new hosted inference, no API credits required**. Show the
authentic saved OpenAI run separately from current, explicitly mocked submissions.
The screenshots/JSON backup are historical evidence, never a live simulation.

## Prerequisites

Use the current verified integration branch (the earlier presentation branch remains preserved) on the existing Windows laptop, Docker Desktop
running with Linux containers/WSL 2, the existing `claimveritas` named database volume,
and the pinned `data/` and `.cache/fastembed/` files. The backend Python environment
and Node 24/npm are needed for host-side checks. Do not download model weights on stage.
Ports 3000/8000/5432 bind to **127.0.0.1**, not a public interface. No OpenAI/Groq key
is needed by Compose; hosted inference is hard-disabled there. Keep `.env` private.

The accepted run must already exist in this database. Migrating/ingesting a clean
database does **not** recreate historical model results. Missing history is a reason
to use the labelled backup, not to fabricate or replay a paid execution.

## Start and verify — PowerShell

From `C:\Projects\ClaimVeritas`:

```powershell
Set-Location 'C:\Projects\ClaimVeritas'
docker desktop start
docker info --format '{{.ServerVersion}}'
docker compose config --quiet
# Normal setup/rebuild, tested on this branch; allow time before presentation day:
docker compose up -d --build

# On presentation day, use the already built images without registry access:
docker compose up -d --no-build --pull never
docker compose ps
Invoke-RestMethod http://127.0.0.1:8000/api/v1/health
Invoke-RestMethod http://127.0.0.1:8000/api/v1/ready
.\backend\.venv\Scripts\python.exe scripts/docker_smoke.py
```

Expected: DB/backend healthy, frontend running, migration service exits 0 after
`alembic upgrade head`. Health returns `status=ok, stage=G0` (the historical stage
label is liveness, not a claim the app stops at G0). Readiness reports offline mode
and provider calls disabled. Smoke checks DB/pgvector, migration, pinned corpus,
CPU cache, API and frontend; it performs no inference or provider request.

Verified migration: `0004_workflow_runs`; pgvector 0.8.2; 347 source sections,
347 section vectors, 375 chunks, 384 dimensions. **Never run `down -v`, prune volumes,
reseed, recompute embeddings or remove persistent data to fix a presentation issue.**

## Two-minute authentic historical demonstration

1. Open **http://127.0.0.1:3000/presentation**. It loads the original UUID
   `a93313c1-0a16-48d2-ab8a-f2850d89b7a6` from PostgreSQL through a SELECT-only reader.
   Read the “Authentic historical live inference · read-only” notice aloud.
2. Show three HTTP 200 stages and actual usage: 3,569 input / 596 output / 4,165 total;
   333 reasoning tokens are included in output, not added again. Standard estimated
   cost $0.013098, total 167.211 s including deliberate pacing; API time 24.578 s.
3. Show the original user claim and SUPPORTED result, qualitative confidence
   `adequate`, review not requested. This is one recorded outcome, not measured accuracy.
4. Scroll through **both complete original quotations**. Open Citation details:
   Article 11 offsets `[146,1330)` supports; `[1352,1748)` context. Returned text,
   Python code-point offsets, source edition and official link remain distinct from
   the model explanation. Links may need internet; stored quotations do not.
5. Expand Initial retrieval and audited reference paths. Article 11 was ranked first;
   audited paths reached Annex IV, Annex I and Article 9 at two reference hops.
   These are retrieved context, not additional cited support or proof of multi-hop accuracy.
6. Expand the saved trace if asked. No review controls are supplied for this record.
   Opening or refreshing the page sends **zero model requests**.

API alternative if the frontend fails:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/v1/presentation/art11 |
  Select-Object kind,input_tokens,output_tokens,total_tokens,reasoning_tokens,standard_estimated_micro_usd
```

The normal saved-run reader now also understands hosted identity. For the preserved
demonstration, use the fixed historical presentation route. That route is
GET-only, fixes the accepted UUID, validates provider identity/usage, reruns G4 and
checks retrieved paths against the unchanged allowlist. It cannot submit a claim.

## Offline interactive demonstration and review

Open **http://127.0.0.1:3000/**. State: “The models here are scripted mocks;
retrieval, audited traversal, G4 and persistence use the actual local corpus.”

1. Verify whitespace cannot be submitted. Enter
   `Technical documentation must be prepared before market placement.`
2. Choose **Controlled support**, click Check claim and show the loading state.
   The tested rehearsal completed in 10.89 s; hardware/load may vary.
3. Show the explicit mock label, returned quotations, saved UUID and trace.
4. On this **new mock record only**, expand Local reviewer decision. Choose
   NEEDS_REVIEW, enter `Presentation rehearsal only; not independent human gold.`
   and save once. Original suggestion stays SUPPORTED; review/history append separately.
5. Refresh the saved URL and reopen the review panel to show persistence. Do not
   edit the historical OpenAI result or pre-existing team reviews.

Already tested rehearsal:
http://127.0.0.1:3000/?run=890fb8de-2982-4366-a99a-7995edfc5978
It has one clearly labelled engineering review, not a human benchmark annotation.
Other scenarios illustrate contradiction, uncertainty, referenced context and one
reformulation; do not describe their scripted verdicts as real-model evaluation.

## Backup / recovery decision table

| Problem | Safe response |
|---|---|
| Docker Engine unavailable | Start Docker Desktop manually, select the existing Linux engine and rerun `docker info`. Do not reinstall/reset on stage. If not ready promptly, show the committed screenshots and exported JSON. |
| DB connection/readiness failure | Check `docker compose ps`; start cached services. Inspect logs locally without projecting credentials. Confirm the correct existing volume; never delete/reseed it. |
| Historical run missing | Use `docs/presentation-assets/accepted-art11.json` and screenshots as a **labelled historical export**. Do not recreate a fake DB row. |
| Cache/source mismatch | Run `scripts/ingest.py --check` and `scripts/corpus_db.py check`; restore only known pinned files from a trusted backup, not a different edition/model. Use static evidence meanwhile. |
| Frontend unavailable | Check `docker compose ps`, then the direct read-only API above. Use screenshots if rendering still fails; do not show raw `.env` or full server logs. |
| Internet/OpenAI unavailable or slow | No impact on this demo: historical and offline modes send no hosted request. Never attempt a fresh inference as an improvised fallback. |
| Current submission times out | Use its displayed saved UUID to check progress; do not resubmit repeatedly. Use the tested rehearsal URL or screenshots. |

Actual backups: `docs/presentation-assets/` contains screenshots, exact quotation
text and an authentic read-only JSON export. Ignored local
`artifacts/presentation-backup/postgres-20261202.dump` is a 1,986,718-byte pg_dump
archive; its inventory was checked, **restoration was not tested**. Its manifest
records SHA-256. Keep the dump private/local. Do not restore over the working DB;
any restore rehearsal must use a separately approved isolated target and retain
the existing volume. Historical trial authorizations remain in ignored artifacts;
they are consumed and must never be reused.

## Stop safely

```powershell
docker compose stop frontend backend db
# Resume from cached images, preserving the named volume:
docker compose up -d --no-build --pull never
```

Both commands were tested. After restart, rerun readiness/smoke and reload the
saved pages. Leave time for cold CPU/model startup. Final project-machine and
projector rehearsal remains a human task; see the presentation checklist.


## Current reproducible presentation route

1. Start cached local services following README; do not delete volumes or enable live mode.
2. Open the normal saved real web run at
   `http://127.0.0.1:3000/?run=844229a8-a284-49f2-a5c0-1eff9e1ff0f8`.
   State that it is an actual saved OpenAI result, not a new paid request.
3. Show provenance, verified quotation, offsets and saved reload. The older
   `/presentation` result remains an independent authentic backup.
4. Label a switch to offline mode before submitting a new mock demonstration.
5. Open the recovery slides, then the 20-row results table. Show nine predictions, one failed attempt and ten unexecuted cases. Explain the AI reference provenance and CV-17 selection ceiling.
6. Use the recording/playback checklist in g9-release-handoff.md; do not mark a
   recording complete without actually saving and watching it. No new paid viva call.


## Historical pilot demonstration (no new model calls)

- Completed CV-01: `http://127.0.0.1:3000/?run=7dee9b8b-3fa7-47c6-b132-a37bbc677739`.
  Show SUPPORTED, genuine OpenAI provenance, exact Article 12 quote [137,311),
  saved reload and the distinction between current mock mode and historical hosted result.
- Failed CV-07: `http://127.0.0.1:3000/?run=7e3715e6-2eda-483e-b854-9ccd390e2510`.
  Explain schema-valid HTTP 200 can still fail deterministic input span/coverage;
  safe review/failure is not an assessed legal verdict. Do not attempt rerun.
- Open evaluation/results/exploratory-v1-partial/report.html for actual marked
  diagnostics. State 2 attempted/1 valid/1 failed/18 not executed and no full benchmark claim.
- Keep the older authentic `/presentation` and static backup as fallback. Recording
  must be saved/played back by an actual operator; none is fabricated here.
