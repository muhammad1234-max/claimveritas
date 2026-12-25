# Karachi property law corpus: summary

Phase 1B collected the law that an assistant on Karachi property would need, and split it into provisions that can be cited. It added no chat, no AI model and no change to the website.

## Result

| Item | Count |
|---|---|
| Legal instruments identified | 459 |
| Instruments with text held | 454 |
| Documents stored | 461 |
| Pages | 8,419 |
| Pages read by OCR | 881 |
| Scanned pages not read | 179 |
| Provisions | 40,840 |
| Provisions compared with the page image | 81 |
| Citations checked by machine | 40,661 |
| Citations that failed | 0 |
| Cross-references found | 19,320 |
| Cross-references resolved | 8,952 |
| Benchmark questions | 216 |

**Changed in Phase 2A.** These documents describe dataset `2026.12.25-1`. Dataset `2026.12.25-2` separates 124 regulations that were merged and corrects references. It has 40,964 provisions, 19,416 references (9,020 resolved) and 40,785 checked citations, 0 failed. See [corpus readiness](../retrieval/03_CORPUS_READINESS.md).

No provision is marked as confirmed current law, and no lawyer has reviewed the corpus.

## Findings that change answers

1. **The 2019 ban on land-use change was recalled.** The Federal Constitutional Court order in C.P.L.A. 815-K of 2016, dated 12 May 2026, recalls the Supreme Court orders of 21 December 2018 and 22 January 2019 (paragraph 16). Paragraph 15 says it does not make illegal construction legal. The order is marked "not approved for reporting". The authority's own withdrawal notice is known only from the press.
2. **Cantonments have their own rent law.** The Sindh Rented Premises Ordinance must not be used for a home in Clifton or another cantonment. The Cantonments Rent Restriction Act, 1963 applies there.
3. **The Land Revenue Act copy is behind.** It mentions none of the Sindh amendments that we hold.
4. **Section 28 and article 144 of the Limitation Act are shown as omitted** by Act II of 1995. An answer on adverse possession must not rely on them.
5. **Landlords must report tenants to the police within 48 hours** (Sindh Information of Temporary Residents Act, 2015, section 3).

## Strong and weak areas

The strongest areas are rent and eviction, disputes over possession, and transfer of property. For these, the main Acts are held as clean text.

The weakest are cantonment and DHA building rules, current commercial roads, tax and stamp rates, and inheritance shares under personal law. [Missing documents](13_MISSING_DOCUMENTS.md) says what to ask for.

## Can the next phase start?

Yes, for a limited assistant that quotes provisions, asks for missing facts and refuses when a source is absent. It must show the status of each source. See [future retrieval design](15_FUTURE_RETRIEVAL_ARCHITECTURE.md).


_Numbers come from dataset `2026.12.25-1` (`4e24735093170119`), built on 25 December 2026._
