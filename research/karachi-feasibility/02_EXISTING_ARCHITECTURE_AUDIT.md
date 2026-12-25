# Existing architecture audit

> **Update, 2026-12-25.** Users are the general public, there is no legal reviewer, and zoning law is part of the goal. Where this report mentions organisations, a lawyer's sign-off or a review team, follow `13_ZONING_AND_LAND_USE_LAW.md` and `SUPERVISOR_REPORT.md` instead.

Repository branch `codex/vercel-railway`, commit `f7fb54a8821dc0e06d68035e820d67aa34b7c221`. Before this work the tree already had a modified `.gitignore` and an untracked `ClaimVeritas_Project_Briefing.md`. No application file was changed in this phase. The backend code is about 15,000 lines of Python.

## What happens when a claim is investigated today

1. `api/workflow_service.py:122-166` reserves a run. Only one run is processed at a time (`:47`), and `ready` (`:49-70`) requires database migration `0004_workflow_runs` and the pinned EU corpus snapshot.
2. `workflow/graph.py:11-45` runs a fixed LangGraph sequence.
3. `workflow/nodes.py` does the work: split into claims (`:278`), retrieve sections (`:301`), follow references (`:323`), choose exact passages (`:367`), assess evidence (`:418`), decide (`:454`), reformulate once (`:479`), mark for review (`:497`), finish (`:504`, `:530`).
4. `api/workflow_service.py:197-310` writes the result, and database triggers make finished rows immutable.

## Assumptions tied to the EU AI Act

| Assumption | Where | Effect on Karachi |
|---|---|---|
| One source file, checked by title and exact article and annex ids | `ingestion/source.py:11-48`, hosts `:51-83` | Loader rejects anything else |
| EUR-Lex XHTML layout | `ingestion/parser.py:13, 38-157` | Cannot read PDFs, scans or tables |
| Labels are Article, Annex, paragraph, point, item | `parser.py`, `ingestion/references.py:11-15`, `retrieval/ranking.py:19-43`, migration `0002:36` | No section, regulation, clause, NOC or table |
| Exact section count of 347 | `retrieval/repository.py:57,84`, `retrieval/service.py:109-111` | Hard failure or silent cut-off with another corpus |
| One document per run | `retrieval/repository.py:10-53`, migration `0003:16`, `workflow/nodes.py:402-408` | A property case always needs several documents |
| One edition only, "Evidence cannot mix corpus editions" | `api/schemas.py:179-184` | Blocks comparing a 2020 approval with its 2025 revision |
| CELEX number is mandatory | migration `0002:16,28`, `workflow/schemas.py`, `retrieval/repository.py:43-52`, `verification/service.py:41,83` | No meaning in Pakistan |
| References stay inside one document | migration `0002:78-79,164`, `retrieval/traversal.py:17,60-61` | A regulation cannot point to its parent ordinance |
| Startup check that the whole database equals one snapshot | `ingestion/storage.py:176-321`, `ingestion/snapshot.py:16-68` | Adding any document breaks readiness |
| English full text search | migration `0002:46`, `retrieval/repository.py:60` | Fine for the first release: all NOCs sampled are in English |
| 384-dimension vectors, 480-token chunks | `core/config.py:9-14`, `ingestion/embeddings.py:69,95,105,123`, migration `0002:103-124` | Can stay |
| Text input up to 1,500 characters | `api/schemas.py:31`, migration `0003:15` | No image or PDF upload |
| Four verdicts | `api/schemas.py:23-27`, migration `0003:21-22,34-35` | Status flags are needed beside the verdict |
| EU wording in prompts and fixed answers | `api/groq_application.py:239-318`, `api/product_answer.py:41,73` | Article 12(1) has its own hard-coded renderer |
| EU trial hashes in core code | `core/openai_diagnostic.py:115`, `core/openai_workflow_trial.py:117`, `core/openai_single_obligation_trial.py:1` | Historic code mixed with live code |
| EU text and numbers on the site | `frontend/src/app/layout.tsx:9`, `page.tsx:64-106`, `workspace/page.tsx:40-45`, `components/workspace.tsx:111,401,796,816,863`, `saved-demo.tsx`, `showcase/*` | Needs a jurisdiction-aware UI |

Corpus today: 20 root provisions, 347 sections, 124 resolved references of which 12 were reviewed, and 57 unresolved.

## Dependency map

| Class | Components | Action |
|---|---|---|
| **Preserved** | Exact quote matching `verification/quotes.py:36-79`; rank fusion `retrieval/ranking.py:46-66`; strict Pydantic contracts; immutable rows and finalisation triggers (`0002:128-200`, `0004`); local embedding model; quota pacing `api/groq_application.py:46-50`; run reservation | Keep and reuse |
| **Generalized** | `ingestion/source.py`, `snapshot.py`, `storage.py`; `retrieval/repository.py`, `service.py`, `traversal.py`; `verification/service.py`; `workflow/nodes.py:402-408`; citation model in `workflow/schemas.py` | Many documents, many versions, neutral ids, limits read from data |
| **Extended** | Verdict plus status flags; API to accept files; `core/config.py`; LangGraph with typed routes; frontend workspace | Add, keep old behaviour |
| **Isolated into adapters** | EUR-Lex parser, article and annex patterns, EU prompts, Article 12(1) renderer, CELEX fields | Move behind a `domain pack` interface: `eu_ai_act` and `karachi_property` |
| **Replaced** (Karachi path only) | Whole-corpus in-memory loading; pinned migration check in `workflow_service.py:49-70` | Query by filter; check a minimum version |
| **Archived** | `core/openai_*trial*`, `core/groq_*trial*`, `*_diagnostic*`, `evaluation/*`, `docs/g*`, `final-presentation`, `frontend/src/app/showcase`, `presentation` | Leave unchanged; move only after you approve it |

## Checks on earlier claims about the product

- The published scores come from an OpenAI configuration, while the live path uses Groq `openai/gpt-oss-120b`. I found no evaluation of the live configuration.
- The model often sees a 3,000-character window of a section (`workflow/nodes.py:346-365`), not the whole section.
- Quote checking is strong and is the best asset to carry forward.
- There is no organisation, user, role or tenant model. Access is one owner key. This matters because the product is for organisations.

## Reuse estimate

This is a judgement, not a measurement. The verification core, run control, audit rules and orchestration pattern carry over well. Ingestion, retrieval storage and the UI need real work. OCR, tables, structured records, entity matching and tenancy are new.
