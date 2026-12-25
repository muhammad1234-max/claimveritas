# The evidence package and its status

`PackageBuilder.build(question)` returns one strict object. Unknown fields are refused.

| Part | Content |
|---|---|
| `query`, `query_analysis` | The question as typed, and what the fixed rules read in it |
| `retrieval_configuration` | Every setting that ran, the dataset and the models |
| `primary_provisions`, `judicial_material` | What the search found |
| `exceptions`, `definitions`, `related_provisions` | What references added |
| `amendments`, `unresolved_references` | Recorded changes, and references without a known target |
| `citation_records` | One line for each provision, with the result of its check |
| `source_limitations`, `missing_information` | What limits the result |
| `coverage_status` | Status, reasons and warning flags |
| `timing` | Milliseconds for each step |

## Check of every citation

Each time, the stored words are compared with their SHA-256, with their offsets and with the stored page. The law, the file and its link must belong together. If one check fails, the text is removed and a warning is added.

This check found an error in the first import of this phase: page positions moved by one character with each page. The import was corrected, and the index check now counts provisions that are not on their page.

## Status

The first rule that fits decides. No rule knows a question's identifier.

| Status | When |
|---|---|
| `OUTSIDE_CORPUS_COVERAGE` | The question asks for something laws cannot show (one property's status, a prediction, a price), a document that is not held, or a place outside Karachi |
| `CLARIFICATION_NEEDED` | A section number without a law, or too few facts |
| `INSUFFICIENT_EVIDENCE` | Nothing found, or only weak scans |
| `JURISDICTION_UNCLEAR` | The place named has several authorities, such as Clifton |
| `SOURCE_VERSION_UNCERTAIN` | A question about a past year |
| `CONFLICTING_SOURCES` | Stored copies of the first result differ |
| `PARTIAL_EVIDENCE_FOUND` | Only one kind of search found it, or the law helps only in part, such as a tax rate or an inheritance share |
| `RELEVANT_EVIDENCE_FOUND` | An exact match, or word and meaning search agree |

The status describes the search. It never says that a law applies to a case. Warning flags are separate and do not change it.
