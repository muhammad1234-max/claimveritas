# Current delivery handoff

Final presentation and GitHub release preparation: see [release verification](release-verification.md), [editable PowerPoint](../final-presentation/ClaimVeritas_Final_Presentation.pptx), [PDF backup](../final-presentation/ClaimVeritas_Final_Presentation.pdf) and [demo runbook](../final-presentation/Interactive_Demo_Runbook.md). The owner has authorized the release branch and pull request; historical publication gates below describe earlier checkpoints. No new model calls are authorized.

20/20 saved, 20 valid completions, 0 failed and 0 unexecuted. [Actual results](../evaluation/results/admission-v3/README.md) · [Slides](../evaluation/results/admission-v3/presentation.html)

Record and play back the demonstration, document independent-machine startup or its absence, then complete owner/supervisor submission review. Release tagging and publishing require owner approval.

## Current completion status after admission-v3

All twenty scheduled cases completed, were saved and passed independent read-back.
The benchmark produced 75% agreement with AI references, 100% retrieval case
hit@5, 40% insufficient-evidence recall, 100% quotation integrity and 100% tool
success. Strict multi-hop necessary-evidence coverage was 0/5. The insufficient
recall target remains unmet. Original independent-human annotation requirements
remain unmet under the owner-selected exploratory amendment.

The application, general runner, fixed scorer, reports, figures and local
presentation are delivered. Scoring from exported case archives reproduced
the measured metrics and normalized-record digest without inference.
No automatic new paid experiment or engineering cycle is authorized.

Remaining manual submission work is recording/playback, independent-machine
startup evidence or explicit disclosure, and owner/supervisor review of the
methodology, target shortfall and final submission. A release tag or GitHub push
requires the owner's decision.

## Current submission checklist

- [x] All twenty cases attempted, scored and archived from one implementation.
- [x] Targets, five reference disagreements and multi-hop limitations disclosed.
- [x] Thirty source quotations independently verified against PostgreSQL.
- [x] All sixty-four provider requests and spending reconciled.
- [x] Read-only scoring reproduced from exported case archives.
- [x] Measured report, figures, eight-slide local presentation and real UI capture prepared.
- [x] Private post-benchmark backup created and archive listing checked.
- [ ] Restore the new archive in a separate safe environment if claiming that archive tested.
- [ ] Record/play back the 3–5 minute demonstration and note its file/checksum.
- [ ] Capture independent-machine reproduction evidence or disclose its absence.
- [ ] Obtain supervisor/owner acceptance of exploratory methodology and target shortfall.
- [ ] Complete final submission and any separately approved release publication.

## Historical handoffs

# Final delivery after recovery evaluation

10/20 saved, 9 valid completions, 1 failed and 10 unexecuted. [Case results, confusion matrix and figures](../evaluation/results/recovery-v2/README.md)

Record and play back the 3–5-minute demonstration, capture independent-machine startup evidence or disclose its absence, then complete team/supervisor review and final submission. Release tagging and publishing require the owner’s decision.

## Demonstrate the saved recovery results

Open [the six local slides](../evaluation/results/recovery-v2/presentation.html) and [the case table and charts](../evaluation/results/recovery-v2/report.html). With the local frontend running in mock mode, open these saved hosted runs:

