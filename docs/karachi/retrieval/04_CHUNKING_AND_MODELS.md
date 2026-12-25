# Chunks and models

## Chunks

A chunk is a piece of one section, regulation or paragraph. It never joins two of them. Long sections are cut at their clauses first, then at sentences, then at words. Every chunk keeps its parent, its clauses and its position in the source.

Five texts are kept apart:

| Text | Use |
|---|---|
| Source text of the provision | Quotation and checks. Never changed |
| Search text of the chunk | Notes and running titles removed. Never quoted |
| Context line: law, chapter, heading, number | Put before the search text for the model |
| Input of the model, by its SHA-256 | Decides whether a vector can be reused |
| The marked part on the page | Offsets only, so the text is not touched |

| In the index | |
|---|---|
| Chunks | 40,412, with 40,321 different texts (91 repeated) |
| Parents | 20,885 sections, regulations or paragraphs |
| Chunks that are part of a longer parent | 23,615 |
| Tokens, mean | 157 |
| Tokens, 10% / half / 90% / 95% / 99% | 68 / 169 / 228 / 235 / 244 |
| Largest | 255 of 256 allowed. The model reads 512, so nothing is cut off |
| Provisions left out | 179, all unreadable |
| Failures | 0 |
| Time to cut | 140 s |

### Size and shape

The same 167 questions were asked against 453 provisions, cut in five ways and embedded with the chosen model.

| Way | Chunks | Mean tokens | Recall@5 | Recall@10 | MRR |
|---|---|---|---|---|---|
| 256 packed | 1,935 | 184 | 0.578 | 0.656 | 0.464 |
| 384 packed | 1,180 | 257 | 0.574 | 0.658 | 0.457 |
| 512 packed | 889 | 318 | 0.580 | 0.646 | 0.456 |
| 256 leaf | 2,431 | 154 | 0.576 | 0.653 | 0.456 |
| 256 packed, no context line | 1,426 | 171 | 0.494 | 0.611 | 0.405 |

Size makes no measurable difference. 256 tokens were kept, because the matching part is then shorter to show. The context line clearly helps. "Leaf" keeps each clause alone, and "packed" joins short neighbours.

## Model comparison

167 development questions were asked against the same 1,436 chunks of 812 provisions. The pool holds the labelled provisions and the first six word-search results for each question, so the wrong answers are difficult ones. These numbers compare models. They are not the quality of the finished search.

| Model | File | Memory | Load | Chunks a second | Query | Recall@5 | Recall@10 | MRR | Recall@10 English / Roman Urdu / Urdu |
|---|---|---|---|---|---|---|---|---|---|
| **multilingual-e5-small** (chosen) | 487 MB | 1,108 MB | 5.5 s | 9.1 | 16 ms | 0.540 | 0.600 | 0.367 | 0.673 / 0.200 / 0.400 |
| multilingual-e5-small, 8-bit | 135 MB | 767 MB | 1.6 s | 9.0 | 16 ms | 0.522 | 0.624 | 0.361 | 0.702 / 0.200 / 0.400 |
| multilingual-e5-base | 1,127 MB | 1,454 MB | 6.8 s | 2.3 | 51 ms | 0.485 | 0.569 | 0.370 | 0.642 / 0.200 / 0.300 |
| multilingual-e5-base, 8-bit | 296 MB | 607 MB | 3.1 s | 3.4 | 25 ms | 0.329 | 0.371 | 0.249 | 0.423 / 0.150 / 0.100 |
| bge-small-en-v1.5 (English only) | 67 MB | 641 MB | 0.9 s | 5.8 | 18 ms | 0.442 | 0.520 | 0.336 | 0.597 / 0.250 / 0.000 |

There are only 20 Roman Urdu and 10 Urdu questions, so those numbers can move by several points with one question. Speeds are approximate, because other light work ran at the same time. For the English-only model, passages over its 512-token limit were cut.

**Decision:** `multilingual-e5-small`. The larger model was not better here and takes about four times as long. The 8-bit file of the small model is as good within the error of this test and uses less memory. It was made for newer processors and was not faster on this one. The 8-bit file of the larger model lost much of its quality on this processor.

`bge-m3` was not measured. Its 2.3 GB of weights do not fit beside PostgreSQL in the 1 to 3 GB of memory that this computer has free. It is the first model to try on a computer with 16 GB, because Urdu is the weak point of the small one.

Every model has a pinned revision and a SHA-256 for each file, comes from its publisher's repository, and runs offline. No remote code is loaded.
