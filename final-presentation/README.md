# ClaimVeritas final university presentation

Presentation-only delivery for FAST-NUCES Karachi, Agentic AI. Prepared from showcase checkpoint bf0fcc0 on codex/project-showcase. The evaluated application checkpoint remains 62e64cf. No application, prompt, retrieval, scoring, source or benchmark data is changed.

## Open these files

- **ClaimVeritas_Final_Presentation.pptx** — editable 16:9 PowerPoint: 14 main slides and 9 hidden optional viva slides.
- **ClaimVeritas_Final_Presentation.pdf** — 23-page visual backup, including the appendix. It is a rendered-slide PDF, not an editable/searchable substitute for the PPTX.
- **Presenter_Script.md** — conversational script by slide; the same cues and citations are embedded in the PowerPoint notes.
- **Speaking_Division.md** — proposed division among the documented team members, plus a single-presenter version.
- **Interactive_Demo_Runbook.md** — recorded demonstration, startup/shutdown, exact run IDs and backup procedure.
- **Contact_Sheet.jpg** and **previews/slide-01.png … slide-23.png** — deck overview and individual slide renders.
- **Verification.md** — actual checks and any native-application compatibility limitation.

Allow approximately **9 min 25 s** for the main presentation, plus 3–4 minutes for the interactive recorded demo and separate time for questions. Instructor details were not found in the project sources, so no instructor name is invented.

Use http://localhost:3000/showcase#demo at slide 9. The deck and PDF are portable; all screenshots and chart data are embedded. Only the local showcase link needs the app running. Official-source links need internet. Arial is the deck's standard font; PowerPoint can substitute it on systems without Arial. No external font files are redistributed.

## Evidence and editable structure

Native PowerPoint text, master/layout placeholders, diagrams/connectors, six tables and the benchmark-progression chart remain editable. Application screenshots are genuine embedded raster captures; their pixels are not individual editable UI controls. The chart's embedded workbook contains the unchanged 1/9/20 completed-verdict counts and a source note.

facts.json is a read-only presentation extract from the measured summary and authentic saved runs. sources.json maps every slide to the repository evidence. The screenshot asset manifest records hashes. Crops only remove surrounding screenshot area; they do not invent or alter interface content.

The measured 75% is agreement with **AI-annotated exploratory references without human validation**. Reviewer lineage is reported GPT-6.2 for track A, Gemini for 17 track-B cases and Claude for three revisions. The deck preserves 40% insufficient-evidence recall and 0/5 strict multi-hop coverage. Prior benchmark attempts are displayed as separate versions, never pooled.

## Rebuild if needed

The authored sources are build_presentation.mjs, prepare_chart_data.py, finalize_presentation.mjs and backup_pdf.py. They use the existing bundled @oai/artifact-tool, the presentation skill validators, Pillow, openpyxl and ReportLab; no model calls or new downloads are made.

Using paths returned by the Codex bundled-runtime dependency tool, set RUNTIME_NODE_MODULES, PRESENTATIONS_SKILL_DIR and RUNTIME_PYTHON, then run in order:

~~~powershell
& $runtimeNode --check final-presentation/build_presentation.mjs
& $runtimeNode final-presentation/build_presentation.mjs
& $env:RUNTIME_PYTHON final-presentation/prepare_chart_data.py
& $runtimeNode final-presentation/finalize_presentation.mjs
& $env:RUNTIME_PYTHON final-presentation/backup_pdf.py
~~~

The finalizer intentionally refuses to overwrite an existing final PPTX. Keep the delivered version and choose a separate revised output path before rebuilding. Temporary build packages stay under tmp/final-presentation-build and are not submission deliverables.

## Submission boundary

Submit this presentation folder with the project deliverables required by the course. Keep .env, API keys, private journals, cache/model weights, tmp/, raw private experiment material and unrelated owner notes out of the presentation submission. No new paid execution, GitHub push or CI change is needed to present these files.

Remaining project limitations are not resolved by this presentation: independent human/expert reference validation, the missed insufficient-evidence target, strict multi-hop coverage, external-machine reproduction and the owner's final recording/submission/release actions. The existing authentic showcase remains available throughout.
