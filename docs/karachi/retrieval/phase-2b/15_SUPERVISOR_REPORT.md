# ClaimVeritas Phase 2B report: search on new questions

For the supervisor. Date: 26 December 2026. Dataset `2026.12.25-2`. Settings `67a7efd076d70437`.

**Outcome.** The search is clearly better on questions it was not tuned for, and it is still not good enough for written answers. A right provision is in the first five for 62% of development questions measured as new ones (Phase 2A: 47%), and for 55% of the 31 old held-out questions (Phase 2A: 45%). The target is 80%.

"As unseen" means: for each development question, the patterns of the old term list that were made for it are ignored, and the weights come from other questions. It is an estimate for new questions, not a test with new questions.

**The weakest point is the statement about evidence.** On development questions the share of wrong "relevant" statements fell from 50% to 16%. On the old held-out questions it stayed at 59% (Phase 2A: 61%). So the new check is not proven, and nothing should rely on it.

**The release gate is not demonstrated.** There is no blind set, because no independent person has written questions yet. No lawyer has checked a label. Nothing was deployed, no hosted database was used, no language model was called, and no legal answer is written.

## Your eight questions

**1. Has the search become better on new questions?** Yes. On 167 development questions as unseen, 29 are won and 3 are lost. The gain is 15.6 points, with a 95% range of 9.6 to 21.6. The held-out result points the same way (14 to 17 of 31), but that set is small and not fresh.

**2. Which improvement helped most?** Better search signals: knowledge about each law, a general dictionary, and weights fitted on data. Together they bring 46.7% to 59.9%. The dictionary alone brings 44.3% to 55.1% when there is no list. The local reranker adds 2 more points in the first five and improves the order (MRR 0.454 to 0.501, after 0.370 in Phase 2A).

**3. Is the hand-written list still a major dependency?** Less, but yes. Without the topic list and with the reranker the search reaches 58.7%, against 62.3% with it. For topics that the list knows it still adds about 15 points. The new dictionary is hand-written too. It holds ordinary words and no question patterns.

**4. Does it hold back when evidence is weak?** Not reliably. See above.

**5. Is a language model for planning worth its cost?** Unknown. It is built and off. No real model was tested, because the use of a provider key had not been approved.

**6. Which subject is closest to an internal trial of answers?** Tenancy: 85% in the first five on 33 development questions as unseen. Building law follows with 80% on 20. Both need a person who reads every source.

**7. What independent evaluation is missing?** About 150 questions from people outside the project, labels by someone who did not build the search, a lawyer's review of at least 50, and a check of the dictionary by a daily writer of Roman Urdu. The workflow is ready.

**8. What prevents public use?** The points in 7, the unproven evidence statement, 45% failures on old held-out questions, no confirmation that any text is current law, unchecked scans, and unknown authority for many properties.

## The 27 items

**1. Start.** Branch `karachi-version`, commit `736fc3f`.

**2. Files.** New in `retrieval/`: `general`, `vocabulary`, `terminology`, `jurisdiction`, `planner`, `sufficiency`, `representation`, `questions`. New scripts: `retrieval_experiments.py`, `representation_experiment.py`, `question_set.py`. Extended: the evidence package, the local API, the explorer page, the browser test. Data and results in `data/karachi/retrieval/`, documents in `docs/karachi/retrieval/phase-2b/`. No migration.

**3. Baseline.** Phase 2A was reproduced: all 220 development questions gave the same order and status. Its results on the 43 held-out questions are also the same as in its report. Its stored results and settings are unchanged. A few of its code files were extended, and it still gives the same results.

**4. Causes of the weak result.** The term list was written after reading the questions and explains 33 points. For 28% of the legal points no search had the provision in its first fifty, for Urdu 55%. Joining lost another 9%, and a neighbouring section came first for 9%. See [diagnosis](02_BASELINE_DIAGNOSIS.md).

**5. Ceiling.** Points that any search had in its first fifty: 72% before, 83% now. A perfect ranking could not do better.

**6. Improvements in use.** One fitted score with visible parts, the general dictionary with matching by sound, the cleaned term list, area rules, reference counts, the reranker over ten, neighbours for reading, and separate evidence statements.

