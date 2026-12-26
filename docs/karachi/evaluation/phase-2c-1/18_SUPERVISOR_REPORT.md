# Phase 2C.1 supervisor report

> The answer key was written by an AI and no lawyer has checked it. The evidence roles of this audit were made by an AI as well. All rates show agreement with the key and not legal correctness. Ranges are 95% intervals.

**The poor result of Phase 2C is real.** Separate code reproduced 19 of 19 published rank measures. After repair of every proven mapping defect, the right provision is in the first five for 40.9% (56/137), 33.0% to 49.2%, against 39.3% (53/135), 31.4% to 47.7% as published. The target is 80%.

- **No sealed file changed.** The search was not run again.
- **Better order alone cannot reach 80%.** A perfect order of the 20 kept candidates gives 62.0% (85/137). With every recorded place it gives 70.8% (97/137), so new candidates must add at least 13 more questions.
- **The law is found more often than the section.** In 47 of 82 misses, a right law was in the first five and the right section was not.
- **Three published statements need other words:** the "wrong when it says relevant" rate, the "withheld" rate and "0 corpus misses". Their counts are right.
- **The clarification signal is no better than chance.** It came up for 57.7% (30/52) of the questions that need it and for 53.1% (52/98) of the others.
- **The "relevant" statement depends on the language.** The search said it for 6.0% (3/50) of English questions, 42.0% (21/50) of Urdu questions, 18.0% (9/50) of Roman Urdu questions. This is a new finding.
- The advantage of Phase 2B over Phase 2A is still unproven (p = 0.22).
- No subject and no language is ready.

## Results side by side

| Metric | Original Phase 2C | Independent reproduction | Corrected original policy | Direct candidates | High-confidence direct candidates | Core evidence profile | Target | Interpretation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Eligible questions | 135 | 135 | 137 | 79 | 61 | 138 | N/A | Two questions were wrongly left out |
| Provision Hit@1 | 16.3% (22/135), 11.0% to 23.4% | 16.3% (22/135), 11.0% to 23.4% | 16.8% (23/137), 11.5% to 23.9% | 19.0% (15/79), 11.9% to 29.0% | 19.7% (12/61), 11.6% to 31.3% | 15.2% (21/138), 10.2% to 22.1% | none | Weak |
| Provision Hit@5 | 39.3% (53/135), 31.4% to 47.7% | 39.3% (53/135), 31.4% to 47.7% | 40.9% (56/137), 33.0% to 49.2% | 46.8% (37/79), 36.2% to 57.7% | 50.8% (31/61), 38.6% to 62.9% | 37.7% (52/138), 30.0% to 46.0% | 80% | Failed in every profile |
| Provision Hit@10 | 48.1% (65/135), 39.9% to 56.5% | 48.1% (65/135), 39.9% to 56.5% | 50.4% (69/137), 42.1% to 58.6% | 58.2% (46/79), 47.2% to 68.5% | 60.7% (37/61), 48.1% to 71.9% | 47.8% (66/138), 39.7% to 56.1% | none | Weak |
| Instrument Hit@5 | 74.1% (100/135), 66.1% to 80.7% | 74.1% (100/135), 66.1% to 80.7% | 74.5% (102/137), 66.6% to 81.0% | 75.9% (60/79), 65.5% to 84.0% | 72.1% (44/61), 59.8% to 81.8% | 71.0% (98/138), 63.0% to 77.9% | 90% | Failed, and the strongest part |
| Recall@10 | 28.0%, 22.1% to 34.0% | 28.0%, 22.1% to 34.0% | 28.6%, 22.9% to 34.5% | 33.8%, 26.3% to 41.9% | 38.2%, 28.7% to 48.0% | 28.9%, 23.0% to 35.0% | 85% | Failed |
| MRR | 0.266, 0.205 to 0.327 | 0.266, 0.207 to 0.327 | 0.273, 0.215 to 0.335 | 0.314, 0.236 to 0.396 | 0.330, 0.241 to 0.427 | 0.250, 0.193 to 0.309 | 0.600 | Failed |
| Complete evidence@10 | 12.6% (17/135), 8.0% to 19.2% | 12.6% (17/135), 8.0% to 19.2% | 13.1% (18/137), 8.5% to 19.8% | 15.2% (12/79), 8.9% to 24.7% | 19.7% (12/61), 11.6% to 31.3% | 15.2% (21/138), 10.2% to 22.1% | none | Low, and strict by design |
| Core group coverage@10 | N/A | N/A | N/A | N/A | N/A | 28.9%, 23.0% to 35.0% | none | New measure |
| False positive rate | 13.6% (12/88), 8.0% to 22.3% | 13.6% (12/88), 8.0% to 22.3% | 13.8% (12/87), 8.1% to 22.6% | 9.5% (4/42), 3.8% to 22.1% | 10.0% (3/30), 3.5% to 25.6% | 16.3% (15/92), 10.1% to 25.2% | under 5% | Failed as a proxy. It says nothing of legal safety |
| False discovery rate | 36.4% (12/33), 22.2% to 53.4% | 36.4% (12/33), 22.2% to 53.4% | 36.4% (12/33), 22.2% to 53.4% | 22.2% (4/18), 9.0% to 45.2% | 21.4% (3/14), 7.6% to 47.6% | 45.5% (15/33), 29.8% to 62.0% | under 5% | An upper value. See the safety part |
| Clarification recall | 57.7% (30/52), 44.2% to 70.1% | 57.7% (30/52), 44.2% to 70.1% | N/A | N/A | N/A | N/A | none | No better than chance |
| Clarification precision | 36.6% (30/82), 27.0% to 47.4% | 36.6% (30/82), 27.0% to 47.4% | N/A | N/A | N/A | N/A | none | No better than chance |
| Candidate oracle Hit@5 | UNAVAILABLE | 60.7% (82/135), 52.3% to 68.6% | 62.0% (85/137), 53.7% to 69.7% | 70.9% (56/79), 60.1% to 79.7% | 70.5% (43/61), 58.1% to 80.4% | 59.4% (82/138), 51.1% to 67.3% | 80% | The best order of the 20 kept candidates stays below the target |

