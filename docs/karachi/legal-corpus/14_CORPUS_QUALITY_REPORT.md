# Quality

## Structure checks

40,840 provisions were checked for unique identifiers, valid parents, offsets in order and matching fingerprints. Problems found: 0.

## Comparison with page images

81 provisions from 19 documents were read beside the page image. No wrong word was found in this sample. Ten of them are OCR text from two clear pages of the 2002 building regulations. The rest have a text layer, so the result says little about OCR pages.

| Result | Provisions |
|---|---|
| VISUALLY_VERIFIED | 64 |
| PARTIALLY_VERIFIED | 8 |
| REQUIRES_REVIEW | 9 |

| Observation | Provisions |
|---|---|
| Margin heading follows the text of the section | 15 |
| The period of limitation is not beside its own entry, because the table was read by column | 9 |
| Editor's notes are inside the text | 5 |
| The next group title is at the end | 1 |
| A page number line is inside the original text. The cleaned text removes it | 1 |
| The running title and chapter title of the next page are at the end | 1 |
| The running title of the next page is at the end | 1 |
| Before the fix, this paragraph also held the signature block and another judge's note | 1 |
| A stray footnote mark is at the end | 1 |
| OCR added a stray dot | 1 |
| Stored heading comes from the contents list and lacks the word "by" | 1 |
| The opening bracket of section 15-A is at the end | 1 |
| Heading brackets are out of place, as in the source | 1 |

The reader was the AI assistant that built the corpus. It is not a lawyer and not an independent second reader. The sample mixes random pages with pages chosen for their importance.

The comparison led to these fixes:

- footnotes inside a section are now flagged;
- the next chapter's title is no longer attached to a section;
- a second judge's note is no longer stored as the last paragraph of an order;
- the Limitation Act's table is read by position;
- about 230 amended or tightly printed rules in the 2002 building regulations are now separate provisions. They had been joined to the rule before them.

## OCR

See [text extraction and OCR](07_EXTRACTION_AND_OCR_REPORT.md). Clear scans had 0% to 1.6% wrong words. The two worst scans had 20% and 40%.

## By domain

| Domain | Provisions | Compared with image | OCR or review | References resolved / found |
|---|---|---|---|---|
| A. Building control and construction | 12,010 | 18 | 2,110 | 984 / 2028 |
| B. Zoning, land use and commercialization | 10,855 | 16 | 2,270 | 911 / 2043 |
| C. Tenancy, rent and eviction | 1,494 | 10 | 0 | 314 / 755 |
| D. Purchase, sale and transfer | 3,562 | 8 | 24 | 728 / 1472 |
| E. Ownership, title and land records | 4,903 | 13 | 128 | 1223 / 2024 |
| F. Inheritance, succession and gifts | 3,267 | 12 | 56 | 801 / 1310 |
| G. Property disputes and illegal possession | 6,770 | 13 | 15 | 1160 / 1815 |
| H. Builders, developers and apartment buyers | 4,418 | 19 | 1,804 | 348 / 572 |
| I. Consumer protection and misrepresentation | 638 | 2 | 0 | 107 / 168 |
| J. Cooperative housing societies | 1,119 | 4 | 107 | 301 / 440 |
| K. Cantonments, DHA and special authorities | 9,185 | 6 | 1,408 | 814 / 1243 |
| L. Property taxes, fees and duties | 10,803 | 2 | 221 | 4492 / 10675 |
| M. Mortgages, financing and security | 1,986 | 3 | 8 | 595 / 685 |
| N. Land categories, acquisition, heritage and environment | 7,461 | 16 | 755 | 1186 / 2285 |

## Personal data

Files were scanned for CNIC numbers, phone numbers and email addresses. None is in the public dataset. Judgments are listed by case number, without the names of the parties.

## Not done

- No lawyer has reviewed anything.
- The amendment links and question labels were not checked one by one.
- Fee and tax tables were not checked.


_Numbers come from dataset `2026.12.25-1` (`46e383e0bdfc2333`), built on 25 December 2026._
