# Regulatory validation

`scripts/zoning_db.py validate` looks for places where the zoning dataset, or the law it copies, does not add up. It never corrects a value.

```powershell
backend\.venv\Scripts\python scripts\zoning_db.py validate --report report.md --json report.json
```

Add `--documents <folder>` to compare downloaded PDFs with their recorded fingerprints. The exit code is 0 when nothing blocks, 1 when the files are refused, and 2 when a finding blocks or a record is quarantined.

The current output is in [validation-report.md](validation-report.md). A test fails if that file no longer matches the data.

## Severity

| Severity | Meaning | Effect |
|---|---|---|
| `BLOCKING` | The data cannot be trusted as entered: rows that overlap without a reason, an unreachable rule, a unit mismatch nobody has reviewed, a wrong date order | The import does not activate the version |
| `WARNING` | The official text is contradictory, unclear or missing, and a person has recorded that | Lookups that depend on it give no answer |
| `INFORMATIONAL` | Printed that way, or about replaced text | None |

A finding stops being blocking when a reviewed note records it. The note must describe the problem. It does not hide the finding.

## What is checked

| Group | Finding types |
|---|---|
| Ranges | `MISSING_RANGE`, `OVERLAPPING_RANGE`, `DUPLICATE_RANGE`, `UNREACHABLE_RULE`, `AMBIGUOUS_BOUNDARY`, `BOUNDARY_NOT_COVERED`, `FRACTIONAL_STEP`, `RANGE_STARTS_ABOVE_ZERO`, `CONDITIONAL_OVERLAP` |
| Measurements | `UNIT_CONFLICT`, `UNREADABLE_MEASUREMENT` |
| Conflicts | `FAR_CONFLICT`, `SOURCE_CONFLICT`, `UNCLEAR_TEXT`, `SOURCE_TEXT_MISSING`, `NOTE_PRINTS_OTHER_RATIO`, `JURISDICTION_CONFLICT`, `DUPLICATE_REFERENCE`, `ROAD_NAME_CONFLICT` |
| Provenance | `DUPLICATE_DOCUMENT`, `UNOFFICIAL_SOURCE`, `DOCUMENT_NOT_CITED`, `PUBLICATION_DATE_UNKNOWN`, `INVALID_DATE`, `INVALID_INTERVAL`, `EFFECTIVE_DATE_NOT_STATED`, `FINGERPRINT_CHANGED`, `INSTRUMENT_UNAVAILABLE`, `INVALID_RECORD` |

Conversions use exact factors: 1 sq yd = 0.83612736 m², 1 ft = 0.3048 m. A printed pair is a conflict when the two figures differ by more than 1% for areas or 3% for lengths. These limits only allow for rounding in the printed tables. They have no legal meaning.

## Conditions

Each printed condition has one class. The lookup reports one status for it.

| Class | How it is handled |
|---|---|
| `DETERMINISTIC` | Compared with the size and type already given |
| `NEEDS_USER_INPUT` | Compared if the person answered, otherwise the page asks |
| `NEEDS_OFFICIAL_RECORD` | Never settled by an answer. Only the authority can confirm it |
| `LEGAL_INTERPRETATION` | Shown, never evaluated |
| `REFERENCE_ONLY` | Shown for context |

Statuses are `SATISFIED`, `NOT_SATISFIED`, `NOT_EVALUATED`, `MORE_INFORMATION_REQUIRED` and `AUTHORITY_CONFIRMATION_REQUIRED`. An unanswered question is never treated as yes or no.

A condition can hold only a number range or a list of allowed answers. The source text itself is never parsed or run.

## The items from the Phase 1A.1 review

| Item | On the page | Result | What a lookup does |
|---|---|---|---|
| Industrial row 1, 25-6, PDF 349, printed 347 | 1100 sq yd and 460 m² | **Unresolved.** The copy is accurate and no correction was found. 460 m² is about 550 sq yd | About 550 to 1100 sq yd: shows both, gives no figure |
| Houses from 400 sq yd, 25-2.1, PDF 341, printed 339 | 400 sq yd and 366 m² | **Resolved.** The amendment of 5 June 2023 prints 336 m² in a new table. The old row is kept as history | Uses the 2023 row |
| Houses 200-399 and 500-999 sq yd, 25-2.1 | No rows in the scan | **Resolved.** The same 2023 table prints them | Uses the 2023 rows |
| Education and health, 25-5.2, PDF 348, printed 346 | Row 1:5.5, note 1:6 | **Unresolved.** Both come from the June 2019 amendment | 2000 sq yd and above: shows both, gives no figure |
| Road 20, 18-13.1, page 264 | “Nishtar Road i.e. Dhoraji Road” | **Unresolved.** 25-9.6.11 prints “Nishtar Road (Lawrence Road)” | Asks which road is meant and flags it for review |
| House height up to 399 sq yd, 25-2.2.2, PDF 342, printed 340-341 | 25 ft and 10.66 m | **Unresolved.** SBCA's copy of the 2005 amendment prints 35 ft and 10.66 m. A secondary source suggests a 2017 change to the feet only | Shows both, gives no figure |

Two more were found in this phase. On Old City roads wider than 30 ft (houses) or 10 m (commercial), clauses 25-9.6.6 and 25-9.6.7 point to the general open space tables, while the later Old City tables print their own. Those lookups show the zone ratio and return a conflict for open space.
