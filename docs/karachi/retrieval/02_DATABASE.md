# Database

Migration `0007_legal_retrieval` adds 15 `corpus_*` tables. It changes no other table and can be reversed. PostgreSQL 17 with pgvector 0.8 holds everything, so no second search server is needed.

| Table | Holds |
|---|---|
| `corpus_datasets` | One row for each imported dataset. One is active |
| `corpus_instruments` | Laws, judgments and guidance, with territory, status and amending laws |
| `corpus_documents`, `corpus_dataset_documents` | One row for each version of a file, and which dataset uses it |
| `corpus_pages`, `corpus_provisions`, `corpus_notes` | Source text, provisions with offsets, and editors' notes |
| `corpus_references`, `corpus_amendments` | References and changes, all marked as machine-extracted |
| `corpus_chunkings`, `corpus_chunks` | Chunk settings and chunks |
| `corpus_embedding_profiles`, `corpus_embeddings` | Model fingerprints and vectors |
| `corpus_index_runs` | Every build. One is active |
| `corpus_benchmark_runs` | Measured results with the labels' fingerprint |

## Rules the database keeps

- Pages, provisions, notes and vectors cannot be updated. A change needs a new version.
- A vector must have the size of its model.
- A document is written again only when its file, text, split, notes or rules for use change.
- A new index becomes active in one step, after these counts are all zero: documents without chunks, chunks of unreadable text, chunks outside their provision, provisions in no chunk, provisions not on their page, chunks without a vector.
- A failed build is recorded and the old index stays in use.
- The scripts refuse a hosted database.

`scripts/legal_index.py prune` removes versions, chunks and vectors that no kept index needs.
