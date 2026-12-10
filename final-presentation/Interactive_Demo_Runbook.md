# ClaimVeritas interactive demonstration

Use this at slide 9. Allow 3–4 minutes in addition to the approximately 9-minute main presentation. This is authentic recorded OpenAI inference, not a new live API call.

## Before the evaluator arrives

With Docker Desktop running, open PowerShell in the project root:

~~~powershell
docker compose config --quiet
docker compose up -d --no-build --pull never
docker compose ps
~~~

These commands use this PC's existing built images and persisted database. They do not bootstrap a fresh computer. Follow the committed setup instructions for a fresh machine.

Open http://localhost:3000/showcase#demo. Choose **Focus view**, select **CV-01 / Direct support**, and leave **Evidence & findings** visible. Check http://localhost:8000/api/v1/health if database read-back will be demonstrated. Keep hosted mode disabled.

Open the PowerPoint beforehand. Press F5 to start the 14-slide main sequence; the nine optional viva slides are hidden from the ordinary slide show. The PDF backup includes all 23 slides. Alt+Tab switches to the prepared browser; return to slide 10 after the demo.

## Guided sequence

1. **Claim and verdict — 30 seconds.** Show CV-01, the SUPPORTED badge, model provenance, recorded runtime and separate source-span integrity status. Say: “This is an actual saved OpenAI execution. Playback does not call the model.”
2. **Citation — 45 seconds.** Read the actual Article 12 quotation. Expand **Inspect original source** and citation provenance. Point to its original source highlight, stable ID, edition, official link and Unicode offsets. Explain that a verified quotation establishes source fidelity, not legal correctness.
3. **Agent steps — 30 seconds.** Use **Guided investigation**, then next/previous or play/pause. Recorded events reveal the decomposition, retrieval, selection, citation checks and assessment. They are replayed artifacts, not current tool execution.
4. **Audited reference — 45 seconds.** Select **CV-12 / Audited reference** and evidence E2 / Annex IV. Show **Retrieval & references**. The saved path is Article 11 → Article 11(1) containment → Annex IV audited reference. This does not establish strict multi-hop success; the measured result remains 0/5.
5. **Honest uncertainty — 30 seconds.** Select CV-17 for INSUFFICIENT_EVIDENCE with no accepted quote, or CV-13 for NEEDS_REVIEW. Do not describe an empty evidence panel as a successful proof.
6. **Independent read-back — optional 30 seconds.** Click **Open Full Result** to show the persisted run and reviewer controls. Do not modify benchmark reviewer history. Rehearse reviewer edits only on a fresh clearly labelled mock run.

The citation laboratory is an optional exact-substring browser illustration. It is explicitly separate from the production Python G4 verifier.

## Saved authentic runs

| Scenario | Saved run UUID |
|---|---|
| CV-01 / SUPPORTED | 1c35b0b6-bcf2-4d99-a113-b470c363dd10 |
| CV-07 / CONTRADICTED | d2dda76c-4791-431d-bded-2b23942ce78f |
| CV-12 / audited reference | 5f5b3dac-9e47-479d-a839-139c80cf8b5e |
| CV-13 / NEEDS_REVIEW | fb16a33e-54b2-4562-93c1-593868d7a7a3 |
| CV-17 / INSUFFICIENT_EVIDENCE | 9259bf8c-adeb-402c-8634-ba8937be02cb |

Database read-back URL: http://localhost:3000/?run=UUID, replacing UUID with the chosen identifier. The original Article 11 viewer remains at http://localhost:3000/presentation.

## Backup and shutdown

The showcase archive needs the local frontend server, but not internet or new model calls. Full Result and reviewer controls require the backend/database. Official EUR-Lex links require internet; use the stored source context if offline. If browser fullscreen is unavailable, use Focus view and the browser's normal fullscreen control.

If the application cannot be reached, use slides 8–9, the bundled authentic captures in assets/, and the PDF. Do not improvise a live paid request.

After presenting:

~~~powershell
docker compose stop frontend backend db
~~~

Do not delete volumes or reuse consumed grants. See ../docs/investigation-demo.md and ../docs/showcase-handoff.md for the extended procedure.
