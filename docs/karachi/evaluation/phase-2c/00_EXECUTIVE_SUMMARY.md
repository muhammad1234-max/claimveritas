# Phase 2C: independent evaluation of the frozen search

> The answer key is a draft written by an AI. No lawyer has reviewed it. All numbers show agreement with that key and not legal correctness. Ranges are 95% intervals.

**The Phase 2B search is not ready for generated answers.** On 135 new questions with a usable target, it put a cited provision in the first five results for 39.3% (53/135), 31.4% to 47.7%. The target was 80%. The right law was there for 74.1% (100/135), 66.1% to 80.7%.

- All accuracy targets failed. Citation checks and speed passed.
- When the search said that its evidence was relevant, it was wrong in 36.4% (12/33), 22.2% to 53.4%.
- Phase 2B found 53 of 135 and Phase 2A found 45. This difference can be chance (p = 0.22).
- Missing law is not the main reason. Only 4 of 138 questions cite something that is not held.
- No subject and no language is ready. Tenancy reached 47.5% (19/40), 32.9% to 62.5%.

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

All 150 questions were asked once. None failed and none was left out. The search, its settings and the database were hashed before the run and were the same after it.

## Files

01 protocol, 02 integrity, 03 mapping, 04 coverage, 05 results, 06 languages, 07 subjects, 08 evidence statements, 09 areas and changes, 10 failures, 11 statistics, 12 speed, 13 readiness, 14 reproduction, 15 next phase, 16 supervisor report. Questions, key and single results are not in this repository.
