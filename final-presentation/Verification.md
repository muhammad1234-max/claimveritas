# Presentation verification

Verified on 5 December 2026, Asia/Karachi. Scope: the presentation delivery only. Evaluated application checkpoint 62e64cf and showcase source checkpoint bf0fcc0 are preserved.

## Actual results

| Check | Result |
|---|---|
| Final PowerPoint package | 23 slides, 16:9 (13⅓ × 7½ inches), approximately 1.01 MB |
| Main sequence / viva | 14 main slides; slides 15–23 hidden for optional Q&A |
| Main delivery plan | 565 seconds (9 min 25 s), excluding browser demo and questions |
| Native speaker notes | All 23 contain Notes, conversational cues and Sources; native bullets and section spacing checked |
| Editable structure | 296 text bodies, native diagrams/connectors, 6 tables, 1 native chart and its embedded editable workbook |
| Embedded screenshots | Two genuine browser-image crops in the deck; full originals retained in assets/ |
| Package/relationship validation | Pass, no findings |
| Layout/font checks | Pass, no findings/warnings; Arial throughout, whole/half-point sizes |
| Native chart and data | Pass; actual counts 1/9/20, data labels, cached values, workbook ranges and source note verified |
| Saved PPTX re-import | First-party Artifact Tool import passed with all 23 slides |
| Exported-deck render | All 23 slides re-rendered from final PPTX; pixel-identical to the inspected authored previews |
| Visual inspection | Every slide inspected individually; contact sheet inspected for consistency; wrapped headings and screenshot/footer clearance corrected |
| PDF backup | 23 pages, 16:9; key pages additionally rendered through PyMuPDF; image-based visual backup includes all viva slides |
| Source locators | Every slide's repository source path exists |
| Measured source bindings | All four admission-v3 input artifact SHA-256 hashes match facts.json |
| Hyperlinks | Three proper external relationships: two local showcase links and one official EUR-Lex Annex IV link |
| Credential scan | No matching API-key/private-key signatures in presentation output and embedded XML |
| Application/data changes | None; no inference, benchmark, migration, source or database writes |

The source links are encoded correctly. The localhost links require a running application and the EUR-Lex link requires internet. This check does not claim the evaluator's network is available.

## Native PowerPoint limitation

PowerPoint 2016 was discovered locally, but the Computer Use launch operation stalled and returned an expired-continuation error. **Opening, editing and slideshow playback in Microsoft PowerPoint were not directly verified.** The package passed OOXML checks, retained native editable objects and re-imported/rendered successfully with the first-party presentation tool. Check F5 playback and Edit Data in PowerPoint before the classroom presentation. No repair prompt was observed or accepted, and no successful native playback is claimed.

The bundled vector-PDF export could not complete because its font worker was unavailable. The delivered PDF instead embeds the inspected slide renders with ReportLab; it is portable and visually faithful, but its slide text is not independently selectable/searchable. The PPTX remains the editable master.

## Numerical and methodology checks

- Final cohort only: 20 completed, zero failures, 15/20 agreement, 15/15 hit@5, 30/30 quotations, 106/106 tools, 2/5 insufficient recall.
- Macro/micro retrieval recall: 85.6% / 77.3%; median/p95 latency: 25.371 s / 35.993 s.
- 64 requests; 63,889 total tokens; 2,504 reasoning tokens included in output. Historical standard usage estimate: $0.180826; conservative settled reservation: $0.352600. Neither figure is a current-price quotation or a new spending grant.
- Strict necessary multi-hop evidence coverage remains 0/5; multi-hop verdict agreement is a separate 3/5 measure.
- Exploratory AI references are not human-validated gold. Reported reviewer lineage includes Gemini for 17 second-track cases and Claude for three revisions; the model/context identities are not independently authenticated.
- Earlier 1/20 and 9/20 observations are separate versions. Their generic reliability fixes and resulting development exposure are disclosed.

The full prior 786-test project regression is historical accepted evidence. It was not rerun or presented as a new test result for this presentation-only task. No paid API calls, new benchmark execution, GitHub push or CI changes were made.

## Final file checksums

PPTX SHA-256: f031c2f296493846cc43b70d0125ab080bcd59e33ae6e02120db443aa92022b7

The individual file manifest in delivery-checksums.json covers the delivered presentation, PDF, scripts, runbook, sources, assets and previews. The private detailed validator receipt remains under tmp/final-presentation-build and is not a submission artifact.
