# Interactive showcase verification

5 December 2026. Presentation-only enhancement on codex/project-showcase,
descending from evaluated application checkpoint 62e64cf. No backend, prompt,
retrieval, workflow, scoring, frozen corpus or evaluation-result changes.

## Implementation and provenance

- New /showcase route: ten guided dark-theme panels, responsive rail, full-screen
  control, keyboard navigation and reduced-motion support.
- Architecture component inspector and actual saved graph-event player.
  Explanatory routing is labelled separately from recorded events.
- Read-only rendering reuses existing ResultCards. All twenty final OpenAI
  results and their original traces are bundled; quick examples cover four
  genuine verdict states. Existing workspace and /presentation links remain.
- Actual initial top-five retrieval ranks, cosine scores, RRF contributions and
  chunk metadata; absent ranking signals are shown as absent.
- A presentation-only exact-span illustration checks the specified frozen text
  locally, including Unicode code-point offsets. It cannot authorize application
  evidence. Production Python G4 is unchanged.
- Dashboard reads the deterministic exported summary, case statuses and stage
  usage. It shows all outcomes, full confusion matrix, filters, denominators,
  proposal comparisons, uncertainty, costs and missed targets.
- Team and institution match plan.md. Seventeen searchable Q&A entries point to
  existing implementation/documentation files. No external font, chart library,
  framework, backend, database or runtime dependency was added.

scripts/export_showcase.py builds frontend/src/app/showcase/snapshot.json from
the existing admission-v3 exported artifacts and frozen section text. It checks
hosted provenance, original text slices and source edition before export.
The snapshot records four source-artifact SHA-256 values. Private authorization/
accounting journals and account evidence are never read by this exporter.

The pinned archive reports 20 completed cases, 75% AI-reference agreement,
100% eligible-case hit@5, 85.6% macro / 77.3% micro recall@5, 40% insufficient
recall, 30/30 quotation integrity, 106/106 tool success and 0/5 strict multi-hop
coverage. Median/p95 latency is 25.371/35.993 seconds. The 64 calls used 63,889
tokens, with $0.180826 historical usage-derived standard cost. References are
explicitly AI-annotated exploratory, without human validation.

## Automated checks actually run

| Check | Result |
|---|---|
| python scripts/export_showcase.py --check | Passed; byte-identical export |
| node scripts/test-showcase.mjs | Passed: 20 real contracts, all summary fields, source-artifact checksums, 30 original source slices, all recorded rank/RRF calculations, Unicode/altered/repeated spans, search/filter cases, all ten panels, four verdict examples, safe file references |
| node scripts/test-presentation.mjs | Passed existing authentic export/render and 15 rejected payload variants |
| node scripts/test-workspace.mjs | Passed existing verdict, lifecycle, reviewer and invalid-response rendering |
| node scripts/test-preview-quote.mjs | Passed exact quotation and 11 rejected variants |
| npm --prefix frontend run lint | Passed with zero warnings |
| npm --prefix frontend run typecheck | Passed |
| Ruff check/format for scripts/export_showcase.py | Passed |
| docker compose config --quiet | Passed without expanded credentials |
| docker compose build frontend | Passed optimized Linux build, TypeScript and static /showcase generation |
| npm --prefix frontend run smoke | Passed existing workspace HTTP smoke |
| python scripts/docker_smoke.py | Passed PostgreSQL 17.10, pgvector 0.8.2, migration, corpus/vector checks, DB connectivity, HTTP health and frontend |

Native Windows Turbopack failed during child-process creation, both sandboxed and
with escalation. This does not establish a source-code defect; no native build
success is claimed. The actual Docker production build and served route passed.
The handoff recommends that verified startup path.

No full backend regression was repeated for this isolated frontend change.
Previously accepted backend counts remain historical evidence, not a new run.

## Actual browser checks

Used the in-app browser against the Docker-served application, inspecting actual
screenshots and DOM state:

- Section navigation and hash routes; Previous/Next, Arrow Right and full-screen
  enter/exit. Keyboard handlers preserve editing/range-control behavior.
- Architecture selection changes the inspector to the G4 trust boundary.
- Benchmark search CV-17 returns one actual case. Combining it with SUPPORTED
  returns zero cases; clearing the verdict filter restores it.
- Opening that case shows genuine INSUFFICIENT_EVIDENCE, no accepted quotation,
  four recorded provider calls and a bounded reformulation.
- Trace next/play/pause and selecting the recorded reformulation event work.
  No graph/tool execution occurs.
- Original source text passes the local quotation illustration, altered text
  fails, and restore passes again. Offsets are displayed as original code points.
- Q&A search for Reciprocal yields one question; its disclosure shows the RRF
  explanation and implementation reference.
- Mobile breakpoint checks at requested 390×844 showed no document horizontal
  overflow; wide data tables stay in scroll containers. Desktop layouts and
  narrow metric cards were inspected. Screenshot image dimensions differ from
  CSS viewport dimensions because of capture sizing.
- Existing normal workspace loaded CV-13 from PostgreSQL, showed real hosted
  provenance and source quotations, plus the local reviewer controls. No review
  was saved. Existing /presentation contract/render tests passed.
- Console error inspection for the showcase returned no errors during that check.
- Stopped only the backend, freshly reloaded /showcase, selected CV-13, expanded
  citation offsets, then opened evaluation. Authentic bundled results and metrics
  remained available. Restarted backend; database volumes were never removed.
  This proves backend independence. Internet was not physically disconnected;
  the archive has no external runtime asset dependency. Official links still
  require internet.

Actual screenshots: overview-desktop.jpg, overview-mobile.jpg, architecture.jpg,
evaluation.jpg, evaluation-mobile.jpg, authentic-result.jpg and citation-rejection.jpg in
docs/showcase-assets/. They depict genuine browser renders.

## Preservation and safety

scripts/checkpoint_integrity.py captured a before inventory and compared it after
read-only browser/operational checks. All protected artifacts and original rows
were preserved. Frozen tables: 1 document, 347 sections, 124 resolved reference
records (12 audited / 112 unreviewed), 57 diagnostics, 1 embedding profile,
347 section embeddings and 375 chunks. Historical tables retained 813 runs,
800 atomic results, 908 evidence spans and 122 reviews. Migration remains
0004_workflow_runs.

The protected Git diff against 62e64cf is empty for backend, contracts, data,
evaluation and Compose. Dependencies and existing application components are
unchanged. The backend reports LIVE_LLM_ENABLED=false with no OpenAI key in its
container. No provider call, new claim run, benchmark execution, execution grant,
review edit, GitHub push or CI change was made.

Only intended showcase, helper, documentation and roadmap files are staged.
The content-free staged credential scan passed across all 22 staged files with
zero matching findings and no credential values disclosed. Unrelated README,
ReviewJsonAI, ReviewJsonAI_V3 and tmp work remains untouched.

## Delivery limits

Read docs/showcase-handoff.md for exact commands, run IDs, deliverable locations,
release safeguards and remaining submission tasks. Recording/playback,
independent-machine startup evidence and final university submission remain
manual. No human reference validation, improved insufficient recall or successful
strict multi-hop score is claimed.
