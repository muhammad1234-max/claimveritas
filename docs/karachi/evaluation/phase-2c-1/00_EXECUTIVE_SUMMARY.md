# Phase 2C.1: audit of the evaluation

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
