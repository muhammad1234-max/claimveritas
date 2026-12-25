# Search and ranking

## Reading the question

Fixed rules read the question. No language model is used. They find:

- laws by title, short name or abbreviation (`TPA`, `CPC`, `KBTPR`), and section, article, rule, regulation or order numbers;
- about 90 topics in English, Roman Urdu and Urdu, each with the words that statutes use;
- places with their own authority, places outside Karachi, past years and questions about changes;
- questions that laws cannot answer.

The question itself is never changed. The legal words of the topics form an extra search beside it.

## Exact lookup

The law and the number must both match. `5` never matches `50`, `53` never matches `53-A`, and `25-3` never matches `25-3.1`. A number that does not exist gives `PARTIAL_EVIDENCE_FOUND` and is not replaced by a similar one. Exact matches come first and need no model.

## Word search

The ranking is BM25, computed in memory from word lists that PostgreSQL prepares. It loads in half a second and answers in about 20 ms. Words in the law's title and the heading count more. PostgreSQL's own ranking (`ts_rank_cd`) has no measure of how rare a word is, so it is not called BM25 here. It is kept as a second method for comparison. Text in quotation marks is also searched as a phrase.

## Meaning search

pgvector compares the question with all chunks by inner product. The HNSW index is approximate, and a full scan is the baseline. Closeness is not a legal probability.

| Way (220 questions, first 50) | Median | P95 | Same first 10 | Same first 50 |
|---|---|---|---|---|
| full scan | 29 ms | 34 ms | 100.0% | 100.0% |
| HNSW ef_search 150 | 10 ms | 13 ms | 95.5% | 93.0% |
| HNSW ef_search 200 | 10 ms | 12 ms | 97.4% | 95.7% |
| HNSW ef_search 400 | 13 ms | 14 ms | 99.0% | 98.3% |

The HNSW index took 29.5 s to build and uses 83 MB. The full scan is the default: it costs about 18 ms more, misses nothing, and gives the same order after every rebuild. With several hundred thousand vectors or many users at once, HNSW is the better choice.

## Joining

Each list gives a provision `weight / (k + place)`. Copies of one law count once in each list, and the best-read copy is shown. The chunk that matched is kept. Then named adjustments apply, and each one is listed in the result:

| Adjustment | Factor |
|---|---|
| The question names the law | 3.0 |
| Topic of the question and area of the law agree | 1.6 |
| The place in the question has its own law | 1.4 |
| Law of a special area that the question does not name | 0.7 |
| Amending law | 0.6 |
| Judgment | 0.6 |
| Guidance or form | 0.9 |
| Historical text | 0.5 |
| Registry calls it an older law | 0.75 |
| Law for one named body only | 0.5 |
| Weak scan | 0.9 |

Chosen settings: `k` = 20, 50 candidates from each list, words 1.0, meaning 1.0, legal terms 1.5 for words and 0.7 for meaning.

Ties are broken by the provision's key, so the same question gives the same order.

## Reranking

`ms-marco-MiniLM-L-12` can reorder the first results. It reads English only, so for Roman Urdu and Urdu it reads the legal words instead. It is optional, and the fused order stays when it is missing.

| Results reordered | Whole search, median / P95 | Provision in first 5 | Recall@10 | MRR |
|---|---|---|---|---|
| none | 0.1 to 0.5 s | 0.802 | 0.888 | 0.661 |
| 10 | 1.3 / 1.6 s | 0.808 | 0.888 | 0.661 |
| 20 | 2.2 / 2.5 s | 0.814 | 0.876 | 0.657 |
| 30 | 3.1 / 3.7 s | 0.814 | 0.867 | 0.648 |

These rows give the reranker a quarter of the final order. With more, every measure of the first place got worse. With the model loaded, the process peaked at 1.5 GB.

**Decision:** off by default. It brings no clear gain and costs one to four seconds.
