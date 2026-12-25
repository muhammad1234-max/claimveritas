# Karachi feasibility research (Phase 0)

Research only. Nothing in the application, its corpus, evaluations or migrations was changed. Data accessed on 2026-12-25.

Start with `01_EXECUTIVE_SUMMARY.md`, then `SUPERVISOR_REPORT.md`.

| File | Content |
|---|---|
| `01` to `12` `.md` | Reports |
| `13_ZONING_AND_LAND_USE_LAW.md` | Zoning rules and design changes for public users |
| `14_DOCUMENTS_NEEDED.md` | Papers Threems can try to get, and where |
| `zoning_rules.csv`, `zoning_claims.csv` | 56 printed rules and 14 claim types |
| `source_registry.csv` | Sources, coverage, access, limits |
| `document_manifest.json` | Each requested file: URL, hash, size, pages, extraction and check status |
| `extraction_results.csv` | One row per downloaded file |
| `field_availability_matrix.csv` | How often each field was found, by document period |
| `claim_verification_matrix.csv` | 41 claim types |
| `sample_property_records.json` | Six records with source text, page and box |
| `sample_evaluation_cases.json` | Ten illustrative cases, unreviewed |
| `research_scripts/` | Numbered scripts |
| `samples/` | Downloads and intermediate results. **Contains personal data (names, CNIC numbers). Do not commit or share** |

## Reproduce

Python 3.13, from this folder. Everything runs locally without API keys.

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install pymupdf pdfplumber pypdf rapidfuzz olefile rapidocr onnxruntime opencv-python-headless
```

1. `01`, `02` crawl and parse the registers. `03`, `04` download samples. `16` checks register links.
2. `05` tests text layers. `06` runs Tesseract (put `eng.traineddata` from tessdata_fast in `samples/tessdata`). `08` tests table line removal. `13` runs RapidOCR.
3. `09`, `10` OCR legal texts.
4. `07` scores OCR. `11` extracts fields and `12` scores them against `samples/reference_annotations.json`.
5. `14`, `15` test entity matching.
6. `17` to `23` write the deliverables.

Crawling scripts wait between requests. Please keep that. Register counts will change as SBCA updates its pages.
