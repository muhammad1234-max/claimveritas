# Proposed data architecture

> **Update, 2026-12-25.** Users are the general public, there is no legal reviewer, and zoning law is part of the goal. Where this report mentions organisations, a lawyer's sign-off or a review team, follow `13_ZONING_AND_LAND_USE_LAW.md` and `SUPERVISOR_REPORT.md` instead.

A plan only. No migration was created.

## MVP entities

From your list of 31, I recommend 20 for the first release, plus `organisation` and `app_user`, because the product is for organisations.

| Group | MVP tables | Later or merged |
|---|---|---|
| Tenancy | `organisation`, `app_user` | roles beyond admin, reviewer, analyst |
| Law | `jurisdiction`, `authority`, `legal_instrument`, `instrument_version`, `provision`, `legal_reference` | |
| Sources | `acquisition_run`, `source_document`, `source_page`, `extracted_field` | `DocumentRegion` becomes a box column |
| Property | `project`, `project_alias`, `developer`, `plot`, `approval`, `approval_version`, `approved_unit_type`, `regulatory_notice`, `record_link` | `DeveloperAlias` shares one alias table; `ApprovedFloor` and `ApprovalCondition` start as JSON on the version |
| Investigation | existing `runs`, claims and evidence tables, `advertisement`, `human_review` | `EvidenceRelationship`, `EnforcementDecision` |

## Entity diagram

```mermaid
erDiagram
  ORGANISATION ||--o{ APP_USER : has
  ORGANISATION ||--o{ INVESTIGATION : owns
  JURISDICTION ||--o{ AUTHORITY : contains
  AUTHORITY ||--o{ LEGAL_INSTRUMENT : issues
  LEGAL_INSTRUMENT ||--o{ INSTRUMENT_VERSION : has
  INSTRUMENT_VERSION ||--o{ PROVISION : contains
  PROVISION ||--o{ LEGAL_REFERENCE : cites
  ACQUISITION_RUN ||--o{ SOURCE_DOCUMENT : fetched
  SOURCE_DOCUMENT ||--o{ SOURCE_PAGE : has
  SOURCE_PAGE ||--o{ EXTRACTED_FIELD : yields
  SOURCE_DOCUMENT ||--o| INSTRUMENT_VERSION : evidences
  SOURCE_DOCUMENT ||--o{ APPROVAL_VERSION : evidences
  PLOT ||--o{ APPROVAL : covers
  PROJECT ||--o{ PROJECT_ALIAS : known_as
  PROJECT ||--o{ APPROVAL : has
  DEVELOPER ||--o{ APPROVAL_VERSION : named_in
  APPROVAL ||--o{ APPROVAL_VERSION : revised_as
  APPROVAL_VERSION ||--o{ APPROVED_UNIT_TYPE : lists
  REGULATORY_NOTICE }o--o| PROJECT : names
  RECORD_LINK }o--|| APPROVAL : relates
  INVESTIGATION ||--o{ ATOMIC_CLAIM : splits
  INVESTIGATION ||--o| ADVERTISEMENT : reads
  ATOMIC_CLAIM ||--o{ EVIDENCE_SPAN : cites
  EVIDENCE_SPAN }o--|| SOURCE_PAGE : from
  ATOMIC_CLAIM ||--o{ HUMAN_REVIEW : checked_by
```

## Keys and rules

- UUID primary keys. Natural keys are unique constraints, not primary keys, because even full NOC numbers repeat.
- `source_document`: unique `sha256`. The same file at two addresses is one document with two `source_location` rows.
- `approval`: `file_no`, `adv_no`, `year`, `authority_id`. **Not unique.** A clash opens a review item.
- `approval_version`: `issued_on`, `kind` (original, revised, corrigendum), `supersedes_id`, `source_document_id`.
- `extracted_field`: value, printed text, page, box, method, tool version, `status` (machine, cross-checked, human verified). Only the last two can support a verdict.
- `record_link`: two records, relationship type, reason, decided by, decided at. Links can be withdrawn without losing data.

## Strategies

| Topic | Decision |
|---|---|
| Legal versions | One row per consolidated version with `valid_from`, `valid_to`, `source_kind` (gazette, unofficial). Retrieval takes the version in force on the claim date. If the date range is unknown, flag it |
| Provenance | Every fact leads to document, page, box, hash, source URL and time |
| Duplicates | Hash for files, keys for approvals, human confirmed links for projects |
| Files | Local disk in development, one private object store later. Database keeps the hash. Originals private, CNIC masked in derived text and images |
| Structured or vector? | Names, plots, numbers, dates, areas and prices use **SQL only**. Laws, conditions and notices use the existing hybrid search |
| pgvector | Keep 384 dimensions and the pinned local model. Add filters for domain, instrument and version |
| PostGIS | Not in the MVP. No sampled NOC contains coordinates |
| Legal graph | `legal_reference` table with type (cites, amends, made under, supersedes). The existing traversal can read it. No graph database |
| Audit | Keep append-only tables and triggers. Add actor and organisation |
| Freshness | `last_checked_at`, `last_changed_at`, page hash for each register page. Every report prints "register checked on" |
| Tenant safety | `organisation_id` on investigations, uploads and reviews, with row-level security. Public corpus is shared |

## Using the current database

- Migrations 0001 to 0004 stay untouched. New work starts at 0005 and only adds.
- `documents` gains a nullable `domain` and a generic `external_id`. CELEX stays for EU rows and becomes optional through a new constraint: required only when domain is `eu_ai_act`.
- `sections.kind` accepts new values through a new check constraint.
- Reference rules allow cross-document links for the new domain only.
- `runs.document_id` gives way to a `run_documents` join table. Old runs keep their single document.
- Verdict values stay. Status flags go to a new table.
- The 384-dimension vector table is reused.
- Existing rows and the EU snapshot check keep working inside the EU domain pack.
