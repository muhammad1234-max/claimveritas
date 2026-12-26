# Laws first, and a new wording of the index

Two ideas from the brief were built and measured. Neither improved the search, so neither is switched on. Both can still be run. All numbers are for 167 development questions, measured as unseen.

## Laws first

**How it works.** The search scores every provision and takes the best score in a law as the score of the law. *Instrument-first* then keeps only the best 3, 5 or 10 laws. *Parallel* searches all provisions, and also searches inside the ten best laws and adds what the general search missed.

| Search | Law in first 5 | Provision in first 5 | Legal points in first 10 | MRR | Points in first 50 |
|---|---|---|---|---|---|
| All provisions (fitted signals, no reranker) | 76.6% | 56.3% | 66.3% | 0.436 | 81.7% |
| Only the 3 best laws | 74.3% | 56.9% | 63.0% | 0.431 | 70.7% |
| Only the 5 best laws | 76.6% | 56.3% | 66.9% | 0.436 | 75.7% |
| Only the 10 best laws | 76.6% | 56.3% | 66.3% | 0.436 | 79.6% |
| All provisions and the 10 best laws | 76.6% | 56.3% | 66.3% | 0.436 | 79.6% |

**Why it does not help.** The first ten results already come from the best laws, so a filter on laws changes only what comes later, and there it loses correct provisions. The first step is also the weak one. When laws are chosen by their title alone, the right law is among ten for only 41% of the questions. By the best heading it is 64%, by the best passage 75%, and by the best full score 93%. The last one already needs the complete search.

What does help is knowing about laws inside one score: whether a law is a main law or only changes another one, whether it belongs to the area, and whether it covers the topic.

A provision and its chunks already have a parent and children: chunks are searched and whole provisions are returned. This stays as in Phase 2A.

## Provisions next to a result

Laws often put the rule, its limit and its time in neighbouring sections. Two provisions before and after each of the first three results are now added to the evidence package. They are marked `NEXT_TO_A_RESULT` and say that the search did not choose them. They never change the ranking or the measured hits. In an earlier check they held 6 of 66 legal points that the first ten results had missed.

## A new wording of the index

The text that is embedded now has the law, the chapter and the heading before the passage. The new wording names each part (Law, Chapter, Section, Changes, Time limit), cleans headings and adds rows of tables as sentences. It was tested on 1,400 chunks: all 874 chunks of labelled provisions and a random remainder, with 72 chunks from tables.

| Wording | Law in first 5 | Provision in first 5 | In first 10 | MRR |
|---|---|---|---|---|
| Phase 2A | 64.1% | 53.9% | 59.6% | 0.304 |
| Passage without law and heading | 62.3% | 47.3% | 58.6% | 0.305 |
| New wording | 58.7% | 49.1% | 61.4% | 0.289 |

The change in MRR for the new wording is between -0.034 and +0.004 (95%). That is no gain, so **no chunk was embedded again** and the index of Phase 2A stays in use. These numbers are only for comparing wordings, because a small sample is easier to search than the whole collection.

Table rows were found for 78 tables with a caption in 65 provisions, mostly building bylaws of DHA. Floors and fees in tables remain a weak point.
