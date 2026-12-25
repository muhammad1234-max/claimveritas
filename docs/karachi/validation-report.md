# Validation report for dataset 2026.12.25-2

Written by `scripts/zoning_db.py validate`. Do not edit it by hand.

| Severity | Findings |
|---|---|
| Blocking | 0 |
| Warning | 16 |
| Informational | 24 |

## Blocking

None.

## Warning

### `far-conflict:kbtpr-25-5.2-2000-plus:far`

The row prints 1:5.5. Note 1 on the same page prints 1:6 for chartered universities, and for institutes and hospitals on 2000 sq yd plots meant for education, health or commercial purpose. Both came from the amendment of 13 June 2019. The document does not say which ratio applies to a residential plot allowed for this use.

- Printed: 1:5.5 · 1:6
- Source: 25-5.2 page 346 (PDF 348, `kbtpr-2002-sbca-scan`)
- Found by: reviewed annotation
- Next step: Ask the authority in writing which printed value is correct.

### `instrument-unavailable:acq-hdz-2013`

High Density Zones notification, 29 March 2013: The official text was not found on the authority's site or by web search. Only later amendments to regulation 25-16 were found.

- Printed: SBCA/DG/SBCA/2013/65
- Found by: automatic
- Next step: Request a copy from: Sindh High Density Development Board.

### `instrument-unavailable:acq-ksdp-2020`

Karachi Strategic Development Plan 2020, final notified text: Only a draft of January 2007 was found. News reports say a court treats the 2020 plan as in force until a new one is notified.

- Found by: automatic
- Next step: Request a copy from: Sindh Master Plan Authority.

### `instrument-unavailable:acq-road-list`

Current list of declared commercial roads: The official text was not found on the authority's site or by web search. The printed list of 26 roads dates from 2016.

- Found by: automatic
- Next step: Request a copy from: Sindh Master Plan Authority.

### `instrument-unavailable:acq-sbca-2019-01`

Freeze on change of land use, 24 January 2019: The official text was not found on the authority's site or by web search. The number comes from news reports.

- Printed: SBCA/PS-CE/2019/01
- Found by: automatic
- Next step: Request a copy from: Sindh Building Control Authority.

### `instrument-unavailable:acq-sbca-2025-03`

Change on commercial use of homes, March 2025, reported withdrawn: The official text was not found on the authority's site or by web search. News reports say it was withdrawn in 2025.

- Found by: automatic
- Next step: Request a copy from: Sindh Building Control Authority.

### `instrument-unavailable:acq-sbca-2026-fire`

Fire safety changes for commercial buildings, 2026: The official text was not found on the authority's site or by web search.

- Found by: automatic
- Next step: Request a copy from: Sindh Building Control Authority.

### `instrument-unavailable:acq-smpa-2026-08`

Withdrawal of the freeze on change of land use, August 2026: The official text was not found on the authority's site or by web search. Number, exact scope, plot categories and conditions are unknown. Only news reports describe it.

- Found by: automatic
- Next step: Request a copy from: Sindh Master Plan Authority.

### `instrument-unavailable:acq-smpa-maps`

Land use plan maps on the SMPA website: The page links to files on another host, which returned an error. A public map would not be the authoritative zoning record of a plot.

- Found by: automatic
- Next step: Request a copy from: Sindh Master Plan Authority.

### `road-name-conflict:kbtpr-18-13.1-road-20`

The list prints “Nishtar Road i.e. Dhoraji Road”. Regulation 25-9.6.11, substituted in 2017, prints “Nishtar Road (Lawrence Road)” in Garden East. These may be different roads. No official correction was found.

- Printed: Nishtar Road i.e. Dhoraji Road · Nishtar Road · Dhoraji Road · Lawrence Road
- Source: 18-13.1 page 264 (PDF 264, `kbtpr-2002-sbca-scan`)
- Found by: reviewed annotation
- Next step: Ask the authority in writing which printed value is correct.

### `source-text-missing:kbtpr-2023-25-16`

Other declared High Density Zones follow regulation 25-16. Only amendments to it were found. The base text of 2013, with its ratios and zone limits, was not found, so no figure is shown.

- Source: 25-16 page 57 (PDF 10, `kbtpr-amendment-2023-01-10-gazette`)
- Found by: reviewed annotation
- Next step: Obtain the base text from the authority.

### `unclear-text:kbtpr-25-9.6.6`

On a road wider than 30 ft the clause uses the open space and footprint of section 25-2 instead, except in a long list of named quarters. The later Old City tables print their own open space and footprint for every size, and the document does not say which text wins on a wide road.

