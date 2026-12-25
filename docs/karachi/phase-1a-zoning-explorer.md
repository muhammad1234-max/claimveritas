# Phase 1A: Karachi Zoning Explorer

> Updated for [phase 1A.1](phase-1a-1.md), which added documents, areas and conditions.

A public page at `/karachi/zoning`, which is also the home page. A person describes a plot from its property papers and sees what the Karachi Building and Town Planning Regulations, 2002 print for it, with the page to check. It needs no login, API key or language model.

It does not approve a plan, confirm ownership, or say what a plot is officially designated for.

## How it fits together

```text
/karachi/zoning  ->  Next.js proxy  ->  FastAPI domain_routes  ->  ZoningService
                                                                      |
data/karachi/zoning  ->  scripts/zoning_db.py  ->  PostgreSQL  ->  evaluator
```

| Part | Where |
|---|---|
| Domain contract and registry | `backend/app/domains/base.py`, `registry.py` |
| Request and response contract | `backend/app/domains/karachi_property/schemas.py` |
| Records, importer, repository | `backend/app/domains/karachi_property/zoning/` |
| Lookup rules | `zoning/evaluator.py`, `roads.py`, `citations.py` |
| Routes and request limit | `backend/app/api/domain_routes.py` |
| Migration | `backend/app/db/migrations/versions/0005_karachi_zoning.py` |
| Page | `frontend/src/app/karachi/zoning/`, `frontend/src/components/zoning/`, `frontend/src/lib/zoning.ts` |

The evaluator is a pure function of the request and one dataset version.

### The EU AI Act version was removed

The project now holds Karachi property law only. The EU corpus, claim workflow, retrieval, model providers, evaluation code, pages and API routes were deleted. The code remains in Git history up to `f7fb54a`.

Migrations 0001 to 0004 stay, because existing databases need them to reach 0005. They create tables that nothing uses. Dropping those tables would delete saved runs, so it is a separate decision.

## Dataset

See [the dataset README](../../data/karachi/zoning/README.md) for the source, the checking method, all 56 Phase 0 rows, and the differences found.

The official documents are listed in [source coverage](source-coverage.md). The dataset stores the SHA-256 of each copy that was read.

## Outcomes

| Outcome | Meaning |
|---|---|
| `RULE_FOUND` | Printed rules match. Several rules can appear when they work together |
| `MULTIPLE_RULES_FOUND` | Rules overlap and the document does not say which wins |
| `MORE_INFORMATION_REQUIRED` | An answer is missing, or a road name is ambiguous |
| `NO_MATCHING_RULE` | The verified clauses do not cover the case |
| `SOURCE_GAP` | The table has no row for this size |
| `SOURCE_CONFLICT` | The page prints values that disagree. Both are shown |
| `OUTSIDE_JURISDICTION` | Cantonment boards and SITE |
| `OUTSIDE_COVERAGE` | DHA, other agencies, High Density Zones other than Clifton, and heights for plots that are not houses |

### Rules the evaluator follows

- Areas are converted with exact decimals: 1 sq yd = 9 sq ft = 0.83612736 sq m. Matching uses the exact value, and only the displayed value is rounded.
- Boundaries are applied as printed. A size between two rows, such as 120.5 sq yd, is a gap.
- No buildable area is calculated. Regulation 2-55 leaves some spaces out of floor area, and allotment conditions can change the ratio.
- Road names match only by documented spelling. Partial or ambiguous names return choices.
- Press reports are stored apart from rules and can never be marked operative.

## API

| Method | Path |
|---|---|
| GET | `/api/v1/health` |
| GET | `/api/v1/ready` |
| GET | `/api/v1/domains` |
| GET | `/api/v1/karachi/zoning/options` |
| POST | `/api/v1/karachi/zoning/lookup` |
| GET | `/api/v1/karachi/zoning/rules/{rule_id}` |
| GET | `/api/v1/karachi/zoning/sources` |
| GET | `/api/v1/karachi/zoning/sources/{source_id}` |

Request:

```json
{
  "investigation": "building_limits",
  "authority": "sbca",
  "special_area": "none",
  "classification": "commercial",
  "plot_area": "200",
  "plot_area_unit": "sq_yd"
}
```

Shortened response:

```json
{
  "outcome": "RULE_FOUND",
  "headline": "A printed rule was found for a commercial plot of 200 sq yd.",
  "flags": ["AS_PRINTED", "CURRENT_STATUS_UNCONFIRMED", "AMENDMENT_INFORMATION_MISSING",
            "AUTHORITY_CONFIRMATION_REQUIRED", "USER_DECLARED_CLASSIFICATION"],
  "matching_rules": [{
    "id": "kbtpr-2023-25-3.1-121-299",
    "role": "APPLIES",
    "values": [{"key": "floors", "label": "Maximum floors", "printed": "G+4"}],
    "not_printed": ["floor area ratio", "footprint"],
    "citation": {"regulation": "25-3.1", "printed_page": "352", "pdf_page": 5}
  }]
}
```

Errors use the shape `{"error": {"code", "message"}}` and never repeat the input. Lookups are not stored or logged. The limit is 240 lookups a minute for each server process, not for each visitor, because the proxy hides visitor addresses.

## Setup, tests, limits and open questions

- [Local development](local-development.md) for setup and tests
- [Phase 1A.1](phase-1a-1.md) for deployment notes and known limits
- [Regulatory validation](regulatory-validation.md) for the open questions about the text
