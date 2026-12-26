# Legal retrieval engine (Phase 2A)

**[Phase 2B](phase-2b/README.md) builds on this and is better on new questions.** This page describes Phase 2A, which still runs unchanged as the baseline.

It takes a question about Karachi property, finds provisions of law and returns them with source, page, status and limits. It does not answer the question, and it is not part of the website.

**It is not ready for public answers.** On new questions it put a right provision in the first five results for 45% (14 of 31). The target was 80%.

| Document | Content |
|---|---|
| [How it works](01_ARCHITECTURE.md) | Six diagrams and a map of the code |
| [Database](02_DATABASE.md) | Tables, rules and versions |
| [Corpus readiness](03_CORPUS_READINESS.md) | Repairs, exact counts, weak areas |
| [Chunks and models](04_CHUNKING_AND_MODELS.md) | Chunk statistics and model comparison |
| [References and changes](05_REFERENCES_AND_AMENDMENTS.md) | How references are followed and changes shown |
| [Evidence and status](06_EVIDENCE_AND_COVERAGE.md) | The package, its checks and the eight statuses |
| [Search and ranking](07_SEARCH_AND_RANKING.md) | Exact, word and meaning search, joining, reranking |
| [Results](08_RESULTS.md) | Method, experiments, held-out result and failures |
| [Ten demonstrations](12_DEMONSTRATIONS.md) | Real output, good and bad |
| [Run it yourself](09_REPRODUCTION.md) | Commands |
| [Limits](10_LIMITS.md) | What not to rely on |
| [Supervisor report](11_SUPERVISOR_REPORT.md) | The report for the next prompt |