- Printed: “For all residential plots facing more than 30 ft. (9.13 m) road/street width, the minimum COS and foot print as prescribed in Section 25-2 shall be applied subject to clause No. 25-9.3 except the part of old city including following area.”
- Source: 25-9.6.6 page 358 (PDF 360, `kbtpr-2002-sbca-scan`)
- Found by: reviewed annotation
- Next step: Ask the authority in writing which printed value is correct.

### `unclear-text:kbtpr-25-9.6.7`

On a road wider than 10 m the clause uses the open space and footprint of clause 25-3 instead. The later Old City tables print their own open space and footprint for every size, and the document does not say which text wins on a wide road.

- Printed: “For all commercial/residential-cum-commercial plots facing more than 10m. road/street width the minimum COS and foot print as prescribed in Clause 25-3 shall be applied.”
- Source: 25-9.6.7 page 359 (PDF 361, `kbtpr-2002-sbca-scan`)
- Found by: reviewed annotation
- Next step: Ask the authority in writing which printed value is correct.

### `unit-conflict:kbtpr-25-2.2.2-up-to-399:height:25`

The page prints 25 ft and 10.66 m as the same measurement. 25 ft is 7.62 m, and 10.66 m is 34.97 ft. It was checked on the page. A lookup that depends on it shows both values and does not choose.

- Printed: 25 ft · 10.66 m
- Converted: 7.62 m, a difference of 3.04 m (39.90%, limit 3%)
- Source: 25-2.2.2 page 340-341 (PDF 342, `kbtpr-2002-sbca-scan`)
- Found by: automatic
- Next step: Ask the authority in writing which printed value is correct.

### `unit-conflict:kbtpr-25-6-1101-2500:plot_area:1101`

The page prints 1101 sq yd and 461 m² as the same measurement. 1101 sq yd is 920.58 m², and 461 m² is 551.35 sq yd. It was checked on the page. A lookup that depends on it shows both values and does not choose.

- Printed: 1101 sq yd · 461 m²
- Converted: 920.5762 m², a difference of 459.5762 m² (49.92%, limit 1%)
- Source: 25-6 page 347 (PDF 349, `kbtpr-2002-sbca-scan`)
- Found by: automatic
- Next step: Ask the authority in writing which printed value is correct.

### `unit-conflict:kbtpr-25-6-up-to-1100:plot_area:1100`

The page prints 1100 sq yd and 460 m² as the same measurement. 1100 sq yd is 919.74 m², and 460 m² is 550.16 sq yd. It was checked on the page. A lookup that depends on it shows both values and does not choose.

- Printed: 1100 sq yd · 460 m²
- Converted: 919.7401 m², a difference of 459.7401 m² (49.99%, limit 1%)
- Source: 25-6 page 347 (PDF 349, `kbtpr-2002-sbca-scan`)
- Found by: automatic
- Next step: Ask the authority in writing which printed value is correct.

## Informational

### `boundary-not-covered:kbtpr-25-4-under-half-acre:kbtpr-25-4-over-half-acre`

No row covers exactly 2420 sq yd. A later notification replaced this text, so no lookup uses it.

- Printed: Less than 1/2 Acres · More than 1/2 Acre
- Source: 25-4 page 345 (PDF 347, `kbtpr-2002-sbca-scan`)
- Found by: automatic
- Next step: Ask the authority in writing which printed value is correct.

### `conditional-overlap:kbtpr-2023-25-2.1-g-category`

The category G row overlaps a general row. They have different conditions, so this is not an error. A lookup shows both.

- Printed: "G" Category 3347.55 to 4064.89 · 1000 & larger
- Source: 25-2.1 page 489 (PDF 3, `kbtpr-amendment-2023-06-05-gazette`)
- Found by: automatic
- Next step: Ask the authority which row applies to a category plot.

### `conditional-overlap:kbtpr-25-2.1-g-category`

The category G row overlaps a general row. They have different conditions, so this is not an error. A lookup shows both. A later notification replaced this text, so no lookup uses it.

- Printed: "G" Category 3347.55 to 4064.89 · 1000 & larger
- Source: 25-2.1 page 340 (PDF 342, `kbtpr-2002-sbca-scan`), 25-2.1 page 339 (PDF 341, `kbtpr-2002-sbca-scan`)
- Found by: automatic
- Next step: Ask the authority which row applies to a category plot.

### `conditional-overlap:kbtpr-25-2.2.2-g-category`

The category G row overlaps a general row. They have different conditions, so this is not an error. A lookup shows both.

- Printed: category ‘G’, 3347.55 to 4064.89 Sq.Yds · 400 Sq.Yds and above
- Source: 25-2.2.2 page 341 (PDF 343, `kbtpr-2002-sbca-scan`)
- Found by: automatic
- Next step: Ask the authority which row applies to a category plot.

