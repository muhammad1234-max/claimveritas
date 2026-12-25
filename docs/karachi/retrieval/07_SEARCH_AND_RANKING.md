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

## Joining

Each list gives a provision `weight / (k + place)`. Copies of one law count once in each list, and the best-read copy is shown. The chunk that matched is kept. Then named adjustments apply, and each one is listed in the result:

@FACTORS@

Ties are broken by the provision's key, so the same question gives the same order.

## Reranking

`ms-marco-MiniLM-L-12` can reorder the first results. It reads English only, so for Roman Urdu and Urdu it reads the legal words instead. It is optional, and the fused order stays when it is missing.

@RERANK@
