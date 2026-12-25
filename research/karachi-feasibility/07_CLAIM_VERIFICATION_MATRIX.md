# Claim verification matrix

> **Update, 2026-12-25.** Users are the general public, there is no legal reviewer, and zoning law is part of the goal. Where this report mentions organisations, a lawyer's sign-off or a review team, follow `13_ZONING_AND_LAND_USE_LAW.md` and `SUPERVISOR_REPORT.md` instead.

41 claim types. The CSV `claim_verification_matrix.csv` has every column, including evidence, extraction method, LLM, numeric and geographic needs. Reliability is a judgement from the sample, not a measured score.

**Rule for all rows:** a missing public record is never proof that an approval does not exist.

## 1 Deterministic

| Id | Claim | Source | Law | How it is checked | Reliability | False-positive risk | Abstain when | MVP |
|---|---|---|---|---|---|---|---|---|
| C01 | **NOC exists.** "This project has an NOC for Sale and Advertisement" | SBCA yearly sale NOC registers | SBCO 1979 s.12(1); KB&TPR 2002 5-1 | Exact NOC key, then plot key, then confirmed alias | High when a row matches | Same NOC number printed for two projects (8 of 12 repeated-number groups) | No row found: say 'not found in the public register', never 'no NOC' | P0 |
| C02 | **NOC number is correct.** "NOC No. SBCA/DD/(PSA&C)/511/Adv-103/2026" | SBCA yearly sale NOC registers | SBCO 1979 s.12(1) | Exact match on parts | High | Adv number alone repeats in a year (85 cases) | Parts match different projects | P0 |
| C03 | **NOC issue date.** "NOC issued on 4 September 2026" | SBCA yearly sale NOC registers; Sale NOC PDF | none | ISO equality; tolerate documented format variants | High from register, weak from OCR alone | Handwritten day misread | Register and PDF dates differ | P0 |
| C04 | **Approval predates the advertisement.** "We advertised after approval" | SBCA yearly sale NOC registers | SBCO 1979 s.12(1) | Date comparison | High if ad date is evidenced | Undated or edited screenshots | Advertisement date not evidenced | P0 |
| C05 | **Developer is the approved builder.** "Built by Omega Brands (Pvt.) Ltd" | SBCA yearly sale NOC registers; Sale NOC PDF | SBCO 1979 s.9, s.12 | Exact normalised name; alias only if human confirmed | High | Marketing brand differs from licensed firm | Brand to firm link not documented | P0 |
| C06 | **Builder licence number.** "Licensed builder BL-4320" | Sale NOC PDF | SBCO 1979 s.9; KB&TPR 4 | Exact match | High for match to NOC, none for current validity | Old licence quoted as current | Question is whether the licence is valid today | P0 |
| C07 | **Approval applies to this plot.** "The NOC is for Plot 01, CL-08, Civil Lines" | SBCA yearly sale NOC registers; Sale NOC PDF | SBCO 1979 s.12(1) | All number-bearing tokens must agree | High | 151-R and 151-A look alike to text similarity | Only a landmark or area is given | P0 |
| C08 | **NOC belongs to this project name.** "This NOC is for Amal Arcade" | SBCA yearly sale NOC registers | SBCO 1979 s.12(1) | Exact normalised name plus one more key | High | Renamed projects | Name matches several plots | P0 |

## 2 Structured document comparison

