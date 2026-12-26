# Run it yourself

You need the Phase 2A index first. See the [Phase 2A guide](../09_REPRODUCTION.md). Phase 2B has no migration, embeds nothing again and downloads nothing.

Set the database in every new window, and check the name before you run anything. Never use the older `claimveritas` database.

```powershell
$env:LOCAL_DATABASE_URL = "postgresql+psycopg://claimveritas:<local password>@127.0.0.1:5432/claimveritas_karachi"
```

## Experiments

Each command prints totals. Rows for single questions go to `data/raw/legal_corpus/experiments/`, which Git ignores. Results for the reports go to `data/karachi/retrieval/results/phase-2b/`.

| Step | Command after `backend\.venv\Scripts\python scripts\` | Time here |
|---|---|---|
| Audit of the topic list | `retrieval_experiments.py audit` | 1 min |
| New wording of the index, 1,400 chunks | `representation_experiment.py` | 15 min |
| Fit the weights in folds | `retrieval_experiments.py fit` | 5 min |
| A, the frozen Phase 2A | `retrieval_experiments.py run A A-unseen A-unseen-rerank A-none` | 5 min |
| B, meaning search alone | `retrieval_experiments.py run B` | 1 min |
| C, cleaned topic list | `retrieval_experiments.py run C` | 1 min |
| Words by hand, five ways | `retrieval_experiments.py run words-neither words-general words-list words-corpus words-general-rerank` | 6 min |
| D, area rules | `retrieval_experiments.py run D D-no-area` | 2 min |
| E, laws first | `retrieval_experiments.py run E laws-3 laws-5 laws-10 laws-parallel laws-parallel-rerank` | 8 min |
| F, wording of the index | See the second row | |
| G, joining | `retrieval_experiments.py run G fusion-A fusion-B fusion-C fusion-D fusion-E fusion-F fusion-G no-references rerank-20 rerank-25` | 15 min |
| H, language model plan | Not run. See [the planner](04_QUERY_PLANNER.md) | |
| I, the complete search | `retrieval_experiments.py run I I-cleaned I-list` | 5 min |
| Join into one table | `retrieval_experiments.py table` | 1 min |
| Where provisions are lost | `retrieval_experiments.py diagnose` | 4 min |
| Evidence check | `retrieval_experiments.py calibrate --again` | 5 min |
| Spelling and mixed language | `retrieval_experiments.py multilingual` | 3 min |
| Questions that name an authority | `retrieval_experiments.py areas` | 1 min |
| Ten demonstrations | `retrieval_experiments.py demonstrate` | 1 min |
| Exact lookups, quotations, speed | `retrieval_experiments.py regressions` | 3 min |

`freeze` and `diagnostic` refuse to run a second time. `blind NAME` runs once for each frozen set and configuration.

The first run of the new search copies the vectors from the database to `data/raw/legal_corpus/vectors/`. Later starts read that file. It is made again when the index changes.

## The local page

Start it as in Phase 2A, with `CLAIMVERITAS_DEV_RETRIEVAL=1`. Choose the system, and choose a second one under "Compare with". The page opens with Phase 2B. Calls to the local service without a `system` still run Phase 2A.

## Tests

```powershell
backend\.venv\Scripts\python scripts\verify.py
```

```powershell
backend\.venv\Scripts\python -m pytest backend\tests\integration --run-db
```

```powershell
node scripts\test-retrieval-e2e.mjs
```

## Going back

Phase 2B is a layer beside Phase 2A. `RetrievalConfig()` or `system: phase_2a` runs the old search with the same results as before, and no stored data has to change.
