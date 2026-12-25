# Document acquisition

461 of 465 registered documents are stored (430 MB). Downloads were slow and spaced out. No login, CAPTCHA or block was bypassed.

| Outcome | Documents |
|---|---|
| ACQUIRED | 461 |
| FAILED | 4 |

## Not stored

| Document | Address | Error |
|---|---|---|
| coastal-1994-am-2018 | https://www.sindhlaws.gov.pk/setup/publications_SindhCode/PUB-NEW-26-000121.pdf | HTTP 404 |
| firo-rules-2018 | https://sja.gos.pk/assets/Updated_Laws/SFIRO%20Rules,2018.docx | HTTP 404 |
| registration-sindh-am-2026 | https://www.sindhlaws.gov.pk/setup/publications_SindhCode/PUB-NEW-26-000124.pdf | HTTP 404 |
| shc-ii-a-13-2011 | https://caselaw.shc.gov.pk/caselaw/view-file/OTc5OTJjZm1zLWRjODM= | CorpusError: The file type is not recognised |

## Stored but not readable

`slga-2013-am-2014`. The 2014 local government amendment is a damaged PDF.

## Sites that refused automated access

- `supremecourt.gov.pk`, `excise.gos.pk` and `mlc.gov.pk` answered HTTP 403.
- `bor.sindh.gov.pk` law files lead to a login page.
- `cbc.gov.pk`, the other cantonment sites, `skaa` and `epasindh` did not connect.
- `sindhzameen.gos.pk` timed out.

They were not tried again after that. [Missing documents](13_MISSING_DOCUMENTS.md) gives the lawful route for each.

## Storage

Raw files and full text stay in `data/raw/legal_corpus/`, which Git ignores. The repository holds only addresses, fingerprints, offsets, headings and status. Each file is stored under its SHA-256, so a changed file never overwrites an old one.


_Numbers come from dataset `2026.12.25-1` (`46e383e0bdfc2333`), built on 25 December 2026._
