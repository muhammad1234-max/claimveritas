# Scoring profiles

> The answer key was written by an AI and no lawyer has checked it. The evidence roles of this audit were made by an AI as well. All rates show agreement with the key and not legal correctness. Ranges are 95% intervals.

Profile 0 is the published rule. Profile 1 repairs proven defects only. All others were defined after the test. They are sensitivity checks and no better scores.

| Profile | Questions | Hit@1 | Hit@5 | Instrument Hit@5 | Recall@10 | MRR | Complete@10 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0. Original | 135 | 16.3% (22/135) | 39.3% (53/135), 31.4% to 47.7% | 74.1% (100/135) | 28.0% | 0.266 | 12.6% (17/135) |
| 1. Objective defects repaired | 137 | 16.8% (23/137) | 40.9% (56/137), 33.0% to 49.2% | 74.5% (102/137) | 28.6% | 0.273 | 13.1% (18/137) |
| 1b. And the heading rule | 138 | 16.7% (23/138) | 40.6% (56/138), 32.7% to 48.9% | 73.9% (102/138) | 27.8% | 0.271 | 12.3% (17/138) |
| 2a. The 80 direct, original policy | 78 | 17.9% (14/78) | 46.2% (36/78), 35.5% to 57.1% | 75.6% (59/78) | 33.5% | 0.306 | 14.1% (11/78) |
| 2b. The 80 direct, repaired | 79 | 19.0% (15/79) | 46.8% (37/79), 36.2% to 57.7% | 75.9% (60/79) | 33.8% | 0.314 | 15.2% (12/79) |
| 2c. Direct with a whole mapping | 78 | 19.2% (15/78) | 46.2% (36/78), 35.5% to 57.1% | 75.6% (59/78) | 33.0% | 0.315 | 14.1% (11/78) |
| 2d. Direct with a high-confidence mapping | 61 | 19.7% (12/61) | 50.8% (31/61), 38.6% to 62.9% | 72.1% (44/61) | 38.2% | 0.330 | 19.7% (12/61) |
| 3. The 48 conditional | 47 | 17.0% (8/47) | 31.9% (15/47), 20.4% to 46.2% | 72.3% (34/47) | 22.9% | 0.235 | 12.8% (6/47) |
| 4. The 12 currency | 11 | 0.0% (0/11) | 36.4% (4/11), 15.2% to 64.6% | 72.7% (8/11) | 15.2% | 0.143 | 0.0% (0/11) |
| 6. Core evidence points | 138 | 15.2% (21/138) | 37.7% (52/138), 30.0% to 46.0% | 71.0% (98/138) | 28.9% | 0.250 | 15.2% (21/138) |
| 6b. Direct core points only | 119 | 11.8% (14/119) | 30.3% (36/119), 22.7% to 39.0% | 60.5% (72/119) | 37.0% | 0.197 | 35.3% (42/119) |
| 6c. Core points of the 80 direct | 79 | 19.0% (15/79) | 45.6% (36/79), 35.0% to 56.5% | 73.4% (58/79) | 37.0% | 0.305 | 21.5% (17/79) |
| 7. Every held reference | 139 | 17.3% (24/139) | 40.3% (56/139), 32.5% to 48.6% | 76.3% (106/139) | 25.3% | 0.276 | 10.1% (14/139) |
| 8. High-confidence mappings only | 129 | 17.8% (23/129) | 42.6% (55/129), 34.4% to 51.3% | 73.6% (95/129) | 35.5% | 0.284 | 23.3% (30/129) |
| 8b. High-confidence core points | 125 | 16.0% (20/125) | 40.0% (50/125), 31.8% to 48.8% | 71.2% (89/125) | 34.9% | 0.259 | 24.8% (31/125) |
| 9. Without four questions near older ones | 134 | 16.4% (22/134) | 39.6% (53/134), 31.7% to 48.0% | 73.9% (99/134) | 27.8% | 0.268 | 12.7% (17/134) |

- If the two direct questions without a target count as misses, the 80 direct questions give 46.2% (37/80), 35.7% to 57.1%.
- Profile 5, the ten behaviour questions, has no rank measure. The search has no function to refuse or to refer an urgent case, so six are `NOT_IMPLEMENTED`. Of the four that need a question back, two got a signal.
- **The highest value of any profile is 50.8%.** Every profile is far below 80%.

The roles and groups were locked with hashes before any single prediction was read. The published totals were known at that time.
