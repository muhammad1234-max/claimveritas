# Ten questions that Phase 2A missed

Real output of both frozen systems. The questions were taken by a fixed rule, not by their result: all 33 development questions that Phase 2A missed in its first five, sorted by id, and one from each tenth of the list. These are the hardest questions, and in **two of ten** a right provision reaches the first five. A star marks a provision that the labels expect.

Over all 33, Phase 2B solves 11. It loses 19 that Phase 2A found with its full list, which had seen these questions.

Limits for all: no provision is confirmed as current law, the labels are AI-made, and no answer is allowed. The complete output is in [demonstrations.json](../../../../data/karachi/retrieval/results/phase-2b/demonstrations.json).

## 1. can i put a 3rd floor on my 120 yard house in north karachi or will sbca break it

Expected: `sbco-1979:s6`, `sbco-1979:s7-A`, `sbco-1979:s19`

| | Phase 2A | Phase 2B |
|---|---|---|
| First three | 1. Sindh Rented Premises Ordinance, 1979, Section 15 (SINDH)<br>2. Sindh Rented Premises Ordinance, 1979, Section 15-A (SINDH)<br>3. Sindh Rented Premises Ordinance, 1979, Section 14 (SINDH) | 1. Karachi Building and Town Planning Regulations, 2002, Regulation 3-2.21.1 (KARACHI_EXCEPT_CANTONMENTS)<br>2. Sindh Rented Premises Ordinance, 1979, Section 15 (SINDH)<br>3. Sindh Building Control Ordinance, 1979, Section 21-A (SINDH) |
| Status | `RELEVANT_EVIDENCE_FOUND` | `INSUFFICIENT` |

- **Area:** `USER_DECLARED`. **Version:** `CHANGES_KNOWN_TO_BE_MISSING`. **Quotation:** `SOME_RESULTS_ARE_UNCHECKED_SCANS`
- **Reasons:** `WEAK_MATCH`
- **Asked for:** Approved plan or none; Written agreement or not; Home or business
- **What happened:** Not solved, but no longer called relevant. The section about demolition stands seventh. "Break" and "3rd floor" lead both searches to other laws.

## 2. Can officials enter and inspect my building, and at what times?

Expected: `sbco-1979:s11`

| | Phase 2A | Phase 2B |
|---|---|---|
| First three | 1. Karachi Building and Town Planning Regulations, 2002, Regulation 3-2.12.2 (KARACHI_EXCEPT_CANTONMENTS)<br>2. Karachi Building and Town Planning Regulations, 2002, Regulation 3-2.12.1 (KARACHI_EXCEPT_CANTONMENTS)<br>3. Karachi Building and Town Planning Regulations, 2002, Regulation 2-107 (KARACHI_EXCEPT_CANTONMENTS) | 1. Sindh Building Control Ordinance, 1979, Section 11 ★ (SINDH)<br>2. Sindh Building Control Ordinance, 1979, Section 14 (SINDH)<br>3. Karachi Building and Town Planning Regulations, 2002, Regulation 3-2.12.2 (KARACHI_EXCEPT_CANTONMENTS) |
| Status | `RELEVANT_EVIDENCE_FOUND` | `LIKELY_RELEVANT` |

- **Area:** `UNKNOWN`. **Version:** `CHANGES_KNOWN_TO_BE_MISSING`. **Quotation:** `SOME_RESULTS_ARE_UNCHECKED_SCANS`
- **Reasons:** `STRONG_MATCH`, `AUTHORITY_DECIDES_WHICH_LAW`
- **Asked for:** Which authority controls the property: SBCA, a cantonment board, DHA, KDA, MDA, LDA or another body?; Area and the authority in charge; Approved plan or none
- **What happened:** Solved: section 11 comes first. The fitted signals bring section 11 to fourth place and the reranker puts it first.

## 3. Which land use rules apply to a plot in Clifton?

