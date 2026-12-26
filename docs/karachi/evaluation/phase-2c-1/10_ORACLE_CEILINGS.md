# The best possible order

> The answer key was written by an AI and no lawyer has checked it. The evidence roles of this audit were made by an AI as well. All rates show agreement with the key and not legal correctness. Ranges are 95% intervals.

How good could the result be if the recorded candidates had a perfect order? These are upper limits. They depend on the recorded places and on the key.

| Pool, in a perfect order | Original Hit@5 | Repaired Hit@5 | Core Hit@5 | Core coverage@5 | Core coverage@10 |
| --- | --- | --- | --- | --- | --- |
| Word searches, 20 recorded places | 45.2% (61/135) | 47.4% (65/137) | 44.9% (62/138) | 29.3% | 29.3% |
| Meaning searches, 20 recorded places | 43.7% (59/135) | 46.0% (63/137) | 44.9% (62/138) | 25.1% | 25.1% |
| All searches, 20 recorded places | 56.3% (76/135) | 59.1% (81/137) | 55.1% (76/138) | 36.3% | 36.3% |
| The ten results that the reranker may order | 48.1% (65/135) | 50.4% (69/137) | 47.8% (66/138) | 28.9% | 28.9% |
| All 20 kept candidates | 60.7% (82/135) | 62.0% (85/137) | 59.4% (82/138) | 37.4% | 37.4% |
| Kept candidates and all recorded places | 68.1% (92/135) | 70.8% (97/137) | 66.7% (92/138) | 44.5% | 44.5% |

**Ranking alone cannot reach 80%.** The limit is 62.0% (85/137) for the kept candidates and 70.8% (97/137) for all recorded places. At a perfect order, 80% needs at least 13 more questions with a right candidate (16 by the published key). A real order is never perfect, so the true need is larger. The best possible Hit@1 equals the best possible Hit@5, because one right candidate is enough for both.

## What each step could win back, published key

- Order of the ten results that the reranker sees: 12 misses
- Letting the reranker see all 20: 17 more
- Joining that keeps the results of each search: 10 more
- Work before the joining: 43 (upper value)

## The searches

- Before the reranker the result was 37.0% (50/135) and after it 39.3% (53/135). The reranker adds little.
- In the first 20 places, the best single search is the word search with the added legal vocabulary: 35.6% (48/135). The plain question gives 11.9% (16/135) by words and 16.3% (22/135) by meaning. The vocabulary was the strongest part.
- No question named a section, so the exact search had nothing to find.
