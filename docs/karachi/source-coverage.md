# Source coverage

What the zoning lookup covers, and which official documents it rests on. Checked on 25 December 2026. The live counts are on `/karachi/sources`, which reads them from the dataset.

## Documents used

All are listed on [SBCA's laws page](https://www.sbca.gos.pk/By_Laws_Ordinance). The files are not stored in this repository.

| Document | Rules in use | Pages | SHA-256 |
|---|---|---|---|
| [Karachi Building and Town Planning Regulations, 2002 (scanned book)](https://www.sbca.gos.pk/pdf/KB_TPR.pdf) | 38 | 390 | `212af643c77d9fcaee29a87ec0776e3642729ab35be4d249b182435d009628eb` |
| [Sindh Government Gazette, 26 January 2023: KB&TPR amendment 2023/01](https://www.sbca.gos.pk/pdf/The_Sindh_Govt_Gazette.pdf) | 20 | 10 | `599d7a3f8d3642029a8f50da978980ba770b1e7d9d5bd1ddc912f1dc54639daa` |
| [Sindh Government Gazette, 11 May 2023: KB&TPR amendment 2023/27](https://www.sbca.gos.pk/pdf/20230524.pdf) | 13 | 5 | `e85a62037313ed1a611c92c47c1d8e9fd89845c04113ec48d773bf85734e0bf6` |
| [Sindh Government Gazette, 8 June 2023: KB&TPR amendment 2023/47](https://www.sbca.gos.pk/pdf/R-AM-05-June-2023.pdf) | 9 | 20 | `21d0c695bf7d279de09aae41af62260c10a99ca79803b70b41e9b3b922d3621a` |
| [Sindh Government Gazette, 20 July 2023: KB&TPR amendment 2023/56](https://www.sbca.gos.pk/pdf/13072023_The_Sindh_Govt_Gazette.pdf) | 30 | 5 | `eb4484abe4c6a48ba09a6018bd8161ff7dc3183568353c0116541f3755e3a94a` |
| [Sindh Government Gazette, 20 June 2019: KB&TPR amendment 2019/03](https://www.sbca.gos.pk/pdf/20190705195042.pdf) | 0 | 16 | `6b11f90dec6bd70105b3d3017f5394a924db601003922dcdae556633054a0762` |

The 2023 notices print the new text in a column headed “Proposed” and say it has immediate effect. They were published in the Sindh Government Gazette, so they are treated as published amendments. No complete list of amendments exists, so every rule stays marked `CURRENT_STATUS_UNCONFIRMED`.

## Before and after

| | Phase 1A | Phase 1A.1 |
|---|---|---|
| Rules stored | 47 | 129 |
| Rules in use | 47 | 110 |
| Replaced rules kept as history | 0 | 19 |
| Declared roads | 26 | 26 |
| Official documents used | 1 | 6 |
| Verified pages | 23 | 48 |

## Covered

| Topic | Regulation | Text used |
|---|---|---|
| Houses | 25-2.1 | June 2023, all sizes |
| House height | 25-2.2.2 | Scan. Up to 399 sq yd is a recorded conflict |
| Commercial, and residential-cum-commercial | 25-3.1 | May 2023 |
| Flat sites | 25-4 | May 2023 |
| Amenity, education, health, industrial | 25-5.1, 25-5.2, 25-6 | Scan |
| Old City zones A to E | 25-9 | January and July 2023, and the scan |
| Clifton High Density Zone | 25-14 | Scan. Plots from 1000 sq yd |
| Katchi Abadi height | 25-2.2.5 | May 2023 |
| Change of use, declared roads | Chapter 18 | Scan. The road list dates from 2016 |

## Not covered

- DHA, the cantonment boards, SITE, port and railway land. These have their own rules.
- High Density Zones other than Clifton. Only amendments to 25-16 were found, not the 2013 base text.
- The official designation of any plot, and whether a quarter falls in one Old City zone or another.

## Looked for and not found

| Document | Reference | What is known |
|---|---|---|
| Withdrawal of the freeze on change of land use, August 2026 | Not known | The official text was not found on the authority's site or by web search. Number, exact scope, plot categories and conditions are unknown. Only news reports describe it. |
| Freeze on change of land use, 24 January 2019 | SBCA/PS-CE/2019/01 | The official text was not found on the authority's site or by web search. The number comes from news reports. |
| Current list of declared commercial roads | Not known | The official text was not found on the authority's site or by web search. The printed list of 26 roads dates from 2016. |
| Karachi Strategic Development Plan 2020, final notified text | Not known | Only a draft of January 2007 was found. News reports say a court treats the 2020 plan as in force until a new one is notified. |
| Land use plan maps on the SMPA website | Not known | The page links to files on another host, which returned an error. A public map would not be the authoritative zoning record of a plot. |
| High Density Zones notification, 29 March 2013 | SBCA/DG/SBCA/2013/65 | The official text was not found on the authority's site or by web search. Only later amendments to regulation 25-16 were found. |
| Change on commercial use of homes, March 2025, reported withdrawn | Not known | The official text was not found on the authority's site or by web search. News reports say it was withdrawn in 2025. |
| Fire safety changes for commercial buildings, 2026 | Not known | The official text was not found on the authority's site or by web search. |

The August 2026 withdrawal of the freeze is known only from [Dawn](https://www.dawn.com/news/2025836) and [The Express Tribune](https://tribune.com.pk/story/2626594/). A press report is stored as a notice, never as a rule. The page shows it beside change-of-use answers so people know to ask.

## Other files read

These were searched by OCR for changes to chapters 18 and 25. No table change was found, but OCR can miss text.

| File | Note |
|---|---|
| SBCA notification file of 25 September 2023 (R-AM-25-Sep-2023.pdf) | Read with text recognition. No change to the chapter 18 clauses or chapter 25 tables used here was found. |
| SBCA notification file of 8 April 2024 (R-AM-08-Apr-2024.pdf) | Read with text recognition. No change to the chapter 18 clauses or chapter 25 tables used here was found. |
| SBCA notification file of 7 August 2025 (R-AM-07-Aug-2025-01.pdf) | Read with text recognition. No change to the chapter 18 clauses or chapter 25 tables used here was found. |
| SBCA notification file of 7 August 2025 (R-AM-07-Aug-2025-02.pdf) | Read with text recognition. No change to the chapter 18 clauses or chapter 25 tables used here was found. |
| SBCA notification file of 7 August 2025 (R-AM-07-Aug-2025-03.pdf) | Read with text recognition. No change to the chapter 18 clauses or chapter 25 tables used here was found. |
| SBCA notification file of 7 August 2025 (R-AM-07-Aug-2025-04.pdf) | Read with text recognition. No change to the chapter 18 clauses or chapter 25 tables used here was found. |
| SBCA notification file of 7 August 2025 (R-AM-07-Aug-2025-05.pdf) | Read with text recognition. No change to the chapter 18 clauses or chapter 25 tables used here was found. |
| SBCA notification file of 7 August 2025 (R-AM-07-Aug-2025-06.pdf) | Read with text recognition. No change to the chapter 18 clauses or chapter 25 tables used here was found. |
| SBCA notification file of 7 August 2025 (R-AM-07-Aug-2025-07.pdf) | Read with text recognition. No change to the chapter 18 clauses or chapter 25 tables used here was found. |
| SBCA notification file of 7 August 2025 (R-AM-07-Aug-2025-08.pdf) | Read with text recognition. No change to the chapter 18 clauses or chapter 25 tables used here was found. |
| SBCA notification file of 7 August 2025 (R-AM-07-Aug-2025-09.pdf) | Read with text recognition. No change to the chapter 18 clauses or chapter 25 tables used here was found. |
| KB&TPR amendment of 4 August 2005, digital copy | Older text. Used only to explain the 25 ft and 10.66 m height conflict. |
| Karachi Master Plan 2020, draft final report, January 2007 | A draft on a non-government website. It is never cited as the approved plan, and no rule uses it. |

## Getting the missing documents

[authority-request-draft.md](authority-request-draft.md) is an unsent letter to the Sindh Master Plan Authority and SBCA.
