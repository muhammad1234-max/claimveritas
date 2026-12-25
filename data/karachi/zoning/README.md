# Karachi zoning dataset

Facts and short quotations from the *Karachi Building and Town Planning Regulations, 2002*, as printed in the scan on SBCA's website and in the Sindh Government Gazette. The PDFs are not stored here.

| File | Holds |
|---|---|
| `sources.json` | Authorities, the instrument, its versions, six document fingerprints, verified pages, press notices, and the record of every document searched for |
| `rules.json` | 129 rules. 19 of them were replaced by a 2023 amendment and are kept as history |
| `roads.json` | The 26 roads printed in regulation 18-13.1 |
| `dataset_manifest.json` | Version, counts, file hashes, and the Phase 0 reconciliation |

See [source coverage](../../../docs/karachi/source-coverage.md) for the documents and [regulatory validation](../../../docs/karachi/regulatory-validation.md) for the checks.

## How each value was checked

Every value was read from the rendered image of the page it cites on 25 December 2026. OCR text was used only to find pages. `pdf_page` counts from the start of the file, and `printed_page` is the number in the book. They differ because the scan repeats some pages.

`verification_status` is about the copying. `applicability_status` is about the law, and is `CURRENT_STATUS_UNCONFIRMED` for every rule, because no complete list of amendments was found.

| Status | Meaning |
|---|---|
| `VERIFIED_TRANSCRIPTION` | Matches the page |
| `SOURCE_CONFLICT` | Matches the page, but the page prints values that disagree |
| `INCOMPLETE_SOURCE` | The page has no row for this case |
| `REQUIRES_REVIEW` | Matches the page, but the wording is unclear |
| `REFERENCE_ONLY` | Shown for context, never evaluated |

A blank cell is `null`. It never means zero or “no limit”.

## The 56 Phase 0 rows

All 56 are imported. `phase0_row` is the zero-based data row in Phase 0's `zoning_rules.csv`.

| Group | Rows | Verified | Conflict | Review |
|---|---|---|---|---|
| Declared roads, 18-13.1 | 26 | 25 | 0 | 1 |
| Commercial, 25-3.1 | 9 | 9 | 0 | 0 |
| Houses, 25-2.1 | 6 | 5 | 1 | 0 |
| Flat sites, 25-4 | 2 | 2 | 0 | 0 |
| Amenity, 25-5.1 | 2 | 2 | 0 | 0 |
| Industrial, 25-6 | 6 | 4 | 2 | 0 |
| Education and health, 25-5.2 | 5 | 4 | 0 | 1 |
| **Total** | **56** | **51** | **3** | **2** |

## Differences from Phase 0

These describe the scanned book. The 2023 amendments replaced the rows in points 1, 3 and 7. The old rows stay in the data as history.

The Phase 0 files were not edited. These points were corrected or added here.

1. **Commercial arcade.** Phase 0 put the “Minimum Arcade” column under front setback. It is stored as an arcade.
2. **Industrial row 1.** The cell prints 1100 sq yd and 460 m². 460 m² is about 550 sq yd. Plots from about 550 to 1100 sq yd return a conflict.
3. **House row 400-499.** The cell prints 400 sq yd and 366 m². 366 m² is about 438 sq yd. Printed pages 341 and 361 give 336 m² for 400 sq yd. Plots from 400 to about 438 sq yd return a conflict.
4. **Education and health, 2000 sq yd and above.** The row prints 1:5.5 and a note on the same page prints 1:6. The activity wording is also unclear.
5. **Road 8.** Phase 0 left out two landmarks. They are restored.
6. **Road 20.** The list prints “Nishtar Road i.e. Dhoraji Road”. Regulation 25-9.6.11 prints “Nishtar Road (Lawrence Road)” in Garden East. These may be different roads.
7. **Flat sites.** The table covers less than and more than half an acre, but not exactly half an acre.
8. **Category G and H house plots** overlap the general rows. Both rules are shown.
9. **House height up to 399 sq yd** prints 25 ft and 10.66 m as one limit. Phase 0 reported this, and it is confirmed.

## Changing the data

Edit the files, give `dataset_version` a new value, update the hashes in the manifest, then run:

```powershell
python scripts/zoning_db.py validate --report docs/karachi/validation-report.md
python scripts/zoning_db.py import
```

The importer refuses changed content under an old version. A new version is stored beside the old one with a list of what changed. Hashes are of the file text with LF line endings.