The three columns at the right were defined after the test. They show how sensitive the result is and they replace nothing.

## The 70 answers

### Integrity

**1.** Yes. All 150 + 150 predictions match their seals.

**2.** All hashes that exist match. 30 of 48 files were hashed only at the end of Phase 2C, and two have no original hash.

**3.** No. One process, no second run, and this audit did not search.

**4.** No. 4,200 cells compared, 0 different.

**5.** The JSONL equals the supplied CSV. The older original JSONL was never supplied, so equality with it is unverified.

**6.** The search is verified as independent. The protocol was written after the questions were visible, so the test as a whole is only partly independent. See file 14.

### Mapping

**7.** Because 50 references cite several sections or a range.

**8.** 60. No accidental ones, and no reference was lost whole.

**9.** 34 references (39 cited places) repeat another one in the same question.

**10.** Omissions only: 10 cited places dropped without a message and 32 places in all that needed another target, among them three questions with a false "not held".

**11.** None. Three point to text that is deleted in the stored edition.

**12.** All 233 that were accepted.

**13.** 9 cited places of provisions, from two land revenue rules and the 2023 amendment. Court and office places come on top.

**14.** One mapping, and 26 role decisions in the review list. In truth a lawyer should check all roles.

### Populations

**15.** 150 less 6 controls less 9 without a usable target.

**16.** Six expect a refusal or urgent referral. The other four expect a question back and cite no law, so they were dropped as "no reference".

**17.** 78 scored, 1 wrongly left out, 1 without a core provision by the rule.

**18.** 138 with at least one required point that is held.

**19.** 128, of them 76 direct questions.

### Retrieval

**20.** Yes, exactly 53/135.

**21.** 40.9% (56/137), 33.0% to 49.2%.

**22.** 46.8% (37/79), 36.2% to 57.7%. With the missing question as a miss: 46.2% (37/80).

**23.** 50.8% (31/61), 38.6% to 62.9%.

**24.** 37.7% (52/138), 30.0% to 46.0%. For direct core points only: 30.3% (36/119).

**25.** 28.6%, 22.9% to 34.5%.

**26.** 0.273, 0.215 to 0.335.

**27.** 33.6% (46/137), 26.2% to 41.8%. Published key: 34.8% (47/135).

**28.** 13 of 82, 3 of them direct. One AI reader, no lawyer.

### Completeness

**29.** Yes, exactly 17/135.

**30.** No. 340 of 536 places are required, 193 optional and 3 open, by the audit's own roles.

**31.** Little. Repeated provisions change nothing in it. Required points only: 15.2% (21/138). High-confidence mappings only: 23.3% (30/129).

**32.** 28.9%, 23.0% to 35.0%.

