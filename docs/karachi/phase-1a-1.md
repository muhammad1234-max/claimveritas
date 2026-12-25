# Phase 1A.1: coverage, data integrity and safe development

This phase added the official 2023 amendments, checks that find contradictions in the text, a public sources page, and a guard that keeps local work away from hosted databases. It follows [phase 1A](phase-1a-zoning-explorer.md).

| Document | What it covers |
|---|---|
| [Source coverage](source-coverage.md) | Documents used, what is covered, what was not found |
| [Regulatory validation](regulatory-validation.md) | The checks, conditions, and the disputed items |
| [Validation report](validation-report.md) | Every current finding, generated |
| [Local development](local-development.md) | Environments, setup and tests |
| [Draft request](authority-request-draft.md) | Unsent letter to the authorities |

## What changed

| Area | Change |
|---|---|
| Database choice | `CLAIMVERITAS_ENV` selects local, test, staging or production. The default is local, and a remote address is refused before connecting |
| Dataset | Version `2026.12.25-2`, schema 2. Replaced rows are kept and marked with the document that replaced them |
| New questions | Old City zone, what is behind the plot, and the widths of the streets behind and beside it |
| Conditions | Each printed condition now has a status, instead of only being shown |
| Validation | `zoning_db.py validate`. A blocking finding stops an import from going live |
| Sources page | `/karachi/sources`, with every count taken from the dataset |
| Interface text | Moved to `frontend/src/lib/strings.ts`, apart from printed values and quotations. Layout uses logical CSS, so a right-to-left language can be added later. Headlines, questions and explanations written by the API are still English in the backend |
| Migration | `0006_zoning_coverage`, additive |

## API

`GET /api/v1/karachi/zoning/sources` is new. It returns the counts, instruments and documents, open questions, searches, and jurisdictions.

`POST /api/v1/karachi/zoning/lookup` accepts new optional fields: `old_city_zone`, `rear_boundary`, `rear_street_width` and `side_street_width`. All street widths share `road_width_unit`. The answer adds `optional_information`, and each condition has `evaluation`, `status` and `missing`. The full contract is `contracts/openapi.json`.

## Before any deployment

Nothing was deployed. The live site still runs the earlier EU AI Act version.

1. Deploying replaces that site and its API. Old links such as `/workspace` and `/showcase` will return 404.
2. `backend/Railway.Dockerfile` migrates and imports on start, so deploying it changes the hosted database. Take a backup first.
3. The backend needs `CLAIMVERITAS_ENV=production` (the image sets it) and `DATABASE_URL` in the hosting settings.
4. Remove the old provider keys from the hosting settings. Nothing reads them.
5. Rolling back `0006` removes dataset versions in the new format. They can be imported again from the files.

## Known limits

- No lawyer has reviewed the rules, and one reader checked the transcriptions (twice, against page images).
- No complete list of amendments was found. Later files were searched by OCR only.
- The request limit is per server process and is not shared between instances.
- The page is in English only.
- The tables of the removed EU version remain in the database. Dropping them would delete saved runs, so it needs a separate decision.
