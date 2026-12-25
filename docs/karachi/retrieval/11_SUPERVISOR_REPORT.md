# ClaimVeritas Phase 2A report: legal retrieval engine

For the supervisor. Date: 26 December 2026. Dataset `2026.12.25-2`.

**Outcome.** The search engine is built, tested and running on the project computer, but it is not good enough to connect to a language model that answers the public. On 31 labelled questions that it had never seen, it put a right provision in the first five results for 45%. The target was 80%. On the questions used for development it reached 80%, and that number is too good, because the list of legal terms was written after reading those questions.

What does work: exact lookup (32 of 32), citation checks (none failed), speed, and warnings about unchecked scans. Nothing was deployed, no hosted database was touched, and no language model writes text.

## Your six questions

**Is it reliable enough for a conversational LLM?** No. For 14 of the 29 held-out questions with labels that got `RELEVANT_EVIDENCE_FOUND`, no labelled provision was in the first ten. A model would answer from the wrong law and sound sure.

**Which areas are ready for preliminary answers?** None for the public. For an internal trial with a person reading every source, tenancy is the first candidate: 88% on 33 development questions and 5 of 7 held-out.

**Which areas must stay restricted?** Cantonments, DHA and other special areas; tax and stamp rates; building sizes and fees; inheritance shares; the status of a single property. Zoning also needs care, because its rules come from unchecked scans.

**What should be fixed first?**

1. Wrong authority. A question about a cantonment gets the provincial building law first.
2. The status. It must not say "relevant" only because two searches agree.
3. Dependence on the hand-written term list.
4. Joining. In 12 of 33 development failures, one search had the provision in its first five and the joined list lost it.
5. Tables. Rows for floors, time limits and stamp duty have too few words to be found.

**How much context should the model get?** About 6,000 to 8,000 tokens: the first five provisions, their exceptions, definitions and changes, and all warnings. The packages now have about 27,000 to 30,000 characters (median), which is roughly 7,000 tokens by estimate.

**What does it need to run?** Locally, what it uses now: 4 CPU cores, about 1 GB of memory for the search process (1.5 GB with the reranker), 443 MB of database, and no graphics card. Hosted, my estimate is 2 virtual CPUs, 2 to 4 GB of memory and PostgreSQL with pgvector and at least 1 GB of storage. I have not tested this or compared prices.

## The 30 items

**1. Start.** Branch `karachi-version`, commit `868996b`.

**2. Hardware.** Intel i7-4810MQ, 4 cores, 8 GB of memory with 1 to 3 GB free, Quadro K1100M with 2 GB (not usable). Everything runs on the processor.

**3. Files.** 40 code files changed: the package `retrieval/`, a local API, a local page, three scripts, tests and one migration. Data and documents are in `data/karachi/retrieval/` and `docs/karachi/retrieval/`. Phase 1B parsing was corrected.

**4. Migration.** `0007_legal_retrieval` adds 15 tables and can be reversed.

**5. Corpus counts.** The Phase 1B numbers were confirmed. 124 regulations were found merged into neighbours, not about 27, and were separated. Now 40,964 provisions, 19,416 references (9,020 resolved) and 40,785 checked citations, 0 failed. "Rule N" links pointed to section N of the same law and were corrected.

**6. Searchable provisions.** 40,785 indexed, 38,790 allowed as results.

**7. Allowed for exact quotation.** 34,294. Figures may be used from 32,993.

**8. Excluded.** 179, all unread pages of the Finance Act, 2026.

**9. Chunks.** 40,412, mean 157 tokens, largest 255. None cut off, none failed.

**10. Models compared.** multilingual-e5-small and -base, each in full and 8-bit form, and bge-small-en. bge-m3 was not measured, because it does not fit in the free memory.

**11. Chosen model.** multilingual-e5-small. The larger one was not better and was four times slower. The English model found nothing in Urdu.

**12. Embedding time.** 36,225 vectors in 48 minutes. 4,096 others were made in earlier runs.

**13. Storage.** 443 MB in total, of which 83 MB are the vector index.

**14. Memory.** Search process 0.95 GB in use and 1.3 GB at its peak. With the reranker, 1.5 GB at its peak.