### `conditional-overlap:kbtpr-25-2.2.2-h-category`

The category H row overlaps a general row. They have different conditions, so this is not an error. A lookup shows both.

- Printed: category H, 4000 sq.yds and above · 400 Sq.Yds and above
- Source: 25-2.2.2 page 341 (PDF 343, `kbtpr-2002-sbca-scan`)
- Found by: automatic
- Next step: Ask the authority which row applies to a category plot.

### `effective-date-not-stated:rules`

110 rules in use have no effective date. The notifications say “immediate effect” without a calendar date.

- Found by: automatic
- Next step: Ask the authority for the dates.

### `fractional-step:kbtpr-2023-25-2.1-up-to-59`

The rows step in whole square yards, so a size such as 59.5 sq yd falls between two rows. It returns a gap, not a neighbouring row.

- Printed: 59 / 60 · 119 / 120 · 199 / 200 · 299 / 300 · 399 / 400 · 499 / 500 · 999 / 1000
- Source: 25-2.1 page 489 (PDF 3, `kbtpr-amendment-2023-06-05-gazette`)
- Found by: automatic
- Next step: No action. The step is printed that way.

### `fractional-step:kbtpr-2023-25-3.1-up-to-120`

The rows step in whole square yards, so a size such as 120.5 sq yd falls between two rows. It returns a gap, not a neighbouring row.

- Printed: 120 / 121 · 299 / 300 · 425 / 426 · 720 / 721 · 999 / 1000 · 1500 / 1501 · 1999 / 2000 · 2999 / 3000
- Source: 25-3.1 page 352 (PDF 5, `kbtpr-amendment-2023-05-03-gazette`)
- Found by: automatic
- Next step: No action. The step is printed that way.

### `fractional-step:kbtpr-2023-25-9-a.1-up-to-59`

The rows step in whole square yards, so a size such as 59.5 sq yd falls between two rows. It returns a gap, not a neighbouring row.

- Printed: 59 / 60 · 119 / 120 · 199 / 200 · 299 / 300 · 399 / 400 · 499 / 500 · 999 / 1000 · 1500 / 1501 · 1999 / 2000 · 2999 / 3000
- Source: 25-9-A.1 page 658 (PDF 4, `kbtpr-amendment-2023-07-13-gazette`), 25-9-A.1 page 659 (PDF 5, `kbtpr-amendment-2023-07-13-gazette`)
- Found by: automatic
- Next step: No action. The step is printed that way.

### `fractional-step:kbtpr-2023-25-9-b.1-up-to-120`

The rows step in whole square yards, so a size such as 120.5 sq yd falls between two rows. It returns a gap, not a neighbouring row.

- Printed: 120 / 121 · 299 / 300 · 425 / 426 · 720 / 721 · 999 / 1000 · 1500 / 1501 · 1999 / 2000 · 2999 / 3000
- Source: 25-9-B.1 page 55 (PDF 8, `kbtpr-amendment-2023-01-10-gazette`)
- Found by: automatic
- Next step: No action. The step is printed that way.

### `fractional-step:kbtpr-2023-25-9-c.1-up-to-120`

The rows step in whole square yards, so a size such as 120.5 sq yd falls between two rows. It returns a gap, not a neighbouring row.

- Printed: 120 / 121 · 299 / 300 · 425 / 426 · 720 / 721 · 999 / 1000 · 1500 / 1501 · 1999 / 2000 · 2999 / 3000
- Source: 25-9-C.1 page 56 (PDF 9, `kbtpr-amendment-2023-01-10-gazette`)
- Found by: automatic
- Next step: No action. The step is printed that way.

### `fractional-step:kbtpr-25-2.1-up-to-59`

The rows step in whole square yards, so a size such as 59.5 sq yd falls between two rows. It returns a gap, not a neighbouring row. A later notification replaced this text, so no lookup uses it.

- Printed: 59 / 60 · 119 / 120
- Source: 25-2.1 page 339 (PDF 341, `kbtpr-2002-sbca-scan`)
- Found by: automatic
- Next step: No action. The step is printed that way.

### `fractional-step:kbtpr-25-2.2.2-up-to-399`

The rows step in whole square yards, so a size such as 399.5 sq yd falls between two rows. It returns a gap, not a neighbouring row.

- Printed: 399 / 400
- Source: 25-2.2.2 page 340-341 (PDF 342, `kbtpr-2002-sbca-scan`), 25-2.2.2 page 341 (PDF 343, `kbtpr-2002-sbca-scan`)
- Found by: automatic
- Next step: No action. The step is printed that way.

### `fractional-step:kbtpr-25-3.1-up-to-120`

The rows step in whole square yards, so a size such as 120.5 sq yd falls between two rows. It returns a gap, not a neighbouring row. A later notification replaced this text, so no lookup uses it.

