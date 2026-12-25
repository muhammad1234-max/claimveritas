# Document extraction report

## Sample

47 sale NOC files were requested and 45 arrived. Two official links returned HTTP 404. The 45 files cover 2010 to 2026, many developers and districts, buildings and plot schemes, revised NOCs and one corrigendum. Another 38 laws, notices, forms and reports were downloaded. All 85 entries are in `document_manifest.json` with SHA-256, source and page count.

| Period | Format | Files | Text |
|---|---|---:|---|
| 2010-2012 | Word 97 `.doc` | 3 | Readable, layout lost |
| 2013-2018 | Digital PDF | 11 | Clean text layer |
| 2019-2026 | Scanned PDF | 31 | No usable text. One file has a scanner text layer with a **wrong NOC number** (449 instead of 114) |

So every recent document needs OCR. This is the most important technical finding.

## How accuracy was measured

I read 12 scanned NOCs by eye from the rendered page and wrote down header fields and 61 unit-table rows (`samples/reference_annotations.json`). A header value counts only if the exact value appears in the OCR text. A table row counts only if both area and price are exact and on one line. **Limits:** one annotator, no second reader, 12 documents, not a random sample. These are counts for this sample, not accuracy claims for the product.

## OCR results

| Check | Tesseract 200 dpi | Tesseract 300 dpi, table lines removed | RapidOCR 200 dpi |
|---|---:|---:|---:|
| Project name | 12/12 | table only | 12/12 |
| Builder | 10/12 | | 12/12 |
| Licence number | 8/8 | | 7/8 |
| Completion date | 9/11 | | 11/11 |
| Plot | 11/12 | | 12/12 |
| Permit date | 11/12 | | 12/12 |
| Plot area | 9/9 | | 9/9 |
| **Handwritten Adv number** | **0/11** | | **8/11** |
| **Issue date with handwritten day** | **4/12** | | **8/12** |
| Table: unit area | 23/61 | 53/61 | 61/61 |
| Table: price | 26/61 | 49/61 | 60/61 |
| Table: area and price on one line | 19/61 | 46/61 | 52/61 |
| Median time per page | 4.4 s | about 2 s for the table crop | 18 s |

- RapidOCR is free, open source and ran on this CPU without a GPU. It is the best tool tested.
- Rows missed by RapidOCR are mostly a line-grouping issue in my test script, because the digits themselves were read (61 areas, 60 prices).
- **Handwriting stays unsafe.** NOC number and issue date must be checked against the register row, which holds the same values in typed form.
- Character error rate was not measured because no full-page transcription exists.

## Rule-based field extraction

Plain regular expressions on RapidOCR text gave, for the same 12 documents:

| Field | Exact | Wrong value | Missing |
|---|---:|---:|---:|
| Project name | 11/12 | 0 | 1 |
| Builder | 11/12 | 1 | 0 |
| Licence number | 7/8 | 0 | 1 |
| Completion date | 11/11 | 0 | 0 |
| Permit date | 12/12 | 0 | 0 |
| Plot | 10/12 | 2 | 0 |
| Plot area | 8/9 | 0 | 1 |
| Issue date | 8/12 | 2 | 2 |

The rules were tuned while looking at these documents, so expect lower results on new files. A wrong value is worse than a missing one. In one case the rule picked the builder's office plot instead of the project plot. That is why each field needs a register cross-check or a human check. Presence by field across all 45 files is in `field_availability_matrix.csv`.

## Digital PDFs

PyMuPDF, pdfplumber and pypdf returned the same word counts on digital NOCs. PyMuPDF took about 0.02 to 0.04 seconds per file, pypdf about 0.2 and pdfplumber about 0.7. pdfplumber found both tables on each digital NOC tested.

## Errors that exist in the official papers

Keep the printed value and add a flag. Never correct silently.

- One Victoria: "Sq. Yds." printed for two unit types where "Sq.ft" is used elsewhere.
- Nasla Tower: text says floors to the 13th, table goes to the 15th.
- Gulshan-e-Shafi Hakim: a letter dated 31-02-2025.
- Prices use both lakh (4,24,65,000) and Western (22,398,000) grouping.

## Not tested

PaddleOCR directly, Docling, EasyOCR, cloud OCR and vision models. The first three were skipped because the machine has 8 GB of memory and little free. Cloud services were ruled out by your brief. Urdu OCR was not tested because no Urdu document was in the sample. **Advertisements were not tested at all**, and they are likely to be harder, with Urdu, logos and stylised text.

## Recommended pipeline

1. Hash, store and record the source. Mask CNIC numbers in derived text.
2. If the file has a real digital text layer, use PyMuPDF and pdfplumber. Ignore scanner text layers.
3. Otherwise run RapidOCR at 200 dpi. Keep word boxes.
4. Rebuild tables from box positions. Check that row totals and price per square foot are plausible.
5. Run typed field rules. Store value, printed text, page, box and method.
6. Cross-check number and date with the register row.
7. Send mismatches, handwriting and failed checks to a person.
