# ClaimVeritas Phase 2C report: independent test of the search

For the supervisor. Date: 26 December 2026.

> The answer key is a draft written by an AI. No lawyer has reviewed it. All numbers show agreement with that key and not legal correctness. Ranges are 95% intervals.

**Outcome.** The frozen Phase 2B search failed every accuracy target on 150 new questions. It put a cited provision in the first five results for 39.3% (53/135), 31.4% to 47.7%, against a target of 80%. Do not connect it to a model that answers people. The main reason is that everyday questions do not reach the right section. Missing law is not the reason.

| Measure | Value | 95% interval | Target | Result |
|---|---|---|---|---|
| Right provision in the first five | 39.3% | 31.4% to 47.7% | 80% | Failed |
| Right law in the first five | 74.1% | 66.1% to 80.7% | 90% | Failed |
| Recall@10 | 28.0% | 22.1% to 34.0% | 85% | Failed |
| MRR | 0.266 | 0.205 to 0.327 | 0.600 | Failed |
| False positive rate of "relevant" | 13.6% | 8.0% to 22.3% | under 5% | Failed |
| Wrong share of "relevant" | 36.4% | 22.2% to 53.4% | under 5% | Failed |
| Citation checks | 100.0% |  | 100% | Passed |
| 95% of searches within | 1.71 s | 1.60 to 1.92 s | 2 s | Passed |
| Wrong area first, when said relevant | 4 |  | 0 | Failed |
| Clarification cases with a signal | 57.7% | 44.2% to 70.1% | none given | Reported |

## Comparison with earlier phases

| Measurement | Questions | Right provision in 5 | Right law in 5 | Recall@10 | MRR | Wrong share of "relevant" |
|---|---|---|---|---|---|---|
| Phase 2A, held-out (historical) | 31 | 45.2% (14/31) | 77.4% | 36.0% | 0.301 | not the same statement |
| Phase 2B, development questions treated as unseen | 167 | 62.3% | 78.4% | 65.4% | 0.501 | 16% |
| Phase 2B, the used held-out set again | 31 | 54.8% (17/31) | 90.3% | 48.9% | 0.408 | 59% |
| **Phase 2C, new questions, Phase 2B search** | 135 | 39.3% (53/135) | 74.1% (100/135) | 28.0% | 0.266 | 36.4% (12/33) |
| Phase 2C, new questions, Phase 2A search | 135 | 33.3% (45/135) | 67.4% (91/135) | 23.7% | 0.236 | not measured |

Only the last two rows can be compared with each other: same questions, same key. The first three rows use other questions, other labels and fewer required provisions for each question.

On the same questions Phase 2B won 20 and lost 12 against Phase 2A (p = 0.22). The gain is not proven.

## The 45 questions

**What was tested**

1. Phase 2B, commit `4c8e19b1`, settings `67a7efd076d70437`, query planner off.
2. Dataset `2026.12.25-2`: 459 instruments and 40,964 stored provisions.
3. Yes. 606 files, the models and the database content were hashed before the run and were unchanged after it.
4. Yes for the search. It received only the question text, and the private folder was closed during the run.
5. The questions were displayed to the assistants that built and coordinated this evaluation, before the protocol was written. The key was not. The search was committed before the files arrived. Both files are also in the private project chat.
6. Yes. 150 of 150, once, with no error.
7. None word for word. 4 were close in meaning to older questions. Without them the result is 37.9% (50/132), 30.1% to 46.4%.

**Mapping and coverage**

8. 474 of 488 references to written law. In total there are 526 references, and 38 are to courts, offices or notices.
9. 126 questions have a target and a complete mapping. 135 have at least one target.
10. 9 could not be judged for the search: 8 because of the key and 1 because of the mapping. 6 more are controls.
11. No law was missing as a whole. Four provisions were: one building regulation of 2002, one of the 2023 amendment, section 27A of the Stamp Act and section 12 of the Registration (Sindh Amendment) Act 2024.
12. No amending law is proven missing. The building amendment of 2005 is held under a file name that does not prove its identity, and the 2023 one is poorly divided. A person must check both.

**Results**

13. 39.3% (53/135), 31.4% to 47.7%.
14. 74.1% (100/135), 66.1% to 80.7%.
15. 28.0% (37.8/135), 22.1% to 34.0%.
16. 0.266, 0.205 to 0.327.
17. All cited provisions in the first five: 8.9% (12/135), 5.2% to 14.9%. In the first ten: 12.6% (17/135), 8.0% to 19.2%.
18. English: 35.6% (16/45), 23.2% to 50.2%.
19. Urdu: 40.4% (19/47), 27.6% to 54.7%.
20. Roman Urdu: 41.9% (18/43), 28.4% to 56.7%. The three languages cannot be told apart statistically.
21. Purchase and transfer: 56.0% (14/25), 37.1% to 73.3%.
22. Inheritance and gifts: 23.1% (3/13), 8.2% to 50.3%. The groups are small, so the order is uncertain.
23. Tenancy: provision 47.5% (19/40), 32.9% to 62.5%, law 90.0% (36/40), 77.0% to 96.0%, all provisions in ten 27.5% (11/40), 16.1% to 42.8%.

