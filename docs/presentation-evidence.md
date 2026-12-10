# Presentation evidence ledger — 2 December 2026

This ledger distinguishes verified engineering, an authentic historical provider
execution, controlled mock demonstrations and unfinished evaluation. It is not an
independent legal assessment. Presentation branch: `codex/presentation-readiness-dec6`.

## Preserved checkpoints

| Checkpoint | What it establishes |
|---|---|
| `6481e3c` | Accepted successful OpenAI execution documentation preserved |
| `0d02bae` | Offline benchmark methodology/scoring preparation |
| `ae9610e` | Blind annotation handoff and preliminary multi-hop qualification |
| `9cff752` on the presentation branch from `ae9610e` | Verified read-only viewer, synchronized contracts, authentic export and tests |

All G0–G8 work is retained in history. No merge, cherry-pick, reset, force push,
CI change or remote push is needed. Unrelated root README/tmp changes stay outside
the presentation commit. Historical Groq failures/success and consumed grants remain.

## Authentic real-provider milestone

Original run UUID: `a93313c1-0a16-48d2-ab8a-f2850d89b7a6`; allocation
`openai-art11-single-obligation-v1`; original immutable manifest digest
`eacffa0b039267b2936dd082ad56e73269bcf8302126a6e6d73460121dbac5fb`.
It remains consumed and nonresumable. Model: OpenAI `gpt-6.1-sol`, low reasoning,
strict Responses JSON Schema/Pydantic. No authorizations are reused by presentation.

| Stage | HTTP | Input | Output | Reasoning included in output | API latency |
|---|---:|---:|---:|---:|---:|
| Decomposition | 200 | 184 | 231 | 175 | 8.203 s |
| Selection | 200 | 2,555 | 242 | 158 | 9.922 s |
| Assessment | 200 | 830 | 123 | 0 | 6.453 s |
| Total | | 3,569 | 596 | 333 | 24.578 s |

4,165 actual tokens; standard historical uncached estimate **$0.013098**, conservative
accounting $0.023805. No invoice or present balance is inferred. End-to-end
**167.211 s**, including two deliberate ≥65-second gaps, zero HTTP retries or
query reformulations. The normal graph's optional retry is not tested by this live run.

The exact user claim is in the content outline and saved record. One unambiguous
atomic claim passed offsets `[0:134]`; all three model stages completed; final
assessment supports/adequate, deterministic **SUPPORTED**, no review requested.

G3 first five: ART_11, ART_14_P3_POINT_A, ART_6_P1, ART_11_P2, ART_11_P1. Audited
paths reached Annex IV, Annex I and Article 9 (two hops). These were retrieval context,
not additional cited proof of multi-hop entailment. Final evidence comprises:

- Full Article 11 paragraph 1, root offsets `[146:1330]`, 1,184 code points, supports.
- Full Article 11 paragraph 2, `[1352:1748]`, 396 code points, context.

Both passed G4 on original execution/save/read. The new historical endpoint reruns
the common G4/source reader and audited path checks under PostgreSQL read-only mode.
The browser's two blockquote `textContent` strings were independently compared to
the preserved original UTF-8 quote files: **2/2 exact**, including whitespace/NBSP.
No model-generated text substitutes for them; explanation and source blocks are separate.

## Current demo surfaces

| Surface | Truthful interpretation |
|---|---|
| `/presentation` | Actual historical OpenAI result, loaded from the original DB row and revalidated; no new inference, no reviewer editing controls |
| `/api/v1/presentation/art11` | GET-only fixed-run endpoint, no dispatch/worker/authorization route; ordinary mock-only `/runs/{id}` contract remains unchanged |
| `/` normal submission | Scripted mock judgments with actual local G3/G4, bounded graph execution and PostgreSQL persistence |
| New rehearsal UUID `890fb8de-2982-4366-a99a-7995edfc5978` | Mock support, 10.89 s, two checked spans, one explicit engineering review to NEEDS_REVIEW; original SUPPORTED preserved and history survived browser reload |
| `presentation-assets/` | Actual screenshots, faithful historical response export and exact quote files; snapshots are not freshly revalidated while offline |

