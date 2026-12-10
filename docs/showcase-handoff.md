# Final owner handoff — ClaimVeritas showcase

**System Demo update:** use the [citation-first investigation guide](investigation-demo.md)
for the enhanced evidence workspace, authentic scenario sequence, source highlights,
recorded replay, reference graph and projector focus controls. The startup, run IDs,
submission exclusions and release safeguards below still apply.

5 December 2026. The evaluated application checkpoint is **62e64cf**. The final
presentation enhancement is isolated on **codex/project-showcase**. It uses an
exported, source-checked archive and does not execute inference or alter the
measured application. The original workspace and presentation routes remain.

## Start and stop on this verified PC

Open PowerShell in the project root with Docker Desktop running:

~~~powershell
Set-Location 'C:\Projects\ClaimVeritas'
docker compose config --quiet
docker compose up -d --no-build --pull never
docker compose ps
~~~

The images have been built and tested locally. To rebuild only the presentation
frontend after checking out the showcase commit:

~~~powershell
docker compose build frontend
docker compose up -d --no-deps --no-build frontend
~~~

Open **http://localhost:3000/showcase**. Workspace: http://localhost:3000.
Original authentic Article 11 viewer: http://localhost:3000/presentation.
Health: http://localhost:8000/api/v1/health.

To stop the application while retaining its database:

~~~powershell
docker compose stop frontend backend db
~~~

Do not delete volumes, reset the database or reuse consumed execution grants.
Hosted mode remains disabled; no new API request is needed for the presentation.

The showcase alone can run from the already-built frontend image:

~~~powershell
docker compose up -d --no-deps --no-build frontend
~~~

Bundled results, traces, source excerpts and metrics need no backend or internet
once local assets are served. Database read-back, reviewer actions and the existing
presentation route need the backend. EUR-Lex links need internet. This is not an
installed PWA or standalone HTML export; keep the local frontend server running.

For a fresh machine, follow the committed README, .env.example,
docs/database-api.md, docs/providers.md, docs/corpus.md and docs/backup-restore.md
for dependency/build, migration and ingestion steps. The no-build command does
not bootstrap a clean computer. Model weights must be cached before local
retrieval operates offline. Independent-machine reproduction was not performed
during this enhancement.

Native Windows Turbopack encountered a child-process error on this PC, including
outside the sandbox. The Linux Docker production build passed. Use Docker for
the verified demonstration.

## Authentic result identifiers

All twenty final runs can be selected in the showcase. Quick examples:

| Case | Genuine model outcome | Saved run UUID |
|---|---|---|
| CV-01 | SUPPORTED | 1c35b0b6-bcf2-4d99-a113-b470c363dd10 |
| CV-07 | CONTRADICTED | d2dda76c-4791-431d-bded-2b23942ce78f |
| CV-17 | INSUFFICIENT_EVIDENCE | 9259bf8c-adeb-402c-8634-ba8937be02cb |
| CV-13 | NEEDS_REVIEW | fb16a33e-54b2-4562-93c1-593868d7a7a3 |

Use **http://localhost:3000/?run=UUID** (replace UUID) for independent database
read-back. The archive is read-only. Show reviewer controls on a saved result,
but rehearse edits on a new clearly labelled mock run so measured cases stay
unchanged. The historical Article 11 run is
a93313c1-0a16-48d2-ab8a-f2850d89b7a6; its fixed viewer is /presentation.

## Recommended presentation and recording

Use the rail or Previous/Next. Arrow Left/Right and Page Up/Down navigate except
while editing a form field. Full screen uses the browser API; Escape exits.
Reduced-motion preferences disable entrance animation.

1. **Overview:** team, problem, selected source scope and auditable research MVP.
2. **Architecture:** click LangGraph, retrieval, OpenAI and the G4 trust boundary.
3. **System demo:** CV-01, then CV-13; expand citation details. Identify saved real
   inference separately from the default mock workspace.
4. **Agent workflow:** replay recorded events. CV-17 shows an actual reformulation
   and an insufficient outcome with no accepted quotation.
5. **Hybrid retrieval:** inspect recorded ranks, cosine scores and RRF.
6. **Citation integrity:** original text passes; altered text fails. This local
   illustration is separate from mandatory Python G4.
7. **Evaluation:** show all 20 cases, 75% AI-reference agreement, confusion matrix,
   40% insufficient recall, 0/5 strict multi-hop, actual costs and latency.
8. **Journey / Research limits:** 1/20 → 9/20 → 20/20 are separate versions;
   disclose engineering fixes and exploratory-reference limitations.
9. **Technical Q&A:** search a topic for evaluator questions.

