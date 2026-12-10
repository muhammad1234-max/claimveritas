# Current measured recording checklist

20/20 saved, 20 valid completions, 0 failed and 0 unexecuted. Show [the measured slides](../evaluation/results/admission-v3/presentation.html), source integrity, one correct result and an observed error/review case. Label the AI reference provenance. Save and play back the actual recording, then record filename, duration and checksum. Recording remains a human task.

## Earlier checklists

# Current recording handoff

10/20 saved, 9 valid completions, 1 failed and 10 unexecuted. [Case results, confusion matrix and figures](../evaluation/results/recovery-v2/README.md)

Record and play back the 3–5-minute demonstration, capture independent-machine startup evidence or disclose its absence, then complete team/supervisor review and final submission. Release tagging and publishing require the owner’s decision.

## Earlier checkpoint checklists

Current priority: complete the actual MVP; no date-based scheduling applies.

**Current completion status, 4 December 2026:** the general bounded benchmark
runner and normal hosted web validation are implemented/verified. Forty actual
AI judgments are consolidated; owner source validation/adoption/freeze and paid
benchmark execution remain pending. Final recording and release sign-off remain
human delivery tasks. Earlier unfinished-runner/human-staffing notes below are
historical. See `g9-release-handoff.md` and `g8-v3-consolidation.md`.

The earlier dated preparation below is historical evidence. Remaining team tasks
are sequential handoff items, not deadlines. See final-requirements-audit.md.

# Demonstration and submission handoff checklist

Owner-authorized priority change on **2 December 2026**: working demonstration,
truthful evidence and presentation content take priority. G8 gold annotation and
paid evaluation remain incomplete, preserved and separately gated. A presentation
can be ready without claiming the whole original G8/G9 finish line is complete.

## engineering preparation

- [x] Branch from accepted `ae9610e`; preserve earlier engineering/audit history and README/tmp work.
- [x] Rebuild/start existing Compose services; confirm pgvector/migration/source/cache and health/readiness.
- [x] Show the authentic saved OpenAI result through a narrow read-only UI/API; no paid request.
- [x] Observe actual source quotations/paths; compare both displayed quote strings to preserved originals.
- [x] Demonstrate a new explicitly mocked run, append an engineering review and verify reload.
- [x] Test safe stop/start from cached images without deleting volumes.
- [x] Prepare actual screenshots, read-only JSON/quote backups and a checked pg_dump inventory.
- [x] Prepare runbook, content/notes, technical Q&A and evidence ledger.
- [x] Run one default regression, targeted changed-interface checks and frontend/static checks.
- [ ] Owner reviews the presentation checkpoint and assigns speakers.

## team demonstration rehearsal

- [ ] Each presenter can explain historical real inference versus current scripted mock mode.
- [ ] Team independently follows the runbook on the presentation laptop; confirm correct named volume/history.
- [ ] Check browser zoom/projector resolution, readable quotations and expanded paths on the actual display.
- [ ] Open `/presentation`, the rehearsal saved URL and backup files without exposing `.env`, private tabs or logs.
- [ ] Rehearse startup with internet unavailable using cached images/model; no fresh inference.
- [ ] Time the demonstration and choose a fixed fallback threshold (suggest 60 seconds).

## presentation content

- [ ] Transfer the content outline to the team's final slide template; confirm actual presentation time.
- [ ] Render the supplied Mermaid diagram or use it as source for an accurate architecture slide.
- [ ] Put the exact 4,165 tokens / $0.013098 / 167.211 s result on the slide with historical/pacing caveats.
- [ ] Include evaluation targets as **unmeasured targets**; state missing human gold and multi-hop concerns.
- [ ] Check every limitation/Q&A answer against the implemented modes.
- [ ] Optional only: discuss a qualified small pilot. No provider execution without separate approval,
  and no assumption that the original $5 credit balance remains available.

## backup and final rehearsal

- [ ] Run the technical demo end to end and answer the Q&A without notes where possible.
- [ ] Keep images/cache, committed presentation assets and the private database backup accessible locally.
- [ ] Copy only appropriate presentation assets to a team-controlled backup location; never copy keys into slides/Git.
- [ ] Open the backup JPEG/JSON/text files with installed viewers to confirm playback/readability.
- [ ] Record and play back a short demo if an existing recorder is available; no recording exists yet.
- [ ] Freeze the chosen demo branch/checkpoint; avoid optional upgrades/rebuilds immediately before presenting.

### Exact recording checklist (recording not created by Codex)

Use an already installed recorder and local output file; do not start a streaming
or upload service. Close private tabs and ensure notifications/credentials are not
visible. Confirm the recording includes system/browser content but no private audio.

1. 0:00–0:15 — show the historical page and state it is a real **saved** OpenAI execution.
2. 0:15–0:45 — show the actual stage/token/cost table and SUPPORTED result.
3. 0:45–1:20 — show both full verified paragraphs, offsets/source edition and audited paths.
4. 1:20–1:35 — announce the switch to explicit offline mocks; open the main workspace.
5. 1:35–2:10 — submit the documented mock example, capture loading and real source quotations.
6. 2:10–2:40 — add a clearly labelled rehearsal review on a new mock run, reload, show original suggestion/history.
7. 2:40–3:00 — state limitations: no completed benchmark, no legal certification, no new hosted request.
8. Stop the recorder, save locally, play the whole file once, check readable text/audio and duration,
   then record its actual filename/size here. Do not mark the recording complete before playback.

## presentation

- [ ] Start cached services well before the slot; run readiness/smoke and open both demo pages.
- [ ] Keep screenshots and historical export ready in a local viewer.
- [ ] Do not project credentials, raw errors, personal browser tabs or unrelated tmp material.
- [ ] If Docker/UI fails, switch to the labelled static backup; do not reset the DB or improvise a paid call.
- [ ] Present one real-provider success as engineering evidence; do not claim benchmark accuracy.

Remaining presentation-critical **human** items: speaker/slide preparation, timing,
projector verification, independent runbook rehearsal and optional recording.
Remaining project items: human gold, multi-hop qualification, general bounded
benchmark runner and authorized evaluation. These remain explicitly unfinished.