The new rehearsal is not a human reference annotation or paid evaluation. No
previous run or review was edited. Both saved results were read again after a
safe service stop/start using cached images and the existing named volume.

## Verified local checks

- Docker Compose builds/startup, migration head, API health/readiness, frontend HTTP
  and same-origin historical proxy work. Existing `docker_smoke.py` passes.
- PostgreSQL 17.10 / pgvector 0.8.2; migration `0004_workflow_runs`; 347 source sections,
  347 section vectors, 375 chunks, 384 dimensions, twelve trusted references.
- **13 targeted backend/API/read-only DB checks passed (38.88 s)**, including six
  new historical-view cases: no-dispatch methods, bad mode/input/usage/path rejection,
  G4 rejection and authentic stage accounting.
- One clean default backend regression: **619 passed / 139 explicit opt-in skips,
  zero failures (193.71 s)**. This is not a full cached-model/database opt-in run.
- Frontend typecheck/lint, existing workspace and quotation render tests, new
  historical render checks against the actual export, and fifteen corrupted
  historical payload rejections pass. Normal UI parsing still rejects hosted rows.
- Whitespace submit disabled; loading, mock support, review save/history/reload and
  authentic saved quotations/paths were observed in the in-app browser.
- Read-only pg_dump archive created locally; inventory validated. **No restore
  rehearsal, independent teammate-machine setup or projector rehearsal is claimed.**

Initial Docker build used stale generated API types. Types were regenerated; an
optional trace handling error was corrected. The existing legacy mock fixture omits
the default mode field; compatibility was restored while normal-mode hosted
rejection remains intact. The clean build/checks supersede those failed attempts.
The initial npm audit attempt hit restricted DNS; a production-only audit completed
with **zero advisories**. `npm ci` reported one high/one critical developer-tooling
advisory. No broad dependency upgrades were made; this is not a blanket security
certification. Keep deployment local and revisit development dependencies separately.

Final image builds and repeated read-only smoke pass. The final browser reload
shows confidence `adequate`, review requested `no`, two exact original quotations
and zero review-save buttons. At the observed 619 px viewport the page had no
horizontal overflow; no viewport settings were changed. Actual projector/desktop
setup still needs team rehearsal.

All **677 protected files**, seven frozen full-row table hashes and migration match
the baseline. All historical **598 runs, 555 atomic results, 708 evidence spans and
52 review decisions** remain byte-equivalent at the row-hash level. Only the
explicit mock rehearsal added one run, one result, two spans and one review.
Hosted and rehearsal JSON read-backs match their saved exports after restart.
Scoped scans across **32 presentation files** found zero actual credential/signature
matches; `.env` remains ignored and main live inference remains false. No additional
OpenAI/Groq request, paid cost, allocation or grant.

## Evaluation remains unfinished

The exact twenty original candidates and 6/4/5/5 buckets are unchanged. Blind
reviewer/adjudicator forms remain unfilled. Deterministic scoring is implemented,
but no final gold freeze or paid twenty-case benchmark exists. All five current
multi-hop cases have preliminary single-provision-answer concerns.

Targets remain ≥70% verdict agreement, ≥75% initial case hit@5, ≥80% insufficient
recall, 100% quotation integrity and ≥90% tool success. **Do not present any of these
as achieved benchmark scores.** The live engineering case has 2/2 quotes and 6/6
validated source-tool calls; it does not estimate broader accuracy/recall.

Optional pilot after human qualification: one supported, one contradicted and one
insufficient case, with separately approved version/policy/budget and fresh credit/
quota checks. The general bounded live benchmark runner remains unimplemented;
do not route arbitrary claims through the literal Article 11 trial. Evaluation is
preserved for future completion and is not a presentation-readiness prerequisite.
