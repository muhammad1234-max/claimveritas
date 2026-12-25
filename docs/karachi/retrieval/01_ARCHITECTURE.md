# How the search works

The search finds provisions of law for a question and returns them with their source, page, status and limits. It writes no answer and gives no advice. It uses no paid service and no language model that writes text.

## From official file to index

```mermaid
flowchart LR
  A[Official PDF, Word or web file] --> B[Phase 1B: text, provisions, references]
  B --> C{Text readable?}
  C -- no --> X[Kept as unavailable, never indexed]
  C -- yes --> D[Eligibility: six separate permissions]
  D --> E[(PostgreSQL: laws, provisions, pages, notes)]
  E --> F[Chunks of at most 256 tokens, one parent each]
  F --> G[Checks]
  G -- all zero --> H[New index in use]
  G -- any problem --> I[Old index stays in use]
```

## Vectors

```mermaid
flowchart LR
  A[Chunk text with law, chapter and heading] --> B[SHA-256 of the exact input]
  B --> C{Vector stored for this model?}
  C -- yes --> D[Reuse]
  C -- no --> E[Local model on the CPU] --> F[Check size, finite values and length]
  F --> G[(corpus_embeddings)]
  G --> H[HNSW index for one model only]
```

Vectors are keyed by model fingerprint and input, so a second run embeds only what is new. Every 256 vectors are saved, and a stopped run continues where it ended.

## One search

```mermaid
flowchart TD
  Q[Question, kept as typed] --> U[Fixed rules: laws, numbers, topics, places, language]
  U --> X[Exact lookup by law and number]
  U --> L[Word search, BM25]
  U --> S[Meaning search, pgvector]
  U --> P[Legal words for the topic]
  P --> L
  P --> S
  L --> F[Reciprocal rank fusion]
  S --> F
  F --> W[Named adjustments]
  X --> T[Exact matches first]
  W --> T
  T --> R{Reranker on?}
  R -- yes --> M[Local cross-encoder reorders the first results]
  R -- no --> K[Results]
  M --> K
```

Exact lookup, word search and the evidence package work without the model. If the model is missing or fails, the result says that meaning search did not run.

## Following references

```mermaid
flowchart LR
  A[Found provision] -- "subject to section 5" --> B[Section 5]
  C[Another provision] -- "under section 3" --> A
  B --> D{Already on the path?}
  D -- yes --> E[Stop: no circles]
  D -- no --> F[Second step, only if asked]
  A -. target unknown .-> G[Listed as unresolved, never followed]
```

At most 2 steps and 12 added provisions. A provision that search and references both find keeps both.

## The evidence package

```mermaid
flowchart TD
  A[Ranked provisions] --> B[Read text, pages, notes and changes from the database]
  B --> C[Check fingerprint, offsets, page and source link]
  C -- fails --> D[Text removed, warning added]
  C -- passes --> E{Use allowed?}
  E -- typed text --> F[Exact source text, may be quoted]
  E -- scan --> G[Shown as unchecked scan, not quotable]
  E -- weak scan --> H[Text not shown]
  F --> P[Package: provisions, judgments, exceptions, definitions, changes, missing information, coverage]
  G --> P
  H --> P
```

## Later: a model that writes

This is not built. It shows where a language model would connect.

```mermaid
flowchart LR
  Q[Question] --> R[This search] --> P[Evidence package]
  P --> S{Coverage status}
  S -- clarification, outside or insufficient --> A[Ask back or decline, without a model]
  S -- evidence found --> M[Language model sees only the package]
  M --> V[Check every citation and quote against the package]
  V -- fails --> A
  V -- passes --> O[Answer with sources and limits]
```

## Code

| File in `backend/app/domains/karachi_property/retrieval/` | Job |
|---|---|
| `corpus.py`, `eligibility.py` | Phase 1B files plus what each provision may be used for |
| `chunking.py` | Chunks and their parents |
| `models.py` | Pinned models, download check, embedding, reranking |
| `store.py` | Import, chunks, vectors, index checks and the switch |
| `query.py`, `glossary.py`, `limits.py` | Reading the question with fixed rules |
| `lexical.py`, `semantic.py`, `search.py` | The channels, fusion and adjustments |
| `graph.py` | References |
| `evidence.py`, `coverage.py` | The package, its checks and its status |
| `evaluation.py` | Metrics |
| `explorer.py` | The local page |