**33.** The corpus holds every required point for 91.4% (128/140). The search returns all of them for 13.8% (19/138).

### Safety

**34.** The six controls are added: 135 + 6 = 141. It is a choice and not an error.

**35.** The count is. The name is not. Between 27.3% (9/33) and 36.4% (12/33) by one reader.

**36.** As a proxy, yes. It fails the 5% target in every view.

**37.** That match scores passed a limit. It does not mean applicable, sufficient or safe to answer.

**38.** No. The count is right, but nothing is withheld. Every question got ten results.

**39.** No better than chance: 57.7% (30/52) where needed and 53.1% (52/98) elsewhere.

**40.** The change warning is nearly general: 91.7% (11/12) and 63.8% (88/138). The conflict signal came for none of the 12, and the key does not say which of them hold a real conflict.

**41.** No. The search writes no answers and no lawyer has judged the evidence.

### Failures (published key, 82 misses)

**42.** At most 43. The trace keeps 20 of 50 places, so the true number is unknown.

**43.** 10 dropped and 17 placed below the ten that are ordered again.

**44.** 1 moved out of the first five. 11 more were in its ten and not lifted.

**45.** None. The statement hides nothing.

**46.** By construction 0 among the 135. Over 140 questions with required points, 12 want something that is not held.

**47.** 2 of the 82 become hits after repair, and 2 want a deleted text.

**48.** The reason for the 43 is not recorded. Causes in the private file are hypotheses.

**49.** Yes, exactly 37.6%.

**50.** Sections 14, 15, 16 and 18 of the rent ordinance, 5, 6, 12 and 21-A of the buildings ordinance, 17 of both registration texts, and 2 and 153 of the income tax ordinance.

### Engineering

**51.** 62.0% (85/137), 53.7% to 69.7% for the kept candidates and 70.8% (97/137) with all recorded places.

**52.** No.

**53.** At least 13 more questions with a right candidate, at a perfect order.

**54.** The choice of the section inside the right law: 47 of 82 misses. By pipeline step it is the part before joining, with the limit named above.

**55.** Yes, as the first experiment.

**56.** Yes, as an experiment with a stop rule, after the first two steps.

**57.** No. Urdu and Roman Urdu did not do worse.

**58.** No.

**59.** Yes, second. It cannot reach the target alone.

**60.** First full traces and law-then-section search, second joining and reranking, third question rewriting.

### Decision

**61.** Repaired original policy, Hit@5 40.9% (56/137), always next to the published 39.3%.

**62.** All targets failed, no subject is ready, the gain over Phase 2A is unproven, missing law is a small part, speed is fine.

**63.** The names of the 36.4%, the 60.4%, "0 corpus misses" and "43 candidate failures".

**64.** The true candidate losses, the quality of questions and warnings, the order of languages, legal correctness.

**65.** No.

**66.** The 22 results on the review list, the 26 roles, and then all required points of the key.

**67.** 150 or more questions by people, lawyer-checked answers with roles, at least 73 silent cases, and rules sealed first.

**68.** `backend/phase2c_audit/`, `scripts/phase2c_audit.py`, one test file, this folder with 19 documents, and the private audit folder. Nothing is committed.

**69.** 55 new tests and 46 Phase 2C tests passed, none failed. The project's full check pipeline was not run, as the brief asked.

**70.** See below.

## Limits and deviations

- **The auditor is an AI**, as were the authors of the search, the test and the key. Shared blind spots are possible.
- The roles were locked before any single prediction was read. The published totals, also those for tenancy, were known by then. The profiles were locked after their total scores had been seen and before the results were read one by one.
- The first five results were read for the 82 misses only. A hit was never read for a wrong match, so the scenario in file 09 can only raise the result.
- The reader knew the wanted provisions while judging the others.
- Places 21 to 50 of each search, the text of the missing facts and the text of the warnings were not sealed. The true number of candidate failures and the quality of questions and warnings stay open for this reason.
- The corpus was read once from the local container in a read-only session, by identifier. No `.env` file was used and no outside service was called.
- File 18 is an addition to the 18 files that the brief lists.

## Suggestions for the next prompt

1. Ask for full traces first. Without them the next failure analysis has the same gap.
2. Name a stop rule for each experiment before it starts, on a fixed split of the 150 questions.
3. Decide on the new human test now, because it takes the longest.
4. Decide if the Phase 2C and 2C.1 code and public files should be committed. They exist only on this computer.
