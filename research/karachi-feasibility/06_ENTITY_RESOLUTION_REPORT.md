# Entity resolution report

Data: all 896 parsed building rows and 42 housing rows from the SBCA registers. Scripts `14_entity_resolution.py` and `15_plot_key.py`. Results are in `samples/entity_resolution.json` and `samples/plot_key_matches.json`.

## Findings

| Test | Result | Lesson |
|---|---|---|
| Full NOC number as the key | 12 numbers appear twice. 4 are the same project listed twice. **8 are attached to two different names** | Strong evidence, but not a unique id |
| Adv number plus year | 85 numbers are shared by different file numbers | Never use alone |
| Same normalised name | 26 names appear more than once. Some are the same site, some are not (Royal Residency at Garden West and at Civil Lines) | Never use alone |
| Fuzzy name score of 85 or more | 323 pairs. Many are separate phases such as "Phase-II" and "Phase-III" with a score of 98 | Only suggests candidates |
| Fuzzy address score of 96 or more with different names | 494 pairs, and most examples were different plots, such as D-10 Block-B and D-1 Block-F | **Unsafe for addresses** |
| Exact plot key: every number-bearing token must agree | 23 pairs: 8 with the same name, 15 with a different name | Best signal, still needs the society name compared |

Among the 15 different-name pairs, I judged about 10 to be real links (spelling, revision or rename) and the rest to be different societies sharing numbers. That is my reading of register rows, not verified truth.

## Cases that shape the design

- **Duplicate listing.** Amal Arcade, 2026 rows 3 and 8: same number, plot and file. One approval, two listings.
- **Rename and new builder.** Plot FL-08, Survey 256. "Naya Nazimabad Apartment-8" by Javedan Corporation (24-01-2020, file 96) became "Globe Residency-V" by Arif Habib Dolmen REIT Management (02-06-2025, 408/96/Revised). FL-03 and FL-07 follow the same pattern. One sampled NOC states the name change in words.
- **Revision.** Sumya Bridge View: file 966 in 2011 and "966 Revised" in 2017.
- **Rename found only through the file number.** Noman Lake Villas (file 964, 2011) and Rayan Residency (964 Revised, 2019) share a builder and sector, but the addresses are written differently.
- **Change of holder.** Com-3, Block-6, Clifton: two firms, 2012 and 2015 revised.
- **Same block, different plot.** 151-R and 151-A, Block-2, PECHS. The first version of my key dropped the letter and merged them. This shows how small errors create false links.
- **Phases.** Salman Green View I to IV are separate approvals.
- **Conflicting official records.** Danish Park View-II, see report 04.

## Recommended method

1. **Keys first.** File number, Adv number, year and revision flag as separate columns. Plot key with number, letter suffix, block or sector, scheme and society.
2. **Accept automatically** only if two independent keys agree, for example NOC number and plot, or plot and name.
3. **Propose** on fuzzy name, builder alias or carried-over file number. RapidFuzz makes the list, a person decides.
4. **Never merge** on fuzzy or embedding similarity alone. Embeddings add little here, because the hard cases differ by one character.
5. **Store links, not merges.** Relationship types: `duplicate_listing`, `revision_of`, `renamed_from`, `corrects`, `phase_of`, `same_site_different_approval`, `conflicts_with`, `unresolved`.
6. If several projects remain, ask the user for the plot or NOC number and return `AMBIGUOUS_PROJECT_MATCH`.

Precision and recall were not measured, because no labelled pairs exist yet. Phase 4 should label about 200 pairs first.