- Printed: 120 / 121 · 299 / 300 · 425 / 426 · 720 / 721 · 999 / 1000 · 1500 / 1501 · 1999 / 2000 · 2999 / 3000
- Source: 25-3.1 page 342 (PDF 344, `kbtpr-2002-sbca-scan`), 25-3.1 page 343 (PDF 345, `kbtpr-2002-sbca-scan`)
- Found by: automatic
- Next step: No action. The step is printed that way.

### `fractional-step:kbtpr-25-5.2-up-to-240`

The rows step in whole square yards, so a size such as 240.5 sq yd falls between two rows. It returns a gap, not a neighbouring row.

- Printed: 240 / 241 · 400 / 401 · 1500 / 1501 · 1999 / 2000
- Source: 25-5.2 page 346 (PDF 348, `kbtpr-2002-sbca-scan`)
- Found by: automatic
- Next step: No action. The step is printed that way.

### `fractional-step:kbtpr-25-6-up-to-1100`

The rows step in whole square yards, so a size such as 1100.5 sq yd falls between two rows. It returns a gap, not a neighbouring row.

- Printed: 1100 / 1101 · 2500 / 2501 · 20000 / 20001 · 30000 / 30001
- Source: 25-6 page 347 (PDF 349, `kbtpr-2002-sbca-scan`)
- Found by: automatic
- Next step: No action. The step is printed that way.

### `missing-range:kbtpr-25-2.1-120-199:kbtpr-25-2.1-400-499`

No row covers plots above 199 and below 400 sq yd. The gap was checked on the page and recorded. A later notification replaced this text, so no lookup uses it.

- Printed: 120-199 · 400-499
- Source: 25-2.1 page 339 (PDF 341, `kbtpr-2002-sbca-scan`)
- Found by: automatic
- Next step: Find the complete table or a later notification.

### `missing-range:kbtpr-25-2.1-400-499:kbtpr-25-2.1-1000-plus`

No row covers plots above 499 and below 1000 sq yd. The gap was checked on the page and recorded. A later notification replaced this text, so no lookup uses it.

- Printed: 400-499 · 1000 & larger
- Source: 25-2.1 page 339 (PDF 341, `kbtpr-2002-sbca-scan`)
- Found by: automatic
- Next step: Find the complete table or a later notification.

### `note-prints-other-ratio:kbtpr-25-5.1-1-acre-plus`

A note on this row prints 1:6, and the row prints 1:4.5. The note is shown and not applied.

- Printed: 1:4.5 · 1:6
- Source: 25-5.1 page 345 (PDF 347, `kbtpr-2002-sbca-scan`)
- Found by: automatic
- Next step: Ask the authority whether the note applies to the plot.

### `note-prints-other-ratio:kbtpr-25-5.1-under-1-acre`

A note on this row prints 1:6, and the row prints 1:3.5. The note is shown and not applied.

- Printed: 1:3.5 · 1:6
- Source: 25-5.1 page 345 (PDF 347, `kbtpr-2002-sbca-scan`)
- Found by: automatic
- Next step: Ask the authority whether the note applies to the plot.

### `publication-date-unknown:kbtpr-2002-sbca-online-2022`

No publication date is recorded for this copy.

- Printed: SBCA online scan, file dated 24 November 2022
- Found by: automatic
- Next step: Ask the authority for the date.

### `range-starts-above-zero:kbtpr-25-14.5`

The smallest printed size is 1000 sq yd. Smaller plots get no figure.

- Printed: 1000
- Source: 25-14.5 page 376 (PDF 382, `kbtpr-2002-sbca-scan`)
- Found by: automatic
- Next step: No action if the source prints a minimum plot size.

### `range-starts-above-zero:kbtpr-25-14.6`

The smallest printed size is 1000 sq yd. Smaller plots get no figure.

- Printed: 1000
- Source: 25-14.6 page 377 (PDF 385, `kbtpr-2002-sbca-scan`)
- Found by: automatic
- Next step: No action if the source prints a minimum plot size.

### `unit-conflict:kbtpr-25-2.1-400-499:plot_area:400`

The page prints 400 sq yd and 366 m² as the same measurement. 400 sq yd is 334.45 m², and 366 m² is 437.73 sq yd. It was checked on the page. A lookup that depends on it shows both values and does not choose. A later notification replaced this text, so no lookup uses it.

- Printed: 400 sq yd · 366 m²
- Converted: 334.4509 m², a difference of 31.5491 m² (9.43%, limit 1%)
- Source: 25-2.1 page 339 (PDF 341, `kbtpr-2002-sbca-scan`)
- Found by: automatic
- Next step: Ask the authority in writing which printed value is correct.