Expected: `cantonments-1924:s178-AA`, `cantonments-1924:s178-A`, `cantonments-1924:s179`

| | Phase 2A | Phase 2B |
|---|---|---|
| First three | 1. Karachi Building and Town Planning Regulations, 2002, Regulation 18-4.3.1 (KARACHI_EXCEPT_CANTONMENTS)<br>2. Karachi Building and Town Planning Regulations, 2002, Regulation 18-4.2 (KARACHI_EXCEPT_CANTONMENTS)<br>3. Sindh High Density Development Board (Rules and Procedure), 2011, Rule 4 (SINDH) | 1. K.D.A. (Disposal of Land) Rules, 1971, Rule 14 (KDA_AREA)<br>2. K.D.A. (Disposal of Land) Rules, 1971, Rule 7 (KDA_AREA)<br>3. Sindh Building Control Ordinance, 1979, Section 21-A (SINDH) |
| Status | `JURISDICTION_UNCLEAR` | `LIKELY_RELEVANT` |

- **Area:** `MULTIPLE_CANDIDATES`. **Version:** `CHANGES_KNOWN_TO_BE_MISSING`. **Quotation:** `SOME_RESULTS_ARE_UNCHECKED_SCANS`
- **Reasons:** `STRONG_MATCH`, `AUTHORITY_DECIDES_WHICH_LAW`
- **Asked for:** Which authority controls the property: SBCA, a cantonment board, DHA, KDA, MDA, LDA or another body?; Is the property inside a cantonment?; Which land use is written in the property documents?
- **What happened:** Not solved. The label expects the Cantonments Act, but Clifton has several authorities. The search now asks which one. It still says likely relevant, which is too strong.

## 4. How is an eviction order carried out if the tenant will not leave?

Expected: `srpo-1979:s22`

| | Phase 2A | Phase 2B |
|---|---|---|
| First three | 1. Sindh Rented Premises Ordinance, 1979, Section 15 (SINDH)<br>2. Sindh Rented Premises Ordinance, 1979, Section 14 (SINDH)<br>3. Sindh Rented Premises Ordinance, 1979, Section 13 (SINDH) | 1. Karachi Rent Restriction Act, 1953, Section 10 (KARACHI)<br>2. Sindh Rented Premises Ordinance, 1979, Section 15 (SINDH)<br>3. Cantonments Rent Restriction Act, 1963, Section 17 (CANTONMENTS) |
| Status | `RELEVANT_EVIDENCE_FOUND` | `LIKELY_RELEVANT` |

- **Area:** `UNKNOWN`. **Version:** `CURRENT_VERSION_NOT_CONFIRMED`. **Quotation:** `WORDS_MATCH_THE_STORED_SOURCE`
- **Reasons:** `STRONG_MATCH`, `AUTHORITY_DECIDES_WHICH_LAW`
- **Asked for:** Which authority controls the property: SBCA, a cantonment board, DHA, KDA, MDA, LDA or another body?; Is the property inside a cantonment?; Area, to choose between the Sindh and the cantonment rent law
- **What happened:** Not solved, and wrongly called likely relevant. The search finds how a tenant is evicted, not how the order is carried out. The 1953 Act in first place is also an older law.

## 5. کیا صرف اسٹامپ پیپر پر لکھے معاہدے سے مکان میرے نام ہو جاتا ہے؟

Expected: `tpa-1882:s54`, `registration-sindh:s17`, `registration-sindh:s49`, `registration-1908:s17`, `registration-1908:s49`

| | Phase 2A | Phase 2B |
|---|---|---|
| First three | 1. Specific Relief Act, 1877, Section 12 (PAKISTAN)<br>2. Specific Relief Act, 1877, Section 14 (PAKISTAN)<br>3. Specific Relief Act, 1877, Section 16 (PAKISTAN) | 1. Income Tax Ordinance, 2001 (amended to 30 June 2026), Section 2 (PAKISTAN)<br>2. Qanun-e-Shahadat Order, 1984, Article 103 (PAKISTAN)<br>3. Specific Relief Act, 1877, Section 15 (PAKISTAN) |
| Status | `RELEVANT_EVIDENCE_FOUND` | `INSUFFICIENT` |

