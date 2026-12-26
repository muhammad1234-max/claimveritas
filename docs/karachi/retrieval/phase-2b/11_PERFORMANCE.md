# Speed and memory

Measured on the project computer (Intel i7-4810MQ, 8 GB of memory, no usable graphics card), 63 development questions, one user, real reranker. **Another program used the processor at the same time**, so the times are too high.

| Step | Median | P95 |
|---|---|---|
| Reading the question, area | 3 ms | 5 ms |
| Word and meaning search | 110 ms | 144 ms |
| Joining | 44 ms | 57 ms |
| Reranker, ten candidates | 1,216 ms | 1,453 ms |
| References | 9 ms | 22 ms |
| Evidence and checks | 53 ms | 104 ms |
| **Everything** | **1,435 ms** | **1,686 ms** |
| Language model plan | not run | |

| | Phase 2B |
|---|---|
| Memory of the process | 1.6 GB with both models |
| Vectors kept in a file | 62 MB, made from the database |
| New rows in the database | 0 |
| Chunks embedded again | 0 |

The search compares a question with all 40,321 vectors in memory. This is exact and fast at this size, and it gives every provision a score. The vector index in the database stays for Phase 2A.

The variant without the reranker needs about 0.2 s. As unseen it has a right provision in the first five for 59.9% of the questions, against 62.3% with it. For a slow server this is a fair choice.

Two processes with both models do not fit well in 8 GB. The models stay the same as in Phase 2A: multilingual-e5-small and mmarco-minilm-l12. No other embedding model was downloaded or tested in this phase.
