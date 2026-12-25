# Recommended design for the assistant

This is a proposal. Nothing here is built.

```mermaid
flowchart TD
  U[User question] --> S[Remove personal details]
  S --> K{Which category and area?}
  K -- fact missing --> A[Ask one or two questions]
  A --> K
  K -- clear --> F[Filter by area, status and permission]
  F --> X[Exact lookup of section numbers]
  F --> B[Keyword search]
  F --> V[Meaning search, English and Urdu]
  X --> M[Merge the lists]
  B --> M
  V --> M
  M --> E[Add parent section, provisos and referenced sections]
  E --> L[Model writes from these provisions only]
  L --> C{Ten citation checks pass?}
  C -- no --> R[Refuse, or show the sources only]
  C -- yes --> O[Answer with pages, status and limits]
```

## Order of work

1. **Filter first.** Remove `QUARANTINED`, `REFERENCE_ONLY` and laws of the wrong area before any search. A good match from the wrong area is worse than no match.
2. **Exact lookup.** Section numbers and titles go straight to the identifier.
3. **Keyword search.** PostgreSQL full-text search is enough at this size.
4. **Meaning search.** Use an open multilingual embedding model that runs locally, with vectors in the PostgreSQL extension that the project already has. It must handle Urdu and Roman Urdu. Test two models on the question bank before choosing.
5. **Merge** with reciprocal rank fusion. Add a reranker only if tests show that it helps.
6. **Add context.** Bring in the parent section, provisos, time limits and one step of references.
7. **Write.** Use a free API model. Check its current limits and data policy at that time. Give it only the selected provisions.
8. **Check every citation** with the existing code. Software decides, not the model.

The zoning tool should be called as a function. Floors and ratios must come from it and not from the model.

## Tests before release

- Did the right provision appear in the first ten results? Measure this on the held-out questions.
- Did it ask for the area when the area was missing?
- Did it refuse when the source is missing?
- Were all quotations exact?

## Before that phase

- Two team members should check at least 60 question-to-provision links against the page images. A lawyer's check would be better, but the project has no legal reviewer yet.
- The first group of missing documents should be requested now, because offices are slow.