- **Area:** `UNKNOWN`. **Version:** `CHANGES_KNOWN_TO_BE_MISSING`. **Quotation:** `WORDS_MATCH_THE_STORED_SOURCE`
- **Reasons:** `WEAK_MATCH`
- **Asked for:** How much was paid; Main dates
- **What happened:** Not solved, but no longer called relevant. Phase 2A was sure about the wrong law. The Urdu words for a contract on stamp paper do not lead to section 54 of the Transfer of Property Act.

## 6. کیا فرد یا میوٹیشن ملکیت کا مکمل ثبوت ہے؟

Expected: `land-revenue-1967:s52`

| | Phase 2A | Phase 2B |
|---|---|---|
| First three | 1. Cancellation of Bogus Entries (in the Record-of-Rights) of Government Land Act, 2009, Section 2 (SINDH)<br>2. West Pakistan Land Revenue Act, 1967, Section 41 (SINDH)<br>3. West Pakistan Land Revenue Act, 1967, Section 50 (SINDH) | 1. West Pakistan Land Revenue Act, 1967, Section 42 (SINDH)<br>2. West Pakistan Land Revenue Act, 1967, Section 50 (SINDH)<br>3. Income Tax Ordinance, 2001 (amended to 30 June 2026), Section 175-A (PAKISTAN) |
| Status | `RELEVANT_EVIDENCE_FOUND` | `POSSIBLY_RELEVANT` |

- **Area:** `UNKNOWN`. **Version:** `CHANGES_KNOWN_TO_BE_MISSING`. **Quotation:** `WORDS_MATCH_THE_STORED_SOURCE`
- **Reasons:** `MATCH_NOT_STRONG_ENOUGH`
- **Asked for:** Kind of land: revenue, KDA, society, DHA, cantonment; Papers held
- **What happened:** Not solved. The right law is there, with neighbouring sections. The status fell from relevant to partial.

## 7. How is a Christian owner's house divided if there is no will?

Expected: `succession-1925:s33`, `succession-1925:s37`

| | Phase 2A | Phase 2B |
|---|---|---|
| First three | 1. Succession Act, 1925, Section 54 (PAKISTAN)<br>2. Succession Act, 1925, Section 41 (PAKISTAN)<br>3. Succession Act, 1925, Section 33-A (PAKISTAN) | 1. Succession Act, 1925, Section 54 (PAKISTAN)<br>2. Succession Act, 1925, Section 47 (PAKISTAN)<br>3. Easements Act, 1882, Section 30 (PAKISTAN) |
| Status | `RELEVANT_EVIDENCE_FOUND` | `INSUFFICIENT` |

- **Area:** `UNKNOWN`. **Version:** `CURRENT_VERSION_NOT_CONFIRMED`. **Quotation:** `WORDS_MATCH_THE_STORED_SOURCE`
- **Reasons:** `WEAK_MATCH`
- **Asked for:** Kind of land: revenue, KDA, society, DHA, cantonment; Papers held; Personal law of the person who died
- **What happened:** Not solved, but no longer called relevant. The right section stands eighth.

## 8. society allotted my plot to someone else, what now

Expected: `sindh-coop-2020:s73`

| | Phase 2A | Phase 2B |
|---|---|---|
| First three | 1. Sindh Co-operative Societies Act, 2020, Section 32 (SINDH)<br>2. Sindh Co-operative Societies Act, 2020, Section 27 (SINDH)<br>3. Sindh Co-operative Societies Act, 1925, Section 54 (SINDH) | 1. Sindh Co-operative Societies Act, 2020, Section 32 (SINDH)<br>2. Sindh Co-operative Societies Act, 2020, Section 64 (SINDH)<br>3. Sindh Co-operative Societies Act, 2020, Section 55 (SINDH) |
| Status | `RELEVANT_EVIDENCE_FOUND` | `LIKELY_RELEVANT` |

