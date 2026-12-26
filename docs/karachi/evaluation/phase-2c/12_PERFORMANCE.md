# Speed and memory

Laptop with 4 cores (i7-4810MQ), 8 GB of memory, no graphics card, local database. One question at a time.

| Measure | Value |
|---|---|
| Middle | 1.26 s |
| 90% within | 1.59 s |
| 95% within | 1.71 s (interval 1.60 to 1.92 s) |
| 99% within | 2.17 s |
| Slowest | 2.80 s |
| First search after the start | 4.5 s |
| Memory of the search process, highest | 1,606 MB |
| Memory of the whole computer, highest | 7,784 MB |
| Errors and timeouts | 0 of 150 |

| Step | Middle | 95% within |
|---|---|---|
| analysis | 3 ms | 5 ms |
| channels | 97 ms | 139 ms |
| database | 42 ms | 78 ms |
| embedding | 42 ms | 61 ms |
| evidence | 45 ms | 94 ms |
| fusion | 30 ms | 45 ms |
| references | 8 ms | 26 ms |
| rerank | 1064 ms | 1472 ms |

The reranker takes about 85% of the time. A package has 53,456 characters in the middle, in 30 provisions. The computer was almost out of memory during the run and was in light use by other programs, so a quieter machine may be faster. Many users at once were not tested.