**15 to 20. Results.** Share of questions with a right provision in the first five:

| | Development (167) | Development, old labels (141) | Held-out (31) |
|---|---|---|---|
| A Words and exact lookup | 82.0% | 78.0% | 32.3% |
| B Meaning alone | 65.9% | 59.6% | 48.4% |
| C Both joined | 80.2% | 73.1% | 45.2% |
| D Joined and reranked | 80.8% | 72.3% | 45.2% |
| E Joined with references | 80.2% | 73.1% | 45.2% |
| F Recommended (same as E) | 80.2% | 73.1% | 45.2% |
| F: right law in the first five | 94.0% | 90.1% | 77.4% |
| F: Recall@10 | 88.8% | 63.8% | 36.0% |
| F: MRR | 0.661 | 0.584 | 0.301 |

The held-out set has the "old labels" kind, so the middle column is the fair comparison. With 31 questions, 45% has a 95% range of 29% to 62%. Reranking brought no clear gain and takes one to four seconds, so it is off. References recovered 3 of 24 missed points on development questions and 5 of 52 on held-out ones.

**21. By area (development, provision in the first five).** Builders 100% (10 questions), tax 100% (5), tenancy 88% (33), consumer 86% (7), disputes 84% (19), sale 82% (22), building 80% (20), inheritance 77% (13), title 73% (11), zoning 73% (11), societies 71% (7), special areas 33% (9). The groups are small.

**22. By language (development).** English 79% (137), Roman Urdu 90% (20), Urdu 80% (10). Held-out: Roman Urdu 0 of 3 and Urdu 0 of 1. The Urdu results are not proven.

**23. Citations.** 3,778 development and 707 held-out citations checked, 0 failed. The check compares words, position, page, file and link. It does not check whether the law is in force.

**24. Speed.** Recommended search: median 200 to 520 ms and P95 247 to 760 ms, depending on the load of the laptop. Word search alone: P95 76 to 246 ms.

**25. Failures.** All 33 development failures are listed with cause and remedy in the [results](08_RESULTS.md). Main causes: neighbouring section ranked first (11), missing terms (8), joining (3), tables (3).

**26. Tests.** 380 offline and 41 database tests pass, four of them with the real corpus and model. Lint, types, contract check, secrets check, the zoning browser test and the new explorer browser test pass. The database tests skipped in Phase 1B now run and pass.

**27. Explorer.** A local page at `/dev/retrieval`. Screenshots are attached in the thread, not stored in Git. The page returns 404 in a production build.

**28. Commands.** See [Run it yourself](09_REPRODUCTION.md).

**29. Open debts.** No lawyer has checked any label. The held-out set is used up. The corpus still has 3,726 provisions from unchecked scans and 610 from weak ones. Some headings carry leftovers of a table of contents.

**30. Next milestone.** Phase 2B, described below.

Ten real questions with their full results are in the [demonstrations](12_DEMONSTRATIONS.md). Two of them show wrong or misleading results on purpose.

## Mistakes made in this phase

- Migrations and an import first ran on the older local `claimveritas` database, because a setting was lost between commands. Only new tables were affected. They were removed, and the old rows were counted and are intact.
- The first import placed text one character off per page. The citation check caught it. It was corrected, and an index check now guards against it.

## What I suggest for Phase 2B

1. **Do not start the language model yet.** Repair the search first and measure again.
2. **Get new questions from people.** About 150 from friends, tenants, agents or public forums, reworded, without names. The person who tunes the search must not see them. The current sets came from one author, an AI.
3. **Have a law student or lawyer check about 50 labels**, tenancy first.
4. **Choose the authority before searching**: SBCA, a cantonment board, DHA, or ask the user.
5. **Make the status stricter.** Test it on questions with no good source, and accept more "not enough evidence".
6. **Reduce the term list.** Compare it with a larger multilingual model on a computer with 16 GB of memory.
7. **Set a gate for the language model:** on new questions, 80% in the first five for one area and under 5% false "relevant" status. Start with tenancy only.

The brief asked for targets and one held-out run, and both proved useful. I would add a rule for next time: whoever writes the term list should not have read the test questions.
