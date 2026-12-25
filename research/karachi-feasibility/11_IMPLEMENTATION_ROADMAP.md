# Implementation roadmap

> **Update, 2026-12-25.** Users are the general public, there is no legal reviewer, and zoning law is part of the goal. Where this report mentions organisations, a lawyer's sign-off or a review team, follow `13_ZONING_AND_LAND_USE_LAW.md` and `SUPERVISOR_REPORT.md` instead.

Nothing here has been started. Scores are judgements from 1 (low) to 5 (high). For complexity, effort, upkeep and risk, 5 is worse.

## Feature scores

| Feature | Data | Source | Complexity | Effort | Portfolio | Commercial | Upkeep | Risk | Reliability | MVP |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---|
| Register search and NOC lookup | 4 | 4 | 2 | 2 | 3 | 5 | 2 | 2 | 5 | Yes |
| Plot, builder, date and number checks | 4 | 4 | 2 | 2 | 4 | 5 | 2 | 2 | 5 | Yes |
| Unit size, count and price checks | 3 | 5 | 4 | 4 | 5 | 5 | 3 | 3 | 4 | Yes |
| Compare a supplied NOC with the published copy | 4 | 5 | 3 | 3 | 5 | 5 | 2 | 4 | 4 | Yes |
| SBCA warning list check | 3 | 4 | 2 | 1 | 4 | 5 | 2 | 4 | 3 | Yes, with review |
| Approval timeline and renames | 3 | 4 | 3 | 3 | 5 | 4 | 3 | 3 | 4 | Yes |
| Legal answers with exact quotes | 3 | 4 | 3 | 3 | 4 | 3 | 4 | 4 | 3 | Small set |
| Buyer document checklist | 5 | 4 | 1 | 1 | 2 | 4 | 2 | 1 | 5 | Yes |
| Advertisement image reading | 2 | 2 | 5 | 4 | 5 | 5 | 3 | 4 | 2 | After core |
| Map and location check | 1 | 2 | 4 | 4 | 4 | 3 | 3 | 3 | 2 | No |
| Live NOC status | 1 | 1 | 3 | 3 | 3 | 5 | 4 | 5 | 1 | No, needs SBCA |
| Title, litigation, return or safety score | 1 | 1 | 5 | 5 | 1 | 3 | 5 | 5 | 1 | Never |

## Changes I suggest to the phase order

- Do the **register database and search first**, in a thin slice with only the architecture changes it needs. It gives a working result early and proves the design on real data.
- Add **tenancy, roles, review queue and privacy masking in Phase 1**. They were not in the brief and are costly to add later.
- Start **evaluation in Phase 2**, not Phase 8. Each phase adds its own cases.

## Phases

| | Phase 1: Architecture generalization | Phase 2: Corpus and ingestion | Phase 3: Structured property database |
|---|---|---|---|
| Objective | EU and Karachi run side by side | Repeatable, polite collection | Trusted records |
| Depends on | Your decisions below | Phase 1 | Phase 2 |
| Deliverables | Domain packs, neutral citation model, migration 0005, organisation and user tables | Register crawler, PDF and OCR pipeline, legal pack of six instruments, CNIC masking | Approvals, versions, unit tables, notices, review screen |
| Existing files changed | `ingestion/source.py, snapshot.py, storage.py`; `retrieval/repository.py, service.py, traversal.py`; `workflow/schemas.py, nodes.py`; `api/schemas.py, workflow_service.py`; `core/config.py` | `ingestion/embeddings.py` | `api/` routes |
| New modules | `domains/eu_ai_act/`, `domains/karachi_property/`, `tenancy/` | `acquisition/`, `ocr/`, `privacy/` | `property/models.py, fields.py, review.py` |
| Risk | Breaking the EU product | Site changes, 18 s per OCR page | Handwriting, wrong values |
| Accept when | All existing tests pass and EU results are unchanged. The same pipeline reads one Karachi law section | A second run downloads nothing new. Every file has hash, source and date. No CNIC in derived text | All register rows loaded. 100 percent of verified fields link to page and box. Clashes are in the queue |

| | Phase 4: Identification and search | Phase 5: Claim verification | Phase 6: Advertisement analysis |
|---|---|---|---|
| Objective | Find the right project or ask | Typed checks and verdicts | Read images |
| Depends on | Phase 3 | Phase 4 | Phase 5 and permitted ads |
| Deliverables | Plot key, alias links, search, timeline | Comparators for the P0 claims, decision table, status flags | Upload, OCR, claim extraction, user confirms fields |
| Existing files changed | `retrieval/ranking.py` | `workflow/graph.py, nodes.py`, `api/product_answer.py`, `api/groq_application.py` | `api/schemas.py`, `components/workspace.tsx` |
| New modules | `property/matching.py, plot_key.py` | `verification/comparators/`, `verification/decision.py` | `ads/` |
| Risk | False links | False accusation | Urdu and stylised text |
| Accept when | Automatic links reach 0.99 precision on 200 labelled pairs | No false accusation on the development set. Quotes match exactly | Each extracted claim is shown to the user before checking |

| | Phase 7: User experience and reports | Phase 8: Evaluation and deployment | Phase 9: Advanced features |
|---|---|---|---|
| Objective | Reports an organisation can file | Honest measured release | Grow coverage |
| Depends on | Phase 5 | Phases 5 to 7 | Real users |
| Deliverables | Workspace, PDF report, review queue, audit log | 80-case held-out run, monitoring, backup | Change alerts, map, SMPA and MDA sources, API |
| Existing files changed | `frontend/src/app/*`, `components/workspace.tsx` | deployment config | |
| New modules | `reports/` | `evaluation/karachi/` | `alerts/`, `geo/` |
| Risk | Report read as legal advice | Free tier limits | Partner access |
| Accept when | Each finding shows source, page, date and limits | Results published with counts, live configuration tested | Set later |

**Order:** 1 (thin) → 2 (register only) → 3 → 4 → release an internal demo → 2 (legal pack) → 5 → 7 → 8 → 6 → 9.

## Stack, free and local first

Python and FastAPI, PostgreSQL with pgvector, Alembic, LangGraph, Next.js (all already used). Add PyMuPDF, pdfplumber, RapidOCR, OpenCV, RapidFuzz. Keep the local BGE embedding model and Groq's free tier behind one provider interface. Files on local disk, a cron job for collection. No PostGIS, graph database, message queue or paid OCR in the MVP.

**Licence check:** PyMuPDF is AGPL or commercial. For a hosted commercial product use `pypdfium2` and pdfplumber instead, or buy a licence. This needs a decision before Phase 2.

## First coding milestone

**"Look up a Karachi project and see its approval, with proof."** Domain pack interface, migration 0005, load the 937 register rows with provenance and clash flags, plot key, search endpoint and one page. No model calls. Accept when the EU tests still pass, all rows trace back to a source page, Amal Arcade shows one approval with two listings, and a search for "Royal Residency" asks which plot.
