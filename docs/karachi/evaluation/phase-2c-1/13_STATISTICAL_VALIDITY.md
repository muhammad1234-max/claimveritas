# What the numbers can carry

> The answer key was written by an AI and no lawyer has checked it. The evidence roles of this audit were made by an AI as well. All rates show agreement with the key and not legal correctness. Ranges are 95% intervals.

- The Wilson intervals, the bootstrap intervals (10,000 draws of whole questions), the exact paired test and the time interval were calculated again. All agree. Bootstrap ends differ in the third decimal because the random numbers differ.
- **No published target result changes.** All accuracy targets failed on the value itself and not only on the interval. Speed passed with its whole interval (1.60 to 1.92 s).
- An empty denominator has no rate. No search failed, so no value is missing.

## Phase 2A and Phase 2B

Both runs used the same words, corpus and depth. Both were right on 33 questions and both wrong on 70.

| Questions | Phase 2B | Phase 2A | Won | Lost | Exact p | Difference in points | Difference in MRR |
| --- | --- | --- | --- | --- | --- | --- | --- |
| All, original key | 39.3% (53/135) | 33.3% (45/135) | 20 | 12 | 0.22 | 5.9%, -2.2% to 14.1% | 0.030, -0.030 to 0.090 |
| All, repaired key | 40.9% (56/137) | 34.3% (47/137) | 22 | 13 | 0.18 | 6.6%, -1.5% to 15.3% | 0.036, -0.025 to 0.097 |
| Core points | 37.7% (52/138) | 32.6% (45/138) | 19 | 12 | 0.28 | 5.1%, -2.9% to 13.0% | 0.020, -0.041 to 0.081 |
| Direct (exploratory) | 46.8% (37/79) | 39.2% (31/79) | 14 | 8 | 0.29 | 7.6%, -3.8% to 19.0% | 0.053, -0.026 to 0.138 |
| High confidence (exploratory) | 42.6% (55/129) | 34.1% (44/129) | 21 | 10 | 0.07 | 8.5%, 0.0% to 17.1% | 0.043, -0.018 to 0.106 |
| Tenancy (exploratory) | 47.5% (19/40) | 45.0% (18/40) | 6 | 5 | 1.00 | 2.5%, -15.0% to 17.5% | 0.050, -0.060 to 0.161 |
| English (exploratory) | 36.2% (17/47) | 27.7% (13/47) | 9 | 5 | 0.42 | 8.5%, -6.4% to 23.4% | 0.105, 0.003 to 0.218 |
| Urdu (exploratory) | 40.4% (19/47) | 31.9% (15/47) | 6 | 2 | 0.29 | 8.5%, -2.1% to 21.3% | 0.050, -0.048 to 0.149 |
| Roman Urdu (exploratory) | 46.5% (20/43) | 44.2% (19/43) | 7 | 6 | 1.00 | 2.3%, -14.0% to 18.6% | -0.056, -0.163 to 0.050 |

**The gain is not proven.** The p-values were not adjusted for nine comparisons. The high-confidence row looks best and was chosen after the test, so it is no proof.

## Four kinds of uncertainty

| Kind | In the intervals? |
| --- | --- |
| Which questions were drawn | Yes, if they were a random sample. They were not |
| Wrong or missing labels in the key | No |
| Law that the corpus lacks | No |
| Trace of 20 places, choice of rules | No |

An AI wrote the questions. The intervals do not correct for this. The test supports "this search fails on these 150 questions by a wide margin". It does not support a value for real residents, a rank of languages, a claim about one subject, a false positive rate under 5% or any claim about public safety.
