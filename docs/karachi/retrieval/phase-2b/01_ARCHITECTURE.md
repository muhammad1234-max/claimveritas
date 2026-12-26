# How the Phase 2B search works

Phase 2B changes how provisions are found and how honestly a result describes itself. It writes no legal answer. The Phase 2A search, its settings and its results are unchanged and can still be run.

```mermaid
flowchart TD
  Q[Question, kept as typed] --> X[Exact lookup by law and number]
  Q --> J[Area: declared, established, suggested or unknown]
  Q --> D[General dictionary: everyday, Roman Urdu and Urdu words]
  Q --> T[Topic list of Phase 2A, cleaned]
  Q -.optional, off.-> P[Language model plan, checked against the question]
  D --> S[Word search and meaning search over all provisions]
  T --> S
  P -.-> S
  Q --> S
  S --> F[One score: fitted weights over named signals]
  J --> F
  R[(References inside the laws)] --> F
  K[(Kind of law: main, amending, older, guidance)] --> F
  F --> M[Local reranker over the first ten]
  X --> E[Evidence package]
  M --> E
  E --> A[Assessment: five separate statements, never an answer]
```

## Modules

All are in `backend/app/domains/karachi_property/retrieval/`.

| File | What it does |
|---|---|
| `general.py` | The new search. `GeneralConfig` runs it, `RetrievalConfig` runs Phase 2A on the same object |
| `vocabulary.py` | 492 ordinary words (224 Roman Urdu, 113 Urdu, 155 English) with plain legal words. No sentence patterns |
| `terminology.py` | Audit and cleaned form of the Phase 2A topic list, and the "as unseen" test |
| `jurisdiction.py` | What is known about the area, and which laws it rules out |
| `planner.py` | Optional language model plan with strict checks. Off by default |
| `sufficiency.py` | The separate statements about a result |
| `representation.py` | The tested new wording of the index. Not in use, because it did not help |
| `questions.py` | Rules for collected questions: format, private data, grouping, freezing |

## Why one score instead of joining ranks

Phase 2A gave each list equal rights and joined places. Now every provision has a value for each signal, and the score is a weighted sum. The weights were fitted on development questions in grouped folds. Three were set by hand: a law that the question names, and the two channels of the topic list. All were then frozen in `data/karachi/retrieval/phase_2b_configuration.json`. The page and the evidence package show what each signal added, so a place can always be explained.

The signals are: the question's own words and meaning, dictionary words, topic list words, how often other provisions refer to this one, whether the law is amending, older, a judgment or guidance, whether the question names it, whether it belongs to the area, and whether it covers the topic.

## What did not change

The corpus, the chunks, the vectors, the embedding model, exact lookup, citation checks and the evidence package format are those of Phase 2A. Nothing was embedded again. There is no migration.
