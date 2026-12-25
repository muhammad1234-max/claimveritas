# Local development

Local work uses the PostgreSQL service in `compose.yaml` and nothing else. A hosted database URL in your `.env` is ignored, and a remote address is refused before any connection is made.

## The four environments

`CLAIMVERITAS_ENV` picks one. It is read from the process environment only, never from `.env`. If it is not set, the environment is `local`.

| Environment | Variable | Where it may be set | What is accepted |
|---|---|---|---|
| `local` (default) | `LOCAL_DATABASE_URL` | `.env` or the shell. It has a default | `127.0.0.1`, `localhost`, `::1`, or `db` inside Docker, port 5432 only |
| `test` | `TEST_DATABASE_URL` | `.env` or the shell. It has a default | The same loopback addresses, and the database name must end in `_test` |
| `staging` | `STAGING_DATABASE_URL` | The process environment only | Any one PostgreSQL host |
| `production` | `DATABASE_URL` | The process environment only | Any one PostgreSQL host |

There is no fallback between them. A hosted service with a missing variable stops at startup.

The check also refuses other loopback ports, because a port forward can lead to a hosted database. It refuses URL options and `PG*` variables that could redirect the connection. Error messages never contain a URL.

**Your existing `.env` still works.** Its `DATABASE_URL` is not read for local work, and you do not need to edit it.

## Set up

You need Docker Desktop, Python 3.11, uv, Node.js 24 and npm. `.env` is optional, because `.env.example` holds the defaults. Run these at the repository root.

```powershell
uv sync --project backend --frozen --extra dev --extra corpus --extra retrieval
```

```powershell
npm --prefix frontend ci
```

```powershell
docker compose up -d --wait db
```

```powershell
Push-Location backend; .venv\Scripts\python -m alembic upgrade head; Pop-Location
```

```powershell
backend\.venv\Scripts\python scripts\zoning_db.py import
```

The import prints the database it is about to change. Start the backend:

```powershell
Push-Location backend; .venv\Scripts\python -m uvicorn app.main:app --port 8000; Pop-Location
```

In a second terminal, start the page:

```powershell
npm --prefix frontend run dev
```

Open <http://127.0.0.1:3000/karachi/zoning> and <http://127.0.0.1:3000/karachi/sources>.

With Docker only, `docker compose up -d --build --wait` does all of this.

## Tests

Everything that needs no database or browser:

```powershell
backend\.venv\Scripts\python scripts\verify.py
```

Database tests. They create their own databases on the local server and drop them:

```powershell
Push-Location backend; .venv\Scripts\python -m pytest --run-db tests/integration; Pop-Location
```

Browser tests. They need both servers running, and Chrome or Edge. The folder is optional, and every screenshot in it is labelled with the site it shows:

```powershell
node scripts/test-zoning-e2e.mjs tmp/screenshots
```

## Changing a hosted database

This is a deployment step, not part of local work. It needs the environment and the same name in the command:

- `alembic -x target=production upgrade head`
- `python scripts/zoning_db.py import --target production`

`backend/Railway.Dockerfile` runs both when the service starts, so deploying that image changes the production database. See [phase 1A.1](phase-1a-1.md#before-any-deployment).
