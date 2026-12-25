# Risks and limitations

## Main risks

| Risk | Why it is real | Response |
|---|---|---|
| Wrongly accusing a developer | Register gaps, OCR errors, renamed projects and two official records that conflict | Never conclude from absence. Human check before a contradiction leaves the system. Neutral wording |
| Register is incomplete | Up to serial 119 in 2025-26 with 30 listed | Show the check date and the known gap. Ask SBCA |
| Status after issue is unknown | No public list of cancelled NOCs or occupancy certificates. Nasla Tower is still listed | Never say "valid". Say "issued on" |
| OCR changes a number | Tesseract read none of 11 handwritten serials correctly. The best tool read 8 | Register cross-check, human check |
| Law changes | Press reports two regulation changes missing from the SBCA page. A 2026 court order concerns missing rules | Version dates, legal review, watch the page |
| Personal data | NOCs show names and CNIC numbers | Mask at ingestion, private storage, no republishing |
| Reuse terms unknown | No terms found on the SBCA site | Link to the official file. Write to SBCA before launch |
| Source site changes or fails | `robots.txt` returns an error, and some official links are dead (see report 04) | Keep hashed copies, alert on layout change |
| Free tier limits | Daily token and request caps, no uptime promise | Few model calls, provider interface, show delays |
| Public users' text on a free model API | Users may paste personal data | Mask, send little, keep no uploads |
| Software licence | PyMuPDF is AGPL or commercial | Decide before Phase 2 |
| Users treat a report as legal advice | Property purchase is high value | Show official text and page, state limits, no score, name the office to ask |
| Zoning answer is out of date | Press reports major changes in 2025 and 2026. The official papers are not held | Say "as printed", show later events, obtain documents 1 to 3 in report 14 |
| No legal reviewer | A public user may rely on a wrong reading | Rules in report 13. One review before a wide launch is still advised |

## What this research did not do

- **No lawyer reviewed anything.** Points marked "requires legal review" are open.
- OCR and field results come from 12 documents, one reader and rules tuned on those documents.
- 45 of about 937 listings were opened. The rest were read only as register rows.
- KB&TPR 2002: OCR text exists for 388 of 390 pages. Only chapter 5 and the zoning rules in report 13 were read closely.
- Property Acts added late were downloaded, and mostly not read.
- No advertisement, Urdu text, map or building plan was tested.
- SMPA, KDA, MDA, LDA, SEPA, cantonment boards and land record sites were not inventoried. Two did not respond and one refused automated access.
- The approved building plan lists were not collected, because they contain owner names.
- Court events on Nasla Tower and land conversion come from press reports.
- Unique project and builder counts are estimates from name cleaning.

## Decisions only people can make

1. May the product store and show SBCA documents, or only link to them?
2. Legal reviewer: answered, none.
3. Customers: answered, the general public.
4. Is PyMuPDF's licence acceptable?
5. Does the EU AI Act product stay online beside this one?