**7. Embedded again.** 0 chunks. A new wording was tested on 1,400 chunks and was not better.

**8. Term list.** 391 patterns were classified. 33 were specific to one question and were taken out. As unseen: no words by hand 44.3%, words taken from the laws 46.7%, dictionary 55.1%, list 53.9%, both 59.9%. A language model was not run.

**9. Laws first.** No gain. Keeping 3, 5 or 10 laws gives the same first ten and loses provisions further down. See [details](03_HIERARCHY_AND_WORDING.md).

**10. Area rules.** Four kinds of knowledge are kept apart, and a law is left out only with recorded proof. They add 3.6 points. On 16 made-up questions that name an authority no law of another area is left in the first five. The rule and the test use the same record, so this shows only that the rule works.

**11. Joining.** Seven designs compared. With the same signals the way of joining matters little (55 to 57% without reranker). See [ranking](06_RANKING_EXPERIMENTS.md).

**12 and 13. Language model and several searches.** Not tested with a real model. With fixtures, invented numbers, laws, facts and authorities are removed, and any failure leads to the normal search. Four paraphrases count as one search.

**14 to 16. Evidence.**

| | 2A, development | 2B, development | 2A, old held-out | 2B, old held-out |
|---|---|---|---|---|
| Said to be relevant | 148 of 188 | 89 of 188 | 36 of 43 | 22 of 43 |
| Of these wrong | 50% | 16% | 61% | 59% |
| Right evidence held back | 5% | 28% | 0% | 47% |
| Without an answer in the laws, called relevant | 1 of 21 | 1 of 21 | 7 of 12 | 6 of 12 |
| 20 new made-up questions without an answer | 9 | 1 | | |

**17. By subject (first five, as unseen, 2A then 2B).** Tenancy 67% and 85% (33 questions), building 65% and 80% (20), tax 100% and 100% (5), societies 29% and 71% (7), inheritance 38% and 69% (13), builders 50% and 60% (10), disputes 21% and 53% (19), sale 50% and 50% (22), consumer 43% and 43% (7), title 18% and 36% (11), zoning 45% and 36% (11), special areas 11% and 33% (9). Zoning became worse by one question.

**18. By language.** English 49% and 63% (137), Roman Urdu 40% and 55% (20), Urdu 30% and 70% (10). On the old held-out set, Roman Urdu 0 of 3 and Urdu 0 of 1 for both.

**19. All experiments.** 167 development questions, same corpus, labels and vectors.

| Design | Law in 5 | Provision first | Provision in 5 | Points in 10 | Points in 50 | MRR (95% range) | Other area in 5 |
|---|---|---|---|---|---|---|---|
| A. Frozen Phase 2A, list has seen the questions | 94.0% | 53.9% | 80.2% | 88.8% | 95.9% | 0.661 (0.60 to 0.72) | 2.1% |
| A. Frozen Phase 2A, as unseen | 70.7% | 28.1% | 46.7% | 56.2% | 70.2% | 0.370 (0.30 to 0.43) | 3.2% |
| A with its reranker, as unseen | 71.9% | 28.1% | 49.1% | 56.2% | 70.2% | 0.378 (0.31 to 0.44) | 3.2% |
| B. Meaning alone | 48.5% | 17.4% | 35.9% | 46.4% | 58.5% | 0.260 (0.21 to 0.32) | 18.9% |
| C. Phase 2A with the cleaned list, which has seen the questions | 91.0% | 51.5% | 73.7% | 84.0% | 90.5% | 0.626 (0.56 to 0.69) | 2.1% |
| D. Rank fusion, dictionary, area rules | 74.9% | 31.7% | 55.7% | 62.2% | 80.6% | 0.417 (0.35 to 0.48) | 0.0% |
| E. D with laws in parallel | 74.9% | 31.7% | 55.7% | 62.2% | 80.0% | 0.417 (0.35 to 0.48) | 0.0% |
| F. New wording of the index | 1,400-chunk sample only, no gain | | | | | | |
| G. Fitted signals | 76.6% | 31.1% | 56.3% | 66.3% | 81.7% | 0.436 (0.38 to 0.50) | 0.0% |
| H. Language model plan | not run | | | | | | |
| **I. Complete search, as unseen** | 78.4% | 40.7% | 62.3% | 65.4% | 78.7% | 0.501 (0.43 to 0.57) | 0.0% |
| I with the cleaned list, which has seen the questions | 89.2% | 46.1% | 75.4% | 81.5% | 93.4% | 0.600 (0.54 to 0.66) | 0.0% |

