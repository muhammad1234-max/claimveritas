# Karachi property law corpus

Public index of 459 legal instruments and 40,840 provisions. The full text is not here, because reuse rights are not clear. It is rebuilt locally from the official addresses.

| Path | Holds |
|---|---|
| `source_registry.json` | Every document address and its publisher |
| `acquisition_manifest.json` | What was downloaded, when, and its SHA-256 |
| `instrument_registry.json` | Each law, its area, role and status |
| `instruments/` | Numbers, dates and amendment links read from the text |
| `provisions/` | One file for each document: identifiers, offsets, pages, status |
| `amendments/` | Changes and amendment footnotes |
| `references/` | Cross-references, and laws that are named but not held |
| `tables/` | Time limits from the Limitation Act |
| `coverage/` | Question bank, clarification rules, coverage and missing documents |
| `validation/` | Check results, page audit, OCR accuracy and citation records |
| `progress_manifest.json` | State of the work and the next action |
| `dataset_manifest.json` | Version and fingerprint of every file |

No provision is confirmed as current law, and no lawyer has reviewed it. Do not use it as legal advice.

Documentation: [`docs/karachi/legal-corpus/`](../../../docs/karachi/legal-corpus/01_EXECUTIVE_SUMMARY.md)
