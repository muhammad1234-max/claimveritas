# Text extraction and OCR

| How the page was read | Pages |
|---|---|
| Text layer in the file | 7,214 |
| OCR layer that came with the file | 132 |
| Our OCR | 881 |
| Blank | 13 |
| Not read | 179 |

Pages are read from the file's own text first. OCR runs only on pages with no text or with text that is mostly not words. RapidOCR runs on this computer with no paid service. PyMuPDF is not used.

The unread pages include the Finance Act, 2026 (179 pages). It was skipped on purpose, because the held Income Tax Ordinance already includes its changes.

## Measured OCR accuracy

Six passages were typed from the page image and compared with the OCR text. This is a small sample, chosen to include poor scans. It is not an average for the corpus.

| Document | Page | Scan | Words | Wrong words | Wrong characters | Key items lost |
|---|---|---|---|---|---|---|
| kbtpr-am-r-am-08-apr-2024 | 1 | clear scan | 177 | 1.1% | 0.08% | 0 of 22 |
| kbtpr-am-r-am-07-aug-2025-01 | 1 | clear phone scan | 118 | 0.0% | 0.00% | 0 of 8 |
| sindh-succession-rules-2020 | 3 | clear Gazette scan | 191 | 1.6% | 0.18% | 0 of 18 |
| kda-rules-1983-01-02 | 1 | faded page with print showing through, notes in both margins | 247 | 40.1% | 22.36% | 5 of 36 |
| sindh-coop-rules-2020 | 5 | very noisy photocopy | 240 | 20.0% | 12.84% | 3 of 26 |
| kda-rules-2001 | 1 | photocopy of a law book | 156 | 6.4% | 0.81% | 0 of 7 |

Key items are numbers, dates, amounts and words such as "not", "shall" and "may". On the worst page the software lost "not" and "may", which can reverse a rule. Therefore:

- a page with OCR confidence below 0.95 is marked `REQUIRES_REVIEW`;
- its provisions are `QUARANTINED` and cannot be quoted;
- other OCR text is `OCR_UNVERIFIED`, which allows retrieval with a warning only.

## Status of provisions

| Status | Provisions |
|---|---|
| NATIVE_TEXT | 36,367 |
| OCR_UNVERIFIED | 3,612 |
| REQUIRES_REVIEW | 610 |
| UNREADABLE | 179 |
| VISUALLY_VERIFIED | 64 |
| PARTIALLY_VERIFIED | 8 |

## Tables

The Limitation Act's schedule has three columns, and the text layer mixes them up. A separate reader uses the position of each word. It read 185 time limits, and each one agrees with the title of its part except article 154. There the official copy prints "Thirty years", which looks like a misprint for days. The result is in `tables/limitation_periods.json`.

Other tables, such as tax and fee schedules, are kept as text. Their columns were not checked.


_Numbers come from dataset `2026.12.25-1` (`4e24735093170119`), built on 25 December 2026._