| Id | Claim | Source | Law | How it is checked | Reliability | False-positive risk | Abstain when | MVP |
|---|---|---|---|---|---|---|---|---|
| C09 | **Approved residential floors.** "15 residential floors are approved" | Sale NOC PDF | KB&TPR 5-1, SBCO s.12(6) | Interval comparison by use type | Medium until parser is tested | Podium and parking counted as floors; prose and table disagree | Floor text disagrees inside the document | P0 |
| C10 | **Total storeys.** "A 39-storey tower" | Sale NOC PDF | KB&TPR 5-1 | Highest numbered floor, with counting rule stated | Medium | Ground and basement conventions | Counting rule changes the answer | P1 |
| C11 | **Basement approved.** "Two basement parking levels" | Sale NOC PDF | KB&TPR 5-1 | Set membership | High | Basement approved for another use | Text unreadable | P1 |
| C12 | **Commercial shops approved.** "Approved shops on the ground floor" | Sale NOC PDF | KB&TPR 5-1 | Use type plus floor | High | Shops versus offices or showrooms | Unit table unreadable | P1 |
| C13 | **Number of units.** "120 apartments" | Sale NOC PDF | SBCO s.12(3) | Sum by unit class | High after total check | Shops added to flats | Row sum fails its check | P0 |
| C14 | **Unit size.** "Each apartment is 1,200 sq ft" | Sale NOC PDF | KB&TPR 5-1.9 | Compare to each type; 1 percent rounding rule | High for covered area | Gross or saleable area advertised against covered area; unit misprints | Area basis not stated | P0 |
| C15 | **Unit types offered.** "4-bed duplex units available" | Sale NOC PDF | KB&TPR 5-1 | Type membership | Medium | Types A-F carry no bedroom count | Bedroom count not in document | P2 |
| C16 | **Advertised price matches NOC.** "From Rs 6.9 million" | Sale NOC PDF | SBCO s.13(1); KB&TPR 5-1.4 | Equality or range against approved price; list excluded charges | High for match, legal meaning needs review | Later revised NOC; prices exclude charges | Later NOC version may exist | P0 |
| C17 | **Commercial rate per sq ft.** "Shops at Rs 15,000 per sq ft" | Sale NOC PDF | KB&TPR 5-1.4 | Equality | High | Rate versus unit total confusion | Basis unclear | P2 |
| C18 | **No additional charges.** "No hidden charges" | Sale NOC PDF | KB&TPR 5-1.13 | Contradicted if the NOC states prices exclude charges | High | Promotion may waive charges | NOC silent on charges | P0 |
| C19 | **Completion date.** "Possession in December 2029" | Sale NOC PDF | SBCO s.12(4), s.13(2)-(3) | Date comparison | High for the promised date only | Extension granted but unpublished | Question is about actual completion | P0 |
| C20 | **Project location (scheme, deh, district).** "Located in Scheme 33" | SBCA yearly sale NOC registers; Sale NOC PDF | none | Token match to gazetteer | High for scheme and sector | Marketing area names (Gulshan) used loosely | Area name has no official boundary | P0 |
| C21 | **NOC copy matches published copy.** "The NOC shown is genuine" | SBCA yearly sale NOC registers | SBCO 1979 s.12(1) | Field equality; hash only proves identical file | High for field differences | Rescans differ in hash but not in content | Published file missing (2 of 47 sampled links were 404) | P0 |
| C22 | **Advertisement shows required approval details.** "The ad displays the NOC number" | SBCO 1979 s.12(1) text | SBCO 1979 s.12(1) (details 'as may be prescribed') | Presence of NOC number and match to register | High for presence; legal breach not concluded | Cropped screenshot | Only part of the ad was provided | P0 |

## 3 Retrieval and legal interpretation