- [CV-07 · CONTRADICTED](http://127.0.0.1:3000/?run=2759a995-544f-4f03-b614-fbff15c013f8)
- [CV-11 · SUPPORTED](http://127.0.0.1:3000/?run=a004010a-5647-4611-80cb-7fbbc5e1a504)
- [CV-17 · selection admission failure](http://127.0.0.1:3000/?run=aad7dbfa-b8f0-4bea-a51e-42ae32a58f37)

## Historical pilot and setup checklist

# G9 final delivery handoff — verified engineering, pending evaluation

**Actual outcome, 5 December 2026:** the owner authorized all three exact manifests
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

4 December 2026. No final release, independent reproduction, recording or evaluation
result is fabricated by this document. The working authentic saved OpenAI demos
remain available. Keep hosted inference disabled during ordinary demonstrations.

## Reproduce the accepted local application

Use `README.md`, `.env.example`, `hosted-application.md`, `database-api.md` and
`architecture.md`; ignore the unrelated owner notebook prefix in the local README.
The committed ClaimVeritas project body remains the setup source. From the project
root, with existing local ignored environment and Docker Desktop running:

```powershell
docker compose config --quiet
docker compose up -d --no-build --pull never
docker compose ps
```

These commands reuse already-built images and the persistent volume. A new machine
must follow README's build, migration, pinned corpus ingestion and local embedding
cache instructions; do not claim that `--no-build` bootstraps a clean machine.
Do not print expanded configuration, delete volumes, restore over current data or
run hosted smoke/benchmark commands without a new explicit allocation approval.

Open `http://localhost:3000` for the clearly labelled default offline workflow,
`http://localhost:3000/presentation` for the authentic saved OpenAI result,
`http://localhost:8000/api/v1/health` for liveness (see readiness routes in
`database-api.md`).
Review history remains append-only; do not edit saved machine verdicts or turn a
demonstration into fabricated evaluation data. Existing static backup assets are
labelled actual historical evidence. See `presentation-demo-runbook.md` for fallback.

## Report and evaluation insertion checklist

`final-report-draft.md` contains objective, architecture, corpus, implementation,
verified engineering results, methodology, safety and limitations. Its pending
results table must be filled **only** from the final frozen references and saved-run
scorer artifacts, after the real benchmark. Include:

- Final branch/commit, corpus/source hash, reference checksum/provenance, actual
  per-case model identities, production prompt/retrieval/policy hashes.
- Counts/denominators and confusion matrix; accuracy, hit@5, macro/micro recall,
  insufficient recall, G4 integrity, tool success and all original targets.
- Necessary multi-hop evidence coverage, per-category results, abstention/review,
  failed/incomplete cases, unknown usage and budget/provider failures.
- Actual input/output/reasoning tokens, known standard/conservative cost estimates,
  outstanding reservations and measured latency; distinguish provider invoice.
- Unfavorable cases and confidence limitations, AI-assisted references, one-owner
  validation, model-family/development exposure, artificial negatives and overlap.

No numeric twenty-case result exists yet. Retain the failed historical experiments
and successful engineering runs as development evidence, not final test cases.

## Demo recording checklist

Use an existing local recorder; no streaming/upload or paid request is needed.

1. Close private tabs/notifications and hide credentials/account dashboards.
2. Show architecture and frozen source scope; state “research MVP, not legal advice”.
3. Show authentic historical OpenAI result and its actual provenance/G4 offsets.
4. Label the switch to offline mode, submit a new mock demonstration and show
   loading, evidence, saved reload and a clearly marked rehearsal reviewer action.
5. If benchmark is genuinely complete, show exact saved metrics and failures;
   otherwise explicitly state it is pending. Never substitute a mock metric table.
6. Save locally, play back the whole recording, confirm legible source/usage and
   audio, and record actual filename, duration and checksum. Recording remains
   uncompleted until that playback check happens.

## Final release and backup checklist

- [x] Architecture/source/API/provider/evaluation/budget/troubleshooting docs exist.
- [x] Original isolated restoration was actually tested; see `backup-restore.md`.
- [x] The newer completed-web-run backup checksum and preservation are documented.
- [ ] The newer backup's restoration is **not** tested; do not conflate the two.
- [x] Owner-selected exploratory AI-only references adopted and frozen; human methods preserved.
- [x] Actual authorized attempt preserved with partial tables/charts and mandatory safety stop.
- [ ] Complete the twenty-case study after an owner-reviewed resolution/new execution decision.
- [x] Insert actual partial results and failure analysis into report/slides without claiming full metrics.
- [ ] Replace incomplete diagnostic coverage with a properly completed, versioned measured study.
- [ ] Independent teammate-machine startup evidence, or disclose unavailable proof.
- [ ] Actual recording/playback, team/supervisor review and final submission.
- [ ] Owner-approved release tag/push, if desired; neither is authorized here.

Keep private database dumps, consumed allocations/journals, raw review submissions,
consolidated lineage and authentic screenshots in a secure local backup. Never
include `.env`, model weights, dumps or credentials in Git/submission archives.
`backup-restore.md` documents restoration into a new isolated database only; no
destructive cleanup is required. The original $100 proposal ceiling and roughly
$5 historical credit are not spending authorization or a current balance.