For a short recording, prioritize 1–3, 6–7 and limitations. Close private tabs and
notifications, record locally, play the whole recording back, check readable
citations/audio, then record filename, duration and SHA-256. No recording or
playback is claimed here. docs/showcase-assets contains actual browser screenshots.

## Verified deliverable locations

| Deliverable | Repository path |
|---|---|
| Interactive portal | frontend/src/app/showcase/ |
| Snapshot generator / checks | scripts/export_showcase.py; scripts/test-showcase.mjs |
| Showcase evidence | docs/showcase-verification.md; docs/showcase-assets/ |
| Final technical report | docs/final-report-draft.md |
| Existing eight-slide presentation | evaluation/results/admission-v3/presentation.html |
| Presentation narrative / viva answers | docs/presentation-content.md; docs/presentation-technical-qa.md |
| Final score report / cases | evaluation/results/admission-v3/report.html; case-status.csv; summary.json |
| Metrics and figures | evaluation/results/admission-v3/metrics.svg; confusion-matrix.svg; per-category.svg; evidence-coverage.svg; token-usage.svg; cost-latency.svg |
| Frozen exploratory references | evaluation/frozen-ai-exploratory-v1.json |
| Score reproduction | evaluation/results/admission-v3/reproduce.md |
| Architecture / workflow diagrams | docs/architecture.md; interactive diagrams in /showcase |
| Setup / APIs / troubleshooting | README.md; docs/database-api.md; docs/hosted-application.md; docs/providers.md |
| Source provenance | docs/corpus.md; data/parsed/ |
| Backup and isolated-restore procedure | docs/backup-restore.md |
| Original requirements | plan.md; docs/ClaimVeritas Revised Proposal.docx |

Latest private post-benchmark archive:
artifacts/g8-admission-v3/postgres-after-benchmark.dump. Preserve securely outside
submission/Git. Its archive inventory was checked previously; its restore has not
been tested. An earlier archive had an isolated restore test. Follow
docs/backup-restore.md to restore in a separate safe environment; never restore
over the working demonstration.

## Submission inclusion and exclusion

Include reviewed tracked source (backend, frontend, scripts, contracts), lockfiles,
Dockerfiles/Compose, placeholder-only .env.example, approved plan/documentation,
original proposal, pinned source/parsed corpus, frozen references, preserved
protocols and measured exported results. Keep the showcase snapshot/screenshots
for a no-inference demo. Retain the sanitized historical artifacts already tracked.

Exclude .env and all real credentials; private account evidence and spending/
authorization journals; database dumps; model/tokenizer caches and weights;
virtual environments, node_modules, .next, test/build caches, logs and unrelated
tmp work. Untracked ReviewJsonAI and ReviewJsonAI_V3 originals are private working
submissions: preserve locally and do not automatically include in a public release.
Existing committed sanitized review/lineage artifacts remain. Unrelated README
working changes are excluded from this commit; reconcile that owner notebook
material before final submission.

## Git and safe release

The showcase branch descends directly from evaluated commit 62e64cf. Its final
commit is recorded in the owner-facing completion report. Inspect without
altering history:

~~~powershell
git branch --show-current
git log -3 --oneline
git status --short
git diff 62e64cf -- backend contracts data evaluation compose.yaml
git remote -v
~~~

The protected-path diff should be empty. Unrelated README, raw review folders and
tmp work remain outside this change. Remote: Sabeeh138/ClaimVeritas.

No push, merge, tag or CI change was performed. Before a release:

1. Review the local diff and handoff, resolve intended submission files, rerun the
   staged credential scan and verify the safe default mode.
2. Obtain push permission and confirm CI is covered by a free allowance/$0 limit,
   or obtain explicit permission for a temporary workflow change. This handoff
   does not authorize either action.
3. Inspect/fetch remote history, then use ordinary
   **git push -u origin codex/project-showcase** only when approved. Never force.
4. Compare local/remote hashes. Prepare a reviewed PR if desired; do not
   automatically merge or rewrite the evaluated checkpoint.
5. Tag/publish only after approval. Keep evaluated 62e64cf and the later
   presentation commit identifiable.

## Remaining manual tasks and unmet criteria

- Record/play back the final demo and supply its actual evidence.
- Obtain independent-machine startup evidence, or disclose its absence.
- Export/format report/slides to the university's required format and obtain
  supervisor acceptance of the exploratory method and measured shortfalls.
- Reconcile unrelated README edits, review submission contents, finish the
  university upload and separately approve any repository release.
- Original independent-human gold annotation remains unmet. Frozen labels are
  AI-annotated exploratory references without human validation.
- Insufficient-evidence recall is 40%, below the original 80% target. Strict
  necessary multi-hop evidence coverage is 0/5. Neither is marked achieved.

No further development or paid execution is initiated by this handoff.
