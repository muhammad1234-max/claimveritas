# Zoning and land use law

Added 2026-12-25 after Threems set three points: the users are the general public, there is no legal reviewer, and the goal is real estate law including zoning. This report replaces earlier statements that differ from it.

**Short answer.** A zoning checker is feasible for the printed rules. It can explain what the Karachi regulations say about a type of plot. It cannot say what zone a given plot is in, or confirm that a change of use was approved, because I found no public plot-by-plot record.

## What I read

The Karachi Building and Town Planning Regulations 2002 (KB&TPR) scan on the SBCA site has 390 pages. OCR text now exists for 388 pages (two gave none). I checked by eye the pages used below: 250, 251, 253, 258, 262 to 265, 341 to 345 and 347 to 349. "Page" means the PDF page. The latest amendment I saw inside the scan is from 2020. Other chapters are OCR text only and are not proofread.

## Rules a public tool can use

| Question | Printed rule | Page |
|---|---|---|
| Can a park, school or hospital plot be used for something else? | 18-4.1.1: no amenity plot shall be converted or used for any other purpose | 250 |
| Can a house plot become commercial? | 18-4.2.1: only with approval of the Master Plan Department | 250 |
| Can a school or clinic open on a house plot? | 18-4.2.2: possible after permission and public objections. 25-5.2 sets road width and plot size | 251, 348 |
| Which roads are open for change of use? | 18-13.1 lists 26 roads with limits | 262-265 |
| What about other roads? | 18-4.8: a plot on a non-declared road under 200 ft is not considered unless the road is declared open | 253 |
| How is the public told? | 18-5.3: notices in English, Sindhi and Urdu newspapers, then a hearing | 256 (OCR) |
| What does it cost? | 18-6.1: Rs 750 to Rs 8,000 per square yard in six area groups, or as later notified | 258 |
| What if a shop runs without permission? | 18-8: fines and sealing | 259-260 (OCR) |
| How high can a commercial building be? | 25-3.1: by plot size, from G+2 up to 120 sq yd to B+G+15 for 1501-1999 sq yd | 344-345 |
| How much can be built on house, flat, amenity and industrial plots? | 25-2, 25-4, 25-5, 25-6 | 341-349 |
| Which old city areas have their own limits? | 25-9, zones A to E | 356-361 (OCR) |

These are in `zoning_rules.csv` (56 rows, typed from the page images). `zoning_claims.csv` lists 14 claim types and when to abstain.

The Karachi Development Authority Order 1957, article 40, is the older legal base for zoning. Once a Zonal Plan Scheme is notified, using land for another purpose is unlawful without permission. I read that page by eye in the [KDA copy](https://kda.gos.pk/contents/?id=172). Later amendments to article 40 were not traced.

## Why the printed rules are not enough

The rules on change of use have moved several times. Items marked "press" come from search summaries of news reports. I could not open the Dawn pages and I have not seen the official papers.

| Date | Event | Source |
|---|---|---|
| Oct 2016 to 2019 | Present chapter 18 text added and amended | KB&TPR footnotes, read |
| Jan 2019 | Conversions frozen after Supreme Court orders | press |
| Feb 2020 | Master plan work moved from SBCA to the new Sindh Master Plan Authority (SMPA). The printed rules still name the SBCA department | press |
| Mar to May 2025 | SBCA widened commercial use of house plots, then withdrew it | press |
| Apr 2026 | Sindh High Court: the 2020 master plan (KSDP-2020) stays in force until a new plan is notified | [Dawn](https://www.dawn.com/news/1995862), press |
| May 2026 | Federal Constitutional Court ruling recalled the earlier orders | press |
| 28 Aug 2026 | SMPA withdrew the freeze. Approval is still needed for each plot | [Dawn](https://www.dawn.com/news/2025836), [Tribune](https://tribune.com.pk/story/2626661/residential-plots-get-green-light-for-commercialisation), press |

So every zoning answer must say "as printed in the SBCA copy" and show the known later events until the official papers are added.

## Problems in the official text

1. **Missing rows.** The house plot table (25-2.1, page 341) has no rows for 200-399 and 500-999 square yards. The tool must say so and must not fill the gap.
2. **Feet and metres disagree.** Regulation 25-2.2.2 (page 342) prints "25ft (10.66 m)". 25 ft is 7.6 m, and 10.66 m is 35 ft.
3. **OCR drops table cells.** Tables must be typed and checked by a person, not read by OCR.
4. **Different rules by area.** Cantonment and DHA land follow other by-laws. The area authority must be asked first.

## Working without a legal reviewer

This is workable if the product shows the law and does not interpret it. My proposal:

1. Show the exact words, page image, source and date for each answer.
2. Let code decide only what the text states as a number, list or flat rule.
3. Mark everything else "unclear, ask this office" and name the office.
4. Have Threems compare typed numbers with the page image. That is a copy check and needs no legal training.
5. Never say legal, illegal, safe or approved. Say what the record or rule states.
6. Give the public a "report a mistake" button and show the date each rule was last checked.

This lowers the risk but does not remove it. One paid or volunteer review by a Pakistani property lawyer before a wide public launch is still my advice. A university law clinic may be a free route.

## Changes because the users are the public

- Drop organisations, roles and tenant separation from the first version. No login to search.
- Plain language, phone first, English first. Urdu needs its own test.
- Do not keep uploads. Mask CNIC numbers. Never show owners' names.
- Answers from rules and tables use no model call, so free limits are not spent on common questions. Add a request limit per visitor.
- Contradictions go to Threems' own check list before they are shown as firm.

## Main user questions for the first version

1. What does the law say about using a plot like mine for a shop, clinic, school or flats?
2. Is my road on the printed list?
3. How many floors does the printed table allow for this plot type and size?
4. Does this flat project have a published sale approval, and does the advertisement match it?
5. Which papers should I ask for, and from which office?
