# Joining the searches: what was compared

All numbers are for 167 labelled development questions, measured [as unseen](09_BENCHMARK_METHOD.md) with weights from other folds. The complete table with intervals, languages and subjects is in [experiments.json](../../../../data/karachi/retrieval/results/phase-2b/experiments.json).

## The seven designs of the brief

| Design | Law in first 5 | Provision first | Provision in first 5 | Points in first 10 | MRR | Points in first 50 |
|---|---|---|---|---|---|---|
| Phase 2A | 70.7% | 28.1% | 46.7% | 56.2% | 0.370 | 70.2% |
| A. Equal rank fusion, new signals | 75.4% | 32.3% | 56.9% | 61.3% | 0.428 | 81.2% |
| B. Weighted rank fusion | 76.0% | 33.5% | 56.3% | 61.6% | 0.429 | 79.7% |
| C. Weights that depend on the question | 74.9% | 31.7% | 55.7% | 62.2% | 0.417 | 80.6% |
| D. C, first two of each channel kept, reranker | 76.6% | 31.1% | 55.1% | 57.1% | 0.419 | 79.4% |
| E. Fitted signals, at most three provisions of one law in ten | 77.2% | 31.1% | 55.1% | 61.9% | 0.433 | 81.7% |
| F. Fitted signals and laws in parallel | 76.6% | 31.1% | 56.3% | 66.3% | 0.436 | 79.6% |
| G. Fitted signals, small union pool, reranker | 77.8% | 38.9% | 56.9% | 59.8% | 0.482 | 82.0% |
| Fitted signals and reranker over ten | 82.0% | 38.3% | 62.3% | 66.3% | 0.495 | 81.7% |
| **Chosen: the same, and the topic list counts more** | **78.4%** | **40.7%** | **62.3%** | **65.4%** | **0.501** | **78.7%** |

**What this shows.** Most of the gain comes from better signals, not from the way of joining: with the same signals the designs without a reranker differ by less than chance. The fitted sum was chosen because it finds more legal points in the first ten, and because every part of a score can be shown. The reranker then adds about 6 points in the first five without the stronger list, and 2 points with it. It adds more to the order: MRR rises from 0.454 to 0.501.

## How much the topic list should count

Fitted as unseen, the topic list gets almost no weight, because the patterns made for a question are taken away while fitting. In use the whole list is there, and for a topic that it knows it is a strong help. This was noticed late: on the synthetic spelling questions, which are about topics that the list knows, Phase 2A was better than the first version of Phase 2B. So several weights were compared, without the reranker:

| Weight for words and meaning | New topics: provision in first 5 | MRR | Known topics: provision in first 5 | MRR |
|---|---|---|---|---|
| as fitted (0.13 and 0) | 56.3% | 0.436 | 62.3% | 0.568 |
| 0.3 and 0.2 | 59.9% | 0.459 | 75.4% | 0.642 |
| **0.5 and 0.3** | 59.9% | 0.454 | 77.0% | 0.682 |
| 0.5 and 0.6 | 59.3% | 0.448 | 77.0% | 0.745 |
| 0.8 and 0.4 | 57.5% | 0.440 | 77.0% | 0.744 |
| 0.8 and 0.8 | 55.1% | 0.424 | 77.0% | 0.741 |
| 1.2 and 1.0 | 51.5% | 0.395 | 75.4% | 0.728 |

The chosen weights, 0.5 for words and 0.3 for meaning, loses nothing on questions that the list has not seen and gains 15 points on known topics. A stronger weight starts to hurt new questions. The settings had been frozen for a few minutes before this. They were changed before the diagnostic questions were used, and the synthetic questions are no longer an independent test, because they helped with this choice.

## The reranker

Measured before the topic list got its stronger weight.

| Setting | Provision in first 5 | Points in first 10 | MRR |
|---|---|---|---|
| None | 56.3% | 66.3% | 0.436 |
| Ten candidates, half of the vote | 62.3% | 66.3% | 0.495 |
| Ten candidates, a quarter of the vote | 58.1% | 66.3% | 0.468 |
| Twenty candidates, half of the vote | 61.1% | 68.1% | 0.493 |
| Phase 2A with its reranker | 49.1% | 56.2% | 0.378 |

With its full vote the reranker was worse in an early trial (MRR 0.435). It gives the order of the text only, and does not know which law is in force where.

An Urdu or Roman Urdu question goes to the reranker in English dictionary words, because the model reads English best.

## Fitted weights

| Signal | Weight | Signal | Weight |
|---|---|---|---|
| Meaning of the question | 1.07 | Law belongs to the area | 1.94 |
| Words of the question | 0.39 | Law covers the topic | 1.19 |
| Dictionary words, by words | 0.49 | Other provisions refer to it | 1.03 |
| Dictionary words, by meaning | 0.07 | Law only changes another law | -0.86 |
| Topic list, by words | 0.5, set by hand | Judgment | -1.88 |
| Topic list, by meaning | 0.3, set by hand | Guidance | -0.59 |
| Named by the question | 2.0, set by hand | Older law | -1.30 |

The strength of the fit was chosen from three values. The weights for a language model plan (0.5 and 0.4) are guesses, because no plan was tested.

The negative weight for judgments fits the labels, which name statutes. It does not mean that judgments matter less. They stay in their own part of the evidence.

The count of references did not change the first ten (MRR 0.438 without it). It was kept because it holds more legal points among the first 50 (81.7% against 78.2%).

## Lost and won

Against Phase 2A as unseen, the chosen design finds a right provision in the first five for 29 more questions and loses it for 3. The gain is 15.6 points, with a 95% range of 9.6 to 21.6.

## Going back

`RetrievalConfig()` still runs Phase 2A with the same results: every measure on the 167 questions is the same as before.
