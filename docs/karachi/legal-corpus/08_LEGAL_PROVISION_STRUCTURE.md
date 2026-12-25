# How the law is split

| Kind | Count |
|---|---|
| SUBSECTION | 11,047 |
| CLAUSE | 8,853 |
| REGULATION | 8,045 |
| SECTION | 7,852 |
| SCHEDULE_ITEM | 1,437 |
| PARAGRAPH | 1,431 |
| RULE | 896 |
| ARTICLE | 609 |
| PAGE | 527 |
| SCHEDULE | 91 |
| ORDER | 52 |

Each provision has a stable identifier, for example `srpo-1979--sja:s15.2.a`: document, section, subsection, clause. `~2` marks a number that the source prints twice.

```mermaid
flowchart TD
  I[Instrument: Rented Premises Ordinance] --> D1[Document: Judicial Academy copy]
  I --> D2[Document: other copy]
  D1 --> S[Section 15]
  S --> SS[Subsection 2]
  SS --> C1[Clause ii]
  SS --> C2[Clause iii]
  C2 --> C3[Sub-clause a]
  S -.flag.-> P[Has a proviso]
  S -.flag.-> N[Editor's note inside]
```

## What each record holds

Kind, number, parent, heading, start and end offsets, PDF pages, printed page, SHA-256 of the text, language, text status and flags. The text itself is not in the public index.

## Flags

- `HAS_PROVISO`, `HAS_EXPLANATION`: quote the whole section, not one clause.
- `OMITTED_TEXT`: the copy shows asterisks where words were removed.
- `EDITOR_NOTE_INSIDE`: a footnote sits inside the text. Quotation is limited.
- `COLUMNS_MIXED`: a table row whose columns are out of order. It cannot be quoted.

## Known limits

- Margin headings in Sindh Code files often appear after the text of the section.
- Judgments are split by paragraph number. A note by another judge is stored separately.
- Forms and pages without numbering are stored page by page.
- In the 2002 building regulations, 27 amended entries are still joined to the entry before them, mostly definitions such as 2-12a.
- A few sections are missing from the split: Suits Valuation Act s. 11, High Density Rules r. 11, and several in the Railways Act.


_Numbers come from dataset `2026.12.25-1` (`4e24735093170119`), built on 25 December 2026._