"Other area" counts only questions that name an authority. Evidence statements were measured for A and I (items 14 to 16). Real times are in item 20.

The complete table has 35 designs with all measures, languages and subjects.

| Target | Wanted | As unseen | Old held-out |
|---|---|---|---|
| Exact lookup | 100% | 100% (32 of 32) | |
| Right law in the first 5 | 90% | **78.4%, missed** | 90.3% |
| Right provision in the first 5 | 80% | **62.3%, missed** | **54.8%, missed** |
| Points in the first 10 | 80% | **65.4%, missed** | **48.9%, missed** |
| MRR | 0.65 | **0.501, missed** | **0.408, missed** |
| Quotation checks | 100% | 100% (2,542) | 100% (1,201) |
| Wrong "relevant" statements | under 5% | **16%, missed** | **59%, missed** |

**20. Speed and memory.** Complete search with evidence: median 1.4 s, P95 1.7 s. The reranker takes 1.2 s of this, the searches 0.11 s, joining 0.04 s, evidence 0.06 s. Without the reranker about 0.2 s. Memory 1.6 GB. Another program was using the processor. See [speed](11_PERFORMANCE.md).

**21. What still fails.** Words that are far from the law's words, neighbouring sections, tables, unknown authority, and the evidence statement. A provincial building law still comes first for one cantonment question. See [failures](10_FAILURES.md).

**22. Ready for an independent test?** The tools are: form, templates, check for private data, search for copies, split by situation, freezing, and one run per setting. The questions are not there. None was invented to fill the gap.

**23. Tests.** 461 offline tests and 73 database tests pass. Ten of the database tests use the real corpus and models. Lint, types, contract, secrets and zoning checks pass, and so do the browser tests for the explorer, the question form and zoning. No existing test was removed or weakened.

**24. Explorer.** The local page now compares Phase 2A, the improved search, its variant without reranker, laws in parallel and the planner. It shows the words searched, the area, laws left out, the first candidates before and after the reranker, and each statement. Screenshots are in the thread and not in Git, because they show source text.

**25. Commands.** See [Run it yourself](13_REPRODUCTION.md).

**26. Open debts.** No reviewed labels. The held-out set is used twice now. Two weights of the topic list were set by hand with the help of made-up questions. The rules for questions outside the laws caught only 5 of 40 new ones. The registry's area for the Building Control Ordinance needs a lawyer. The new search needs a file of vectors of 62 MB on disk.

**27. Next milestone.** Described below.

[Ten questions that Phase 2A missed](14_DEMONSTRATIONS.md) show real output of both systems. They were taken by a fixed rule, and a right provision reaches the first five in only two of them.

## What happened on the way

- A first version of the settings was frozen and then replaced, before the held-out questions were used. The made-up spelling questions had shown that Phase 2A was better on topics its list knows, because the new weights ignored the list. The weight of the list was raised.
- One check of the question form was started without the database setting and read from the older local `claimveritas` database. It was a single read that failed, and nothing was written. The command now explains the problem.
- One question to Threems is open: may the development questions, all written by an AI, be sent to the free Groq service with the key in the project?

## What I suggest

1. **Stop tuning on these questions.** Each further round fits 167 AI-made questions. The next real gain is knowledge about true questions.
2. **Make the next milestone small: collect and label.** 150 questions, tenancy and building first, with a law student for the labels. Then one blind run. This costs time, not money.
3. **Drop "under 5% wrong" as a target for the automatic statement**, and set it for a narrow case instead: tenancy only, with a named area. A small model on 188 questions cannot reach it for all subjects.
4. **If the blind result for tenancy passes 80%**, build an internal trial for tenancy where the page shows sources and a person writes the answer.
5. **Test the planner on 60 questions** if the use of a free provider is approved. It should help most with Urdu and with words that are far from the law.
6. **Ask a lawyer three questions first**: does the Building Control Ordinance apply in cantonments, does the Sindh rent law, and which text of the main laws is current.
