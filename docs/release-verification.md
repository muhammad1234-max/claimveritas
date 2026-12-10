# ClaimVeritas v1.0 submission release

5 December 2026. Release branch: **release/claimveritas-v1.0**.

This branch preserves evaluated checkpoint **62e64cf**, citation-first showcase
checkpoint **bf0fcc0**, and final presentation commits **114e3c5 / 432829c**.
The release adds documentation/exclusion corrections and clean-checkout test-fixture fixes. No evaluated backend application,
prompt, retrieval, scorer, frozen source/reference or measured result is changed.

## Repository and integration strategy

The existing private repository is https://github.com/Sabeeh138/ClaimVeritas.
Before publication, its default branch was **goal/g0-foundation**, at
36a753f996bb52386f0a749bdb6ba7d1de7a8ba1. Remote goal branches through G7 were
ancestors of this release; no remote-only teammate commits were found.

Publish the new release branch and open a pull request to that existing default.
Do not merge, rename the default, rewrite history or force-push. GitHub's branch
list reports protected=false, but detailed protection/ruleset reads returned
HTTP 403; no stronger claim about unavailable rules is made. The pull request is
the review boundary and is left for the owner's final integration decision.

Foundation checks remains active. The owner freshly confirmed free Actions
allowance or a $0 spending limit for this push and pull request. After the scoped
startup correction was presented, the owner instructed continuation. Its smoke
step now starts the existing offline FastAPI server alongside Next.js, waits for
both endpoints, and stops both on exit. Workflow triggers, permissions, runner,
provider-disabled flags and GitHub repository settings are unchanged. No workflow
is disabled or protection bypassed.

## Included deliverables

- Next.js application, showcase, citation-first investigation workspace and
  bundled authentic saved-run archive, source context and traces.
- FastAPI, bounded LangGraph, OpenAI adapter, CPU FastEmbed, PostgreSQL/pgvector,
  lexical/semantic RRF retrieval, twelve-occurrence reference allowlist and G4.
- Pinned dependency lockfiles, Docker configuration, Alembic migrations,
  ingestion scripts, API contracts and offline/fake-provider tests.
- Original official source snapshot, exact IDs/provenance, frozen exploratory
  references, normalized annotation lineage and sanitized actual score archives.
- All three separate benchmark attempts; final admission-v3 results, confusion
  matrix, charts, receipts, read-only scorer index and reproduction commands.
- Technical report, architecture, provider/database/source/methodology docs,
  final editable PowerPoint, PDF visual backup, speaker script and demo runbook.
- Placeholder-only .env.example. Its local-demo-only database password is an
  explicitly public development placeholder, not a private credential.

Public prepared manifests and authorization-required templates grant no dispatch
permission. Consumed owner grants and private accounting journals are not included.
Normalized source-grounded AI annotations are required reproducibility evidence;
raw original reviewer submission files remain private/local.

## Excluded and preserved locally

The separate original worktree retains the owner's unrelated 194-line README
addition, ReviewJsonAI/, ReviewJsonAI_V3/ and tmp/. None is staged for this release.
The release worktree is under tmp/claimveritas-release/ so those owner files need
not be stashed, replaced, deleted or committed.

.env credentials, artifacts/ journals/authorizations/private backups/logs,
.cache/ model weights, virtual environments, node_modules, .next, generated
caches and temporary files remain ignored. No database volume is removed.
Current operational documentation uses generic example workstation paths.
Historical commits and measured artifacts remain intact.

## Verification record

Final results are recorded below after checks finish; pending checks are not
represented as passed. Detailed private command outputs remain local under tmp/.

- Reachable-history credential scan before release changes: **969 blobs,
  29,474,251 bytes, zero matching signatures**, two Office archive blobs inspected.
  No blob exceeded 25 MiB. No credential/cache/raw-review paths were tracked in
  the inspected history. A signature scan is not proof of absence of every secret.
- Final frontend Docker production build passed: /, /presentation, /showcase and
  the existing API proxy retained. No services were redeployed by this build.
- Showcase/investigation checks passed: 20 authentic scenarios, 30 verified quotes
  and rejected corruptions, four retained audited citation paths and 201 recorded
  stage views. Existing presentation/workspace/preview render checks passed.
- Docker/database smoke passed: PostgreSQL 17.10, pgvector 0.8.2,
  0004_workflow_runs; 347 sections, 347 section vectors, 375 chunks, 384 dimensions,
  zero null vectors, 12 verified + 112 unreviewed references and 57 diagnostics.
- FastAPI/frontend health passed. Live provider access was confirmed disabled.
- Frozen exploratory reference validation passed in both the existing environment
  and the clean release checkout, without raw reviews or private journals.
- Read-only rescoring reproduced every original summary field except the expected
  current checkout commit label; the normalized records SHA-256 matched exactly.
  No new predictions or provider requests were made.
- In the clean release checkout, all 44 presentation file checksums matched and
  the 23-slide editable PowerPoint package passed ZIP integrity. Its native
  PowerPoint playback limitation and image-based PDF backup are disclosed in
  ../final-presentation/Verification.md.
- Frontend ESLint and TypeScript checks passed; OpenAPI matches the backend and
  snapshot validation passed. All release landing-page links resolve locally.
- Protected Git diff against 62e64cf is empty for backend/app, contracts, data, frozen
  references, final results, Compose and dependency manifests. The original owner
  README SHA-256 is unchanged. All seven frozen database tables and pre-existing
  historical rows remain preserved (813 runs, 800 atoms, 908 spans, 122 reviews).
