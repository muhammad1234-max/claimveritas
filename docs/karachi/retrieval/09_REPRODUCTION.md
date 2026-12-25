# Run it yourself

You need the private corpus files in `data/raw/legal_corpus/`. They are not in Git. The [Phase 1B guide](../legal-corpus/16_REPRODUCTION_GUIDE.md) shows how to rebuild them from the official sources.

```powershell
uv sync --project backend --frozen --extra dev --extra corpus --extra retrieval
```

```powershell
docker compose up -d --wait db
```

Use a database of its own, so that nothing else is touched. Set the variable again in every new window.

```powershell
$env:LOCAL_DATABASE_URL = "postgresql+psycopg://claimveritas:<local password>@127.0.0.1:5432/claimveritas_karachi"
```

```powershell
Push-Location backend; .venv\Scripts\python -m alembic upgrade head; Pop-Location
```

Download the two models once. This is the only step that uses the network.

```powershell
backend\.venv\Scripts\python scripts/legal_index.py prepare-model multilingual-e5-small mmarco-minilm-l12
```

```powershell
backend\.venv\Scripts\python scripts/legal_index.py import
```

```powershell
backend\.venv\Scripts\python scripts/legal_index.py build
```

On the test laptop the build takes about an hour: 41 s to import, 2.3 minutes to cut, and about 55 minutes to embed at 12.5 chunks a second. Other work at the same time halved that speed. You can stop it and run it again. `--lexical-only` builds an index without a model in about two minutes.

## Use

```powershell
backend\.venv\Scripts\python scripts/legal_search.py search --query "Can I be removed from a rented shop?"
```

```powershell
backend\.venv\Scripts\python scripts/legal_index.py stats
```

```powershell
backend\.venv\Scripts\python scripts/retrieval_evaluation.py benchmark
```

## The local page

Set this in both windows, then start the backend and the frontend with `npm run dev`. Open <http://localhost:3000/dev/retrieval>. Use `localhost`, because the development server refuses its scripts to `127.0.0.1`.

```powershell
$env:CLAIMVERITAS_DEV_RETRIEVAL = "1"
```

The page does not exist in a production build, with a hosted database, or without that setting. It answers only this computer and has no export.

## Tests

```powershell
backend\.venv\Scripts\python scripts/verify.py
```

```powershell
backend\.venv\Scripts\python -m pytest backend/tests/integration --run-db
```

```powershell
node scripts/test-retrieval-e2e.mjs
```
