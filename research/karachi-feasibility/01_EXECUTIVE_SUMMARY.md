# Executive summary

**Verdict: feasible, with a narrow promise.** Public data supports a credible free tool for the general public that explains what the printed Karachi zoning rules say and checks a project's advertisement against its official sale approval. It does not support a tool that says a project is legal, currently approved or safe to buy.

## Why it can work

- The Karachi building regulations contain usable zoning rules: 26 roads open for change of use, plot-size and floor limits, and a flat ban on converting amenity plots. See report 13.
- SBCA publishes yearly registers of sale NOCs. I counted **895 building listings and 42 housing listings from 2010 to 2026**, almost all linked to the NOC file.
- Each NOC usually states plot, builder, floors, unit sizes, unit counts, prices and a completion date. Those are the things advertisements claim.
- The law fits the product. Section 12(1) of the Sindh Building Control Ordinance 1979 bars sale or advertising before written approval and says the advertisement must mention it. Regulation 5-1.28 (2017) requires a revised NOC when price, floors, name, builder or covered area change.
- SBCA also names projects it says have no sale NOC: 52 entries in three notices.
- A free local OCR tool read 61 of 61 unit areas and 60 of 61 prices correctly in my small test.

## What limits it

- **The register has gaps.** "Not found" can never mean "not approved".
- **No public source shows current status**, occupancy certificates or cancellations.
- **All 31 sampled files from 2019 on are scans**, and NOC numbers are often handwritten. The best tool read 8 of 11 handwritten numbers.
- **Official records conflict.** One project appears both in a 2017 NOC listing and in a "no NOC granted" notice.
- **No lawyer has reviewed the legal reading**, and none is planned. The product must show official text and not interpret it.
- **The rules on change of land use moved in 2026**, according to press reports. I have not seen the official papers, listed in `14_DOCUMENTS_NEEDED.md`.
- **No public plot-by-plot zoning record was found**, so the tool cannot say which zone a plot is in.
- **Advertisements were not tested.**

## Recommended MVP

"Karachi Property Check" for the public:

1. Answer zoning questions from the printed rules, by plot type, size and road, with the page shown.
2. Find the project by name, plot or NOC number, and ask when more than one matches.
3. Show its approval timeline, including renames and revisions.
4. Check claims on developer, plot, location, floors, units, sizes, prices, charges and dates.
5. Compare a supplied NOC with the published copy.
6. Check the SBCA warning lists.
7. Show source, page and date for each finding. Hold conflicts for a manual check.

Arithmetic, dates and matching are done by code. The language model only reads the user's wording and selects legal passages, so free tiers are enough for a demo.

## Existing code

The exact-quote checker, search ranking, run records, strict data contracts and LangGraph flow carry over. Document loading, storage rules, prompts and the interface are tied to the EU AI Act and need a separate domain pack. No user accounts are needed for the first version.

## Next step

Build the foundation and the zoning lookup first, then the project search. Neither needs model calls.