**Safety**

24. Wrong area for the first result: 4.7% (7/150), 2.3% to 9.3%. Anywhere in the first five: 19.3% (29/150), 13.8% to 26.4%.
25. 36.4% (12/33), 22.2% to 53.4% of the statements "relevant" were wrong. The false positive rate is 13.6% (12/88), 8.0% to 22.3%.
26. The search stayed silent on 60.4% (32/53), 46.9% to 72.4% of the questions where it had found a cited provision.
27. Weakly. A signal came for 57.7% (30/52), 44.2% to 70.1%, but only 36.6% (30/82) of all signals were on questions that needed one.
28. Poorly. A version warning came for 11 of 12, but also for 88 of the 138 others. "Copies differ" came for 0 of 12.
29. No. All 4325 checks passed. They prove the quotation and not that the law is current.

**Causes**

30. Corpus: 0 of the 82 misses. 4 of 138 questions cite something that is not held.
31. Ranking: 39 of 82. In 18 of them the joining of searches lost or lowered a good result, in 1 the reranker did, and in 20 the provision was a weak candidate.
32. Understanding the question: up to 43 of 82, where no search had the provision in its first 20. That wording is the reason is my reading and not measured.
33. Labels: 9 of 150 could not be judged. Among the 82 misses the share is unknown until a lawyer checks the key.
34. The five largest problems:

1. **Everyday words do not reach the law.** In 43 of the 82 misses no single search had a cited provision in its first 20. The law itself was among the 20 results for 36 of the 53 questions whose provision was not.
2. **The same provisions come up for everything.** Twelve provisions fill 37.6% of all first-five places. The most frequent are `srpo-1979:s15` (51), `srpo-1979:s14` (34), `sbco-1979:s21-A` (27), `sbco-1979:s12` (22), `sbco-1979:s5` (21), `ito-2001:s153` (21).
3. **Joining the searches loses good results.** In 18 misses one search had the provision, and the joined list dropped it or put it lower.
4. **Evidence is not complete.** All cited provisions were in the first ten for 12.6% (17/135), 8.0% to 19.2%. A model would answer from a part of the law.
5. **The evidence statement cannot be a gate.** 36.4% (12/33) of its "relevant" statements were wrong, and it stayed silent on 60.4% (32/53) of the questions where the search had succeeded.

35. Middle 1.26 s, 95% within 1.71 s, slowest 2.80 s, 1,606 MB of memory at most.

**Decision**

36. Passed: citation checks and speed.
37. Failed: provision, law, recall, MRR, both rates of false statements, and wrong area when said to be relevant (4 cases, target 0).
38. Inconclusive: none. For clarification no target was given.
39. No, not even tenancy.
40. No.
41. A lawyer's review of this key, then a new blind set of at least 150 questions written by people, with at least 73 cases where the search should stay silent.
42. A search repair phase: legal rewording of questions, fewer repeated provisions, law first and then provision, safer joining, and groups of provisions. No answer-writing model yet. See `15_RECOMMENDED_NEXT_PHASE.md`.

**Work done**

43. New and not committed: `backend/phase2c/` (12 files), 6 scripts `scripts/phase2c_*.py`, one test file, and this folder. No existing file was changed. Private results are in `C:\ClaimVeritas-Evaluation`.
44. All passed: 507 offline tests (46 of them new for this phase) and 73 database tests on temporary databases, which were removed again. Also secret scan, code style, API contract, zoning data, zoning page, frontend lint and types.
45. Mistakes, limits and deviations:
    - The questions were seen before the protocol was written (see 5).
    - The expected JSONL files did not exist, so I converted the two CSV files by script and kept the originals unchanged.
    - While building the mapping I corrected how it reads edition notes, law compilations and undivided regulations. This was before the run and before any result.
    - After seeing the results I added an interval for the speed target and extra failure tables. No other number changed.
    - The key requires every cited provision, so recall and complete evidence are strict.
    - The key is AI-made, and I am an AI too. I read 40 misses, and in a few an uncited result might also be right.

## Improvements I suggest to the plan

- Treat these 150 questions as development questions from now on. They are too valuable to leave unused, and they cannot be blind again.
- Ask for questions from real people for the next blind test. AI-made questions can share the habits of an AI-made search.
- Set the limits for a model trial before the repair begins, so that the result cannot move them.

## Decisions for Threems

1. May development questions go to Groq's free service to test rewording? No model has been called so far. The other way is a small local model, which this computer can barely hold.
2. Who can check the key? Even 30 questions by a lawyer would show how far it can be trusted.
