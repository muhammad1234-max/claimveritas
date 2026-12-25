# Government data sources

All counts were taken on 2026-12-25 by reading 45 public SBCA pages, one at a time with a one-second gap. `robots.txt` on the SBCA site returned HTTP 500, so it gave no rules. No login, form bypass or CAPTCHA was involved. The full source list is in `source_registry.csv`.

## SBCA sale NOC registers

Source pages: `https://www.sbca.gos.pk/Year-YYYY` and `https://www.sbca.gos.pk/housing-Year-YYYY`.

| Year | Building rows | Unique links | Housing rows | Notes |
|---|---:|---:|---:|---|
| 2010 | 45 | 44 | | Files are Word 97 |
| 2011 | 57 | 57 | | Word 97 |
| 2012 | 78 | 77 | | Word 97 |
| 2013 | 71 | 71 | | |
| 2014 | 107 | 107 | | |
| 2015 | 140 | 139 | | |
| 2016 | 74 | 74 | | |
| 2017 | 65 | 65 | | Separate date column starts |
| 2018 | 11 | 11 | | |
| 2019 | 22 | 22 | | |
| 2020 | 86 | 86 | | |
| 2021 | 23 | 23 | 14 | One repeated header row ignored |
| 2022 | 80 | 80 | 18 | |
| 2023 | 2 | 2 | 3 | |
| 2024 | 8 | 8 | 2 | Confirms the earlier count |
| 2025 | 5 | 5 | 2 | Confirms the earlier count |
| 2026 | 21 | 20 | 3 | Confirms the earlier count. Housing page heading wrongly says 2025 |
| **Total** | **895** | | **42** | 937 rows, which are listings, not unique projects |

- After removing punctuation, there are about 870 distinct building names and 42 housing names. Builders number about 627 by punctuation-only cleaning and 542 after removing words like "Builders". These are upper and lower estimates, not verified counts.
- 856 of 896 parsed building rows gave a complete NOC key by rule.
- The pages are plain tables without pagination. The register page `home/public_sale_projects` has only 210 rows and 4 links, so it is a partial copy.
- **Links:** All 929 unique register links were requested once (headers only) on 2026-12-25: 916 answered, 13 returned HTTP 404.
- Update pattern: NOC dates in the 2026 page run into November 2026. No update log is published.

## How complete is the register?

It is **not complete enough for a "not found means not approved" rule.**

- Since a 2017 amendment, regulation 5-1.5 says the public notice shall be uploaded to the SBCA website immediately. So the register should be complete by rule.
- In 2025 and 2026 the Adv serial numbers run up to 119, yet only 30 different serials are listed. In 2023 the listed serials are 229, 236, 279, 295 and 297.
- This is an inference. Serials may also cover other regions, corrigenda or refused cases. SBCA should be asked.

## Problems inside the register

| Problem | Count or example |
|---|---|
| Same full NOC number more than once | 12 groups |
| Of those, the number is attached to two different project names | 8 groups. Example: SBCA/DD(D-II)/1388/ADV-895/2017 is on both Smart Arcade and Al-Madni Tower |
| Adv number and year reused with another file number | 85 cases, so the Adv number is not an identifier |
| Same NOC listed twice | Amal Arcade 2026, rows 3 and 8 |
| Project renamed on the same plot | Naya Nazimabad Apartment 3, 7 and 8 became Globe Residency I, IV and V |
| No later status | Nasla Tower is still listed |
| Name conflicts with another SBCA record | Danish Park View-II, see below |

## A second useful source: SBCA warnings

SBCA publishes [public notices](https://www.sbca.gos.pk/pdf/illegal_societies-31-10-2024.pdf) naming projects for which it says **it has not granted any sale NOC**. The file holds three notices with 8, 24 and 20 entries, 52 in total. One entry is marked "(Cancelled)". This is positive evidence, unlike a missing register row.

It must still be handled with care. The second notice lists "Danish Park View-II, PECHS Block-6". The 2017 register lists Danish Park View-II at 43/10-H, Block-6, PECHS, NOC SBCA/DD(D-II)/1363/ADV-875/2017 of 3 March 2017. These may be different plots or a later cancellation. The correct output is "official records conflict, needs human review".

## Jurisdiction matrix

| Authority | Area | Role | Public records seen | MVP |
|---|---|---|---|---|
| SBCA | Karachi Division except cantonment areas and SITE, per its [history page](https://www.sbca.gos.pk/History); whole of Sindh since 2011 | Building plans, sale NOC, licences | Registers, notices, plan lookup | **In** |
| Sindh Master Plan Authority | Sindh | Land use, change of use | Not inventoried | Later |
| KDA | KDA schemes | Layout and plots | Not inventoried | Later |
| Malir Development Authority | Malir and Gadap | Layouts | One layout approval cited in a sampled NOC | Later |
| Lyari Development Authority | Its schemes | Layouts | Not inventoried | Later |
| Cantonment boards, DHA | Cantonment areas | Own building control | No sale NOC register found. The MLC site refused automated access, so I stopped | **Out: detect and abstain** |
| SITE Ltd | Industrial estate | Own control | Not inventoried | Out: detect and abstain |
| Sindh EPA | Sindh | Environmental approval | Site did not respond | Later |
| Board of Revenue, sub-registrars | Sindh | Land record, deeds | Site did not respond | Out, title is excluded |
| CCP | Pakistan | Deceptive marketing | Guidelines and orders | Guidance only |

## Records that do not seem to be public

I found no public register of: cancelled or suspended sale NOCs, completion or occupancy certificates, extensions of completion date, builder licences currently in force, or blacklisted builders. Each one limits what the product can say.

## Privacy

The approved building plan lists contain owner names, and NOC files contain CNIC numbers. I did not harvest the lists. The product should mask CNICs at ingestion and should not republish source PDFs before SBCA's reuse terms are known.
