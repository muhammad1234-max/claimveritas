# Citations

A citation is a provision identifier, a quotation, its position and the fingerprint of the file. Software makes and checks it. No AI model is involved.

```mermaid
flowchart LR
  Q[Quotation] --> P[Provision id]
  P --> O[Offsets in the stored text]
  O --> G[PDF page]
  G --> F[File with SHA-256]
  F --> U[Official address]
  P --> S[Version and status]
```

## The ten checks

1. The document is registered and stored.
2. The citation names the same version of the file.
3. The stored file still has the same fingerprint.
4. The provision exists.
5. The law, area and document belong together.
6. The parents exist and match.
7. The quotation stands at the recorded offsets.
8. The quotation was not changed.
9. The quotation starts on the recorded page.
10. The text quality is labelled correctly.

A quotation that is changed by one word fails check 8. A quotation from another section fails too.

## Result

40,661 citations were made, one for each provision with readable text. 0 failed. This shows that the links are consistent. It does not show that OCR text is right or that a law is current.

306 full citation records, for the provisions used by the question bank and the page audit, are in `validation/citation_records.json`.

## What software may do with each provision

| Permission | Provisions |
|---|---|
| EXACT_QUOTATION | 27,568 |
| HISTORICAL_ONLY | 5,433 |
| QUALIFIED_RETRIEVAL | 4,902 |
| REFERENCE_ONLY | 1,985 |
| QUARANTINED | 952 |


_Numbers come from dataset `2026.12.25-1` (`46e383e0bdfc2333`), built on 25 December 2026._
