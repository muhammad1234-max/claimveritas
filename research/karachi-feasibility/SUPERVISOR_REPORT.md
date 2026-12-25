# Report to the supervisor: Phase 0, Karachi feasibility

Date: 2026-12-25. Repository commit `f7fb54a`, branch `codex/vercel-railway`. Research and planning only. No application code, corpus, evaluation data or migration was changed. Nothing was committed, pushed or deployed. No paid API or external model was used.

## 0. What changed after Phase 0 (read first)
Threems answered the open questions. **Users are the general public. There is no legal reviewer. The goal is real estate law, including zoning**, not only sale approvals. Threems will try to obtain papers I cannot reach.

- **Zoning is feasible for printed rules.** The Karachi regulations list 26 roads open for change of use, ban converting amenity plots, and set floors and floor area by plot type and size. 56 rules are in `zoning_rules.csv`, typed from page images.
- **Zoning is not feasible for a named plot.** I found no public record of each plot's zone or conversion approval. The user must supply plot type, size and road.
- **The rules may be out of date.** Press reports say a 2019 freeze on conversions was lifted on 28 August 2026, and that the 2020 master plan stays in force. I hold neither official paper. Answers must say "as printed".
- **The official text has faults.** The house plot table lacks rows for 200-399 and 500-999 square yards, and one height rule gives feet and metres that disagree.
- **Without a lawyer, the product shows law and does not interpret it.** Report 13 gives six rules for this. I still advise one lawyer's review before a wide launch.
- **34 more documents were collected**, including the Transfer of Property, Contract and Specific Relief Acts and the KDA Order 1957. Missing papers are in `14_DOCUMENTS_NEEDED.md`.

Counts in sections 4 and 5 describe the first pass.

## 1. Overall feasibility
Feasible for checking advertised facts against official sale approvals. Not feasible for legality, current validity, title or safety verdicts.

## 2. Official sources verified
SBCA sale NOC registers 2010-2026, housing registers 2021-2026, SBCA public notices, by-laws page, plan search and model agreement. Also Sindh Law Department gazettes, Sindh Judicial Academy texts, a Sindh High Court order, CCP guidelines and a performance audit of SBCA. SMPA, KDA, MDA, SEPA, cantonment and land record sources were identified, not inventoried.

## 3. Accessible property records
937 listings: 895 building and 42 housing. These are listings, not unique projects. Earlier counts for 2024 (8), 2025 (5) and 2026 (21 rows, 20 links) are confirmed. All 929 unique register links were requested once (headers only) on 2026-12-25: 916 answered, 13 returned HTTP 404.

## 4. Documents downloaded
83 of 85: 45 sale NOCs (2 more returned 404) and 38 laws, notices, forms and reports.

## 5. Documents extracted
Text was obtained from all 45 NOCs: 11 digital, 3 Word files, 31 scans by OCR. Fields were checked by eye on 12. Six full records were produced. Legal scans were OCRed only where needed.

## 6. OCR and tables (12 scans, 61 table rows, one annotator)
| | Tesseract | Tesseract, table lines removed | RapidOCR |
|---|---:|---:|---:|
| Unit areas | 23/61 | 53/61 | 61/61 |
| Unit prices | 26/61 | 49/61 | 60/61 |
| Handwritten NOC serial | 0/11 | not applicable | 8/11 |
| Seconds per page | 4 | 2 (crop) | 18 |

Rule-based fields on RapidOCR text: completion date 11/11, permit date 12/12, builder 11/12, plot 10/12 (2 wrong), issue date 8/12 (2 wrong). The rules were tuned on these files, so this is not a held-out score.

## 7. Legislation confirmed from text
SBCO 1979 (ss. 5, 6, 9, 12, 13, 19), KB&TPR 2002 chapter 5, Competition Act 2010 s.10, CCP guidelines 2023, Sindh Consumer Protection Act 2014 ss. 21-22, Registration Act 1908 ss. 17 and 49. Zoning provisions read later: KB&TPR 18-4 to 18-13, 25-2 to 25-6, KDA Order 1957 art. 40. No lawyer has reviewed any of it and none is planned.

## 8. Most reliable capabilities
NOC lookup, builder match, plot match, approval date, comparison of a supplied NOC with the published copy. Next: unit sizes, counts, prices and floors, once tables are human checked.

## 9. Unsupported
Current NOC validity, occupancy certificate, title, litigation-free claims, guaranteed possession, returns, fraud findings, safety scores.

## 10. Recommended MVP
Zoning rule lookup, project search, approval timeline, 19 typed checks (P0 claims), NOC comparison, SBCA warning check and a sourced report. No login. Threems checks conflicts by hand. Advertisement images come after the core works.

## 11. Architecture reuse
Keep: exact quote verification, rank fusion, traversal, strict schemas, immutable runs, LangGraph. Generalize: loading, storage, retrieval, citations. Isolate as a domain pack: EUR-Lex parser, CELEX, EU prompts, Article 12(1) renderer. Blocking assumptions: one document per run, 347-section limits, mandatory CELEX, whole-database snapshot check.