| Id | Claim | Source | Law | How it is checked | Reliability | False-positive risk | Abstain when | MVP |
|---|---|---|---|---|---|---|---|---|
| C23 | **NOC has conditions.** "NOC is unconditional" | Sale NOC PDF | KB&TPR 5-1; SBCO s.12 | Quote-verified passage match | Medium | OCR noise in fine print | Terms page missing | P1 |
| C24 | **Sale before NOC is allowed.** "Pre-launch booking is legal" | SBCO 1979 | SBCO 1979 s.12(1) | Quote-verified retrieval | Medium, needs legal review | Definitions and exemptions | Threshold facts unknown (KB&TPR covers more than three units) | P1 |
| C25 | **Price can be increased after booking.** "Developer may raise the price" | SBCO, KB&TPR | SBCO s.13(1); KB&TPR 5-1.4 | Quote-verified retrieval across versions | Medium, needs legal review | 2018 regional text has an inflation rule that differs | Applicable regulation version uncertain | P1 |
| C26 | **Refund and cancellation terms.** "10 percent deduction on cancellation" | KB&TPR 2002 | KB&TPR 5-1.11, 5-1.17 | Numeric plus quote | Medium | Contract may differ | No contract provided | P2 |
| C27 | **Advertising is misleading in law.** "This ad breaches consumer law" | CCP; Sindh Consumer Protection Act | Competition Act s.10; SCPA 2014 s.21 | List elements and evidence; never conclude a breach | Low as a verdict, useful as issues list | Reads as an accusation | Always for the final legal conclusion | P2 |
| C28 | **Registered sale deed needed for title.** "Allotment letter gives ownership" | Sindh Registration Act text | Registration Act s.17, s.49; TPA s.54 (text not acquired) | Quote-verified retrieval | Medium | Sub-lease practice | Transfer of Property Act text not verified yet | P2 |

## 4 Partly verifiable

| Id | Claim | Source | Law | How it is checked | Reliability | False-positive risk | Abstain when | MVP |
|---|---|---|---|---|---|---|---|---|
| C29 | **Latest available approval.** "This is the latest approval" | SBCA yearly sale NOC registers | none | Latest dated version found, with coverage note | Medium | Unpublished revision | Serial gaps near the date | P1 |
| C30 | **SBCA approved this project.** "Approved by SBCA" | SBCA yearly sale NOC registers | SBCO s.6, s.12 | Split into plan, sale NOC, completion | Medium | Plan approval treated as sale approval | Approval type not stated | P0 |
| C31 | **Official warning exists.** "No notices against this project" | SBCA notice PDF (52 entries) | SBCO s.12 | Name plus location match, human confirmed | Medium | Danish Park View-II is in a warning and also has a 2017 NOC row | Conflict between register and notice | P0 |
| C32 | **Construction permit exists.** "Construction permit is issued" | Sale NOC PDF; SBCA approved plan list | SBCO s.6 | Reference presence | Medium | Permit later revised | Only the NOC cites it | P1 |
| C33 | **Environmental approval.** "Has SEPA approval" | SEPA | SEP Act 2014 | Report as a condition, not as granted | Low | Condition misread as approval | Always unless SEPA document is supplied | P2 |
| C34 | **Project was delayed.** "Handed over on time" | NOC; AGP audit | SBCO s.13 | Compare promised date only | Low | Unpublished extension | No official completion record | P3 |
| C35 | **Developer track record.** "Completed 20 projects" | SBCA yearly sale NOC registers | none | Count of listed NOCs | Low as stated | NOC count presented as completed projects | Always for 'completed' | P2 |

## 5 Unsupported by available evidence

| Id | Claim | Source | Law | How it is checked | Reliability | False-positive risk | Abstain when | MVP |
|---|---|---|---|---|---|---|---|---|
| C36 | **Completion or occupancy certificate.** "Completion certificate issued" | No public register found | SBCO s.6(2) | Field check on user copy | Low | Forged copy | No official copy | P2 |
| C37 | **Possession guaranteed.** "Possession guaranteed in 24 months" | NOC gives promised date only | SBCO s.13 | Report promised date, mark guarantee as unverifiable | None | Promise treated as fact | Always | P1 (abstain well) |
| C38 | **Clear title.** "100 percent clear title" | Board of Revenue, land agencies | Registration Act; TPA | Out of scope message | None | NOC treated as title proof | Always | P0 (abstain well) |
| C39 | **Free from litigation.** "No legal disputes" | Court sites, not exhaustive | none | Out of scope message | None | Absence treated as proof | Always | P0 (abstain well) |
| C40 | **Investment return.** "30 percent annual return" | None | Competition Act s.10(2)(b) may be relevant | Out of scope message | None | Looks like advice | Always | P0 (abstain well) |
| C41 | **Currently valid approval.** "NOC is valid today" | No public register found | KB&TPR 5-1 | State date of last evidence | None | Nasla Tower is still listed without a status note | Always for 'today' | P0 (abstain well) |