- Initial clean-checkout default diagnostic run: **735 passed, 33 failed, 162
  skipped**. These failures are retained in this record, not reported as a pass.
  One collection-time clock fixture, one implicit local credential dependency
  and 31 unmarked pinned-tokenizer-dependent cases explain the failures.
- The four test modules now freeze the relevant test clock, inject a fake
  credential in the single admission-only test and mark only the tokenizer-
  dependent cases with the established --run-model opt-in. Production code and
  test assertions are not relaxed. Cache-sensitive cases are also run explicitly
  against the already-cached, SHA-pinned vocabulary; no download is performed.
- Final targeted retest of all four affected modules with --run-model: **65
  passed in 88.25 seconds**, including the 31 tokenizer-dependent cases. Ruff
  lint/format passed on all four corrected files. No assertion was removed and
  no production guard was weakened. The final staged-file scan passed before the publication commit. The final
  reachable-history scan found **983 blobs and 55 commit messages**, zero matching
  credential signatures and no files over 25 MiB (before the smoke-startup-only
  follow-up commit).

The first new sandboxed default run stalled and was stopped, not counted as a pass.
The diagnostic rerun found a legacy test using time.time()+60 during collection;
in a long suite that value was no longer in the future at assertion time. Only
the test now uses offsets from a controlled test-local clock. The production
quota/admission code is unchanged. The other clean-checkout failures exposed
missing explicit test setup, not provider calls or new production failures.
GitHub Actions will run the final default suite on the published commit; its
status must be checked rather than inferred from a historical local result.

The prior accepted 786-test all-opt-in regression is historical evidence. It is
not described as a new complete run here. The release's current default run and
its explicit skips will be reported separately.

## Methodological and manual limits

Final measured study: 20/20 completed, 75% agreement with AI annotations,
100% case hit@5, 85.6% macro / 77.3% micro retrieval recall@5, 40% insufficient
recall, 100% quotation integrity/tool success and 0/5 strict multi-hop coverage.
64 requests used 63,889 tokens; historical standard estimate $0.180826.

References are ai_annotated_exploratory_not_human_validated, not independent human
gold or expert-validated legal truth. Small sample, shared-model bias, benchmark
development exposure and the two generic recovery fixes are disclosed.

Remaining manual work: owner review/merge of the pull request, course submission,
record/play back the demo, and independent-machine startup evidence or explicit
disclosure of its absence. The repository remains private; grant evaluator access
through ordinary owner-controlled sharing if needed. No public visibility change,
release tag, GitHub Release, new paid inference or further benchmark is implied.

## Verification commands

From the original project with the existing installed development dependencies:

~~~powershell
.\backend\.venv\Scripts\python.exe -m ruff check backend scripts
.\backend\.venv\Scripts\python.exe -m ruff format --check backend scripts
npm --prefix frontend run lint
npm --prefix frontend run typecheck
node scripts/test-showcase.mjs
node scripts/test-presentation.mjs
node scripts/test-preview-quote.mjs
node scripts/test-workspace.mjs
docker compose config --quiet
docker compose build frontend
.\backend\.venv\Scripts\python.exe scripts/docker_smoke.py
~~~

Use the release checkout for final test fixtures. Default pytest requires no
private .env or tokenizer cache. --run-model remains an explicit cached-data
opt-in; the real tokenizer loader never falls back to network downloads. See
../evaluation/results/admission-v3/reproduce.md for score-only reproduction into
a fresh ignored output directory. None of these commands authorizes inference.

## Scoped CI smoke startup correction

The existing frontend smoke asserts the /api/v1/mode proxy response. The previous
CI step started only Next.js, so a clean runner had no FastAPI upstream. The
owner-reviewed startup patch starts the existing app with workflow-level live
calls disabled; no production code, new service, database or paid operation is
introduced. The already-running local stack's identical mode/proxy smoke passed.
The authoritative full default check for the published commit is the GitHub
Actions result, not an inferred pass from the earlier failed diagnostic run.

## Published CI follow-up and dependency audit

The first push/PR checks each reported **736 passed, 1 failed, 193 skipped**.
The single failure was a legacy .env-precedence test: CI deliberately exports
LIVE_LLM_ENABLED=false, which correctly overrode the test's temporary .env=true.
The test now removes only that inherited variable for the test's duration so its
intended .env guard is exercised. The production settings and workflow-level
LIVE_LLM_ENABLED=false remain unchanged. All 12 tests in that module passed under
a CI-like false environment, with Ruff lint/format passing. No live request occurred.

Read-only npm audit reported **one critical and one high transitive dependency
finding** in the existing frozen lockfile (cross-spawn and minimatch). The release
does not silently upgrade dependencies or claim an advisory-free stack. Review
and authorize a separate dependency update before wider deployment; the evaluated
application/dependency snapshot remains preserved here. Advisory references:

- [cross-spawn command injection](https://github.com/advisories/GHSA-ghv9-86vm-4v8m)
- [cross-spawn argument injection](https://github.com/advisories/GHSA-m6qr-m48x-3xhh)
- [cross-spawn command handling](https://github.com/advisories/GHSA-w3gc-668g-rf8f)
- [minimatch compile-time issue](https://github.com/advisories/GHSA-cf2h-pxjq-68xw)
- [minimatch escaping issue](https://github.com/advisories/GHSA-c859-jr93-m5j4)

The npm report's severity/affected-range labels are registry findings, not an
exploitability assessment of this local prototype. No automatic npm audit fix,
lockfile change or package installation was performed.