## 12. Stack
Current stack plus RapidOCR, pdfplumber, OpenCV and RapidFuzz. Local embeddings, Groq free tier. No PostGIS, graph database or paid OCR. PyMuPDF is AGPL or commercial, so a hosted product needs a licence decision or a replacement.

## 13. Biggest risks
False accusation, register gaps, unknown current status, OCR number errors, personal data in NOCs, unknown reuse terms, legal text versions.

## 14. First coding milestone
"Ask what the printed zoning rules say about my kind of plot, with the page shown." Domain pack interface, additive migration 0005, 56 zoning rules, one endpoint, one page. No model calls. EU tests must still pass. The project search with 937 listings follows as milestone two.

## 15. Deliverables
All in `research/karachi-feasibility/`: reports `01` to `14`, `zoning_rules.csv`, `zoning_claims.csv`, `README.md`, `source_registry.csv`, `document_manifest.json`, `extraction_results.csv`, `field_availability_matrix.csv`, `claim_verification_matrix.csv`, `sample_property_records.json`, `sample_evaluation_cases.json`, `research_scripts/`, `samples/`. The `samples` folder holds personal data and must stay out of git.

## 16. Human decisions needed
1. Show SBCA documents, or only link to them?
2. PyMuPDF licence: accept, buy or replace?
3. Keep the EU AI Act product online beside this one?

## Direct answers
- **Credible platform with public data?** Yes, if it reports evidence and gaps and does not judge legality.
- **Implement now?** Zoning rule lookup, register search, NOC lookup, builder, plot and date checks, approval timeline, warning list check, buyer checklist.
- **Needs more data?** Current zoning notices, the approved master plan map, live status, occupancy certificates, SEPA approvals, SMPA and MDA records, cantonment projects, Urdu advertisements.
- **Deterministic claims?** NOC number, issue date, approval before advertisement, builder, licence number, plot, project name. After verified extraction: floors, units, sizes, prices, completion date.
- **Strongest MVP?** Paste an advertisement's claims and get each one checked against the scanned approval, with the exact spot on the page, across renames and revisions.
- **Different from a legal RAG chatbot?** It decides facts with typed comparisons on structured government records, follows a project through renames, shows conflicts between official records, and abstains by rule. A chatbot only finds similar text.

## Findings that should change your plan
1. **The register is probably incomplete.** Serials run to 119 in 2025-26, and 30 are listed.
2. **NOC numbers are not unique.** 12 repeat, 8 of them on two different projects. The Adv serial repeats in 85 cases.
3. **Projects are renamed.** Three Naya Nazimabad apartments became Globe Residency under a new builder.
4. **Official records conflict.** Danish Park View-II has a 2017 NOC row and also appears in a "no NOC granted" notice. The plots may differ.
5. **Text similarity is unsafe for plots.** 494 "similar" address pairs were mostly different plots.
6. **Regulation 5-1.28** requires a revised NOC when price, floors, area, name or builder change. That makes a mismatch check meaningful. Its legal effect needs review.

## Suggested improvements to your plan
1. Reduce nine verdicts to **four verdicts plus status flags**. A claim can be contradicted and also need review.
2. Build the **zoning lookup first, then the register search**, with a thin architecture change. Both work without model calls.
3. **Leave out organisations, roles and login.** Users are the public. Add request limits, no stored uploads and a "report a mistake" button instead.
4. Add a **personal data rule**: mask CNIC numbers at ingestion and never republish source files without permission.
5. Start **evaluation in Phase 2** and test the live free setup. Current published scores come from another provider.
6. Make **false accusation rate** the main release gate.
7. Move **advertisement images after** the core checks, and first collect permitted sample ads in English and Urdu.
8. Write to SBCA about **reuse terms, missing serials and a status list**.
9. Send **one milestone per prompt** with acceptance tests and a list of files that may change. The Phase 0 prompt combined 18 sections.

## Proposed next prompt
> Phase 1A. Goal: a member of the public can ask what the printed Karachi zoning rules say about their kind of plot, and see the official page. Work on a new branch. Add a domain pack interface with `eu_ai_act` (behaviour unchanged) and `karachi_property`. Add only additive migration 0005 with authorities, legal instruments, instrument versions, rules, source documents and pages. Load the 56 rows of `zoning_rules.csv` with regulation number, PDF page and "as printed" status. Inputs: area authority, plot type, plot size, road, intended use. No login and no language model calls. Acceptance: all existing tests pass; an amenity plot asked about shops returns regulation 18-4.1.1; a 200 square yard commercial plot returns G+3 from page 344; a 250 square yard house plot says the printed table has no row and does not guess; a declared road match shows its limits and says approval is still needed; cantonment and DHA plots say other by-laws apply; every answer shows source, page, date checked and the reported 2026 changes; no answer says legal, illegal, safe or approved. Do not deploy. Finish with a report covering files changed, tests run with output, deviations and open questions.
>
> Phase 1B follows: load the 937 SBCA listings, exact plot key and project search with proof.