## The twelve product questions

| Question | Class | Reason |
|---|---|---|
| Does the project have an official sale NOC? | Partial coverage | Listed NOCs are clear. The register has gaps, so "no" cannot be concluded |
| Does the developer name match? | Public data | Builder is in every register row and in most sampled NOCs. Brand names need aliases |
| Does the location match the registered plot? | Public data | Plot is in the register. Needs an exact plot key |
| How many floors are documented? | Partial coverage | Floor text was found in 35 of 45 files, and some papers contradict themselves |
| Are the apartment sizes supported? | Partial coverage | Unit tables exist, but recent files are scans |
| Are the unit counts consistent? | Partial coverage | Same as above, with a row-sum check |
| Is the supplied NOC consistent with the published copy? | User-provided documents | Needs the user's copy. Field comparison works, file hash rarely will |
| What conditions apply? | Partial coverage | Usually on the back page in small print |
| Which approvals are missing? | Partial coverage | We can list what is not in evidence. We cannot say it was never granted |
| Has a revised approval or notice been published? | Partial coverage | Revisions and 52 warning entries are public, but status after issue is not |
| Which legal provisions are relevant? | Public data | Core law is available. Needs proofreading and legal review |
| What should a buyer request? | Public data | Regulations and the SBCA model agreement support a checklist |

Questions that need partnerships: live NOC status, occupancy certificates and title. Technically difficult: Urdu and stylised advertisements. Unsupported: fraud, safety, title, litigation-free and return claims.

## Scope exclusions

Title verification, ownership certification, fraud findings, investment advice, valuation, litigation history guarantees, property outside Karachi, tenancy, inheritance and agricultural land. The product should name the exclusion and say who can help.

## Verdict and safety model

**Eight conclusions that must stay separate:** a document exists; it applies to this project; a claim matches it; it applied on a given date; it is still valid; the project complies with law; title is clear; the purchase is financially safe. This product can support the first four. It can only give dated evidence on the fifth. It must not conclude the last three.

**Primary verdicts (4):** `SUPPORTED`, `CONTRADICTED`, `PARTIALLY_SUPPORTED`, `INSUFFICIENT_EVIDENCE`. These match the four-value shape the current code already uses.

**Status flags beside the verdict:** `CONFLICTING_RECORDS`, `AMBIGUOUS_PROJECT_MATCH`, `OUTSIDE_JURISDICTION`, `OUTSIDE_CORPUS_COVERAGE`, `REQUIRES_MANUAL_REVIEW`, `CURRENT_STATUS_UNKNOWN`. Reason: a claim can be contradicted and also need review, so one list cannot hold both.

**Evidence order for one fact:** (1) official approval document and its later revision, (2) government register row, (3) official notice, (4) developer document, (5) marketing, (6) user statement. For a legal question: Act and amendments, then regulations, then court decisions that interpret them, then guidance. A later decision on appeal replaces the earlier one, and both stay visible. A register row does not beat a document it conflicts with. The conflict is shown.

**Wording rules**

| Never say | Say instead |
|---|---|
| "No NOC exists" | "We did not find an NOC in the SBCA public register, checked on this date. The register has known gaps" |
| "Fraud" or "illegal" | "The advertised size differs from the approved document" |
| "The NOC is valid" | "An NOC dated X exists. We have no public source for its current status" |
| "Safe to buy" | List what was checked, what was not, and what to request |

No investment or safety score.
