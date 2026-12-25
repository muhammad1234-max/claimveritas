# Proposed AI architecture

> **Update, 2026-12-25.** Users are the general public, there is no legal reviewer, and zoning law is part of the goal. Where this report mentions organisations, a lawyer's sign-off or a review team, follow `13_ZONING_AND_LAND_USE_LAW.md` and `SUPERVISOR_REPORT.md` instead.

**Principle:** the model reads language, code decides facts. A language model never compares numbers, picks the matching project alone or writes a legal conclusion.

## Nineteen steps and who does them

| Step | Method | Model? |
|---|---|---|
| 1 Submission, 2 input type | API checks | No |
| 3 File handling, 5 OCR and tables | PyMuPDF, pdfplumber, RapidOCR, OpenCV | No |
| 4 Advertisement understanding | OCR text to typed fields, rules first | Free model, checked output |
| 6 Claim splitting | Free model with strict schema, existing step | Yes |
| 7 Property identification | SQL keys, plot key, RapidFuzz candidates | No |
| 8 Jurisdiction | Rules: scheme, cantonment list, SITE list | No |
| 9 Record retrieval | SQL | No |
| 10 Law retrieval | Existing hybrid search with filters | Embeddings only, local |
| 11 References | Existing traversal | No |
| 12 Numbers and dates | Python `Decimal` and `date` | No |
| 13 Evidence check | Existing exact quote matching | No |
| 14 Counter-evidence | SQL for notices, revisions, other approvals on the plot | No |
| 15 Contradiction | Typed comparator per claim type | No |
| 16 Completeness | Checklist per claim type | No |
| 17 Verdict | Decision table | No |
| 18 Human review | Queue for organisations | Person |
| 19 Report | Template plus short model wording that can only use verified facts | Optional |

About 3 of 19 steps need a language model. That suits free tiers: the current Groq pacing is 1,000 requests and 200,000 tokens a day (`api/groq_application.py:46-50`).

## Diagrams

### Document ingestion
```mermaid
flowchart LR
  A[Register page] --> B[Fetch and hash]
  B --> C{Real text layer?}
  C -- yes --> D[PyMuPDF and pdfplumber]
  C -- no --> E[RapidOCR with boxes]
  D --> F[Typed field rules]
  E --> F
  F --> G{Matches register row?}
  G -- yes --> H[Cross-checked]
  G -- no --> I[Human check]
  I --> H
  H --> J[(Postgres)]
```

### Investigation
```mermaid
flowchart TD
  U[Text, ad image or NOC] --> P[Read input]
  P --> C[Split into typed claims]
  C --> S{In scope?}
  S -- no --> X[Explain exclusion]
  S -- yes --> R[Identify project]
  R --> T{Claim type}
  T -- fact --> Q[SQL and comparator]
  T -- law --> L[Hybrid search and quotes]
  Q --> K[Counter-evidence]
  L --> K
  K --> V[Decision table]
  V --> O[Report or review queue]
```

### Entity resolution
```mermaid
flowchart TD
  A[Name, plot, NOC no, builder] --> B{Two independent keys agree?}
  B -- yes --> C[Linked]
  B -- no --> D[Candidates by plot, file no, fuzzy name]
  D --> E{How many?}
  E -- none --> F[Not found in register]
  E -- one --> G[Ask user or reviewer]
  E -- many --> H[Ambiguous: ask for plot]
```

### Legal retrieval
```mermaid
flowchart LR
  Q[Legal question and date] --> F[Filter Karachi and version in force]
  F --> H[Vector and text search]
  H --> R[Rank fusion]
  R --> T[Follow references]
  T --> M[Model picks passages]
  M --> V[Exact quote check]
  V --> S[Cited answer or abstain]
```

### Verdict
```mermaid
flowchart TD
  A[Comparator result] --> B{Project confirmed?}
  B -- no --> I[INSUFFICIENT plus AMBIGUOUS flag]
  B -- yes --> C{Verified fields?}
  C -- no --> R[INSUFFICIENT plus REVIEW flag]
  C -- yes --> D{Official records agree?}
  D -- no --> F[INSUFFICIENT plus CONFLICT flag]
  D -- yes --> E{Match}
  E -- all --> S[SUPPORTED]
  E -- some --> P[PARTIALLY_SUPPORTED]
  E -- none --> N[CONTRADICTED]
```

## Is LangGraph still right?

Yes. The work is a fixed sequence with a few branches, saved state and a pause for review. Keep one graph with typed routes. There is no case for several autonomous agents: they would add cost, use up free quota and make results harder to repeat.

## Reused directly

Exact quote verification, rank fusion, reference traversal, strict schemas, immutable run records, quota pacing, local embeddings and graph structure. The EU prompts and the Article 12(1) renderer stay in the EU pack.

## Privacy with free model APIs

Send only the claim text and masked passages, never the NOC image or a CNIC. Check the provider's data terms before customer documents are used. A free tier is fine for a demo, but an organisation will ask about data terms and uptime.