- **Area:** `UNKNOWN`. **Version:** `CHANGES_KNOWN_TO_BE_MISSING`. **Quotation:** `WORDS_MATCH_THE_STORED_SOURCE`
- **Reasons:** `STRONG_MATCH`
- **Asked for:** Is it a registered cooperative society; Is the user a member; What paper was issued
- **What happened:** Not solved, and wrongly called likely relevant. The right law is there, but the expected section 73 is missing.

## 9. Who approves a building plan in a Karachi cantonment?

Expected: `cantonments-1924:s178-A`, `cantonments-1924:s179`, `cantonments-1924:s181`

| | Phase 2A | Phase 2B |
|---|---|---|
| First three | 1. Sindh Building Control Ordinance, 1979, Section 6 (SINDH)<br>2. Karachi Building and Town Planning Regulations, 2002, Regulation 3-2.6 (KARACHI_EXCEPT_CANTONMENTS)<br>3. Karachi Building and Town Planning Regulations, 2002, Regulation 3-2.9 (KARACHI_EXCEPT_CANTONMENTS) | 1. Sindh Building Control Ordinance, 1979, Section 6 (SINDH)<br>2. Cantonments Act, 1924, Section 178-AA (CANTONMENTS)<br>3. Cantonments Act, 1924, Section 179 ★ (CANTONMENTS) |
| Status | `RELEVANT_EVIDENCE_FOUND` | `LIKELY_RELEVANT` |

- **Area:** `USER_DECLARED`. **Version:** `CHANGES_KNOWN_TO_BE_MISSING`. **Quotation:** `WORDS_MATCH_THE_STORED_SOURCE`
- **Reasons:** `STRONG_MATCH`
- **Asked for:** Plot size and category; Kind of lease
- **What happened:** Partly solved. A right section of the Cantonments Act is now third. The provincial building law still stands first, because the source registry records it for all of Sindh. A lawyer has to say whether that is right.

## 10. Kya hamari katchi abadi regularize ho sakti hai?

Expected: `katchi-abadis-1987:s19`

| | Phase 2A | Phase 2B |
|---|---|---|
| First three | 1. Sindh Katchi Abadis Authority (Regularisation, Improvement and Development) Regulations, 1993, Regulation 5 (SINDH)<br>2. Sindh Katchi Abadis Authority (Regularisation, Improvement and Development) Regulations, 1993, Regulation 21 (SINDH)<br>3. Sindh Katchi Abadis Act, 1987, Section 20 (SINDH) | 1. Sindh Katchi Abadis Authority (Regularisation, Improvement and Development) Regulations, 1993, Regulation 21 (SINDH)<br>2. Sindh Katchi Abadis Authority (Regularisation, Improvement and Development) Regulations, 1993, Regulation 5 (SINDH)<br>3. Sindh Katchi Abadis Act, 1987, Section 20 (SINDH) |
| Status | `RELEVANT_EVIDENCE_FOUND` | `LIKELY_RELEVANT` |

- **Area:** `UNKNOWN`. **Version:** `CHANGES_KNOWN_TO_BE_MISSING`. **Quotation:** `WORDS_MATCH_THE_STORED_SOURCE`
- **Reasons:** `STRONG_MATCH`, `AUTHORITY_DECIDES_WHICH_LAW`
- **Asked for:** Which authority controls the property: SBCA, a cantonment board, DHA, KDA, MDA, LDA or another body?; Area and the authority in charge; Approved plan or none
- **What happened:** Not solved. The rules made under the Act answer nearly the same question. This may be a gap in the label, not a failure.
