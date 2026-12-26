# ClaimVeritas

ClaimVeritas shows what the Karachi Building and Town Planning Regulations, 2002 print for a plot, with the official page each rule comes from. It is for the general public. It needs no login, API key or language model.

It does not approve a plan, confirm ownership, or give legal advice. Later amendments may be missing and some printed text contradicts itself, so every answer says what to confirm with the authority.

## Documentation

| Document | What it covers |
|---|---|
| [Phase 1A.1](docs/karachi/phase-1a-1.md) | Latest changes, deployment notes and limits |
| [Source coverage](docs/karachi/source-coverage.md) | Official documents used, and what is missing |
| [Regulatory validation](docs/karachi/regulatory-validation.md) | How contradictions are found and handled |
| [Local development](docs/karachi/local-development.md) | Setup, database environments and tests |
| [Karachi Zoning Explorer](docs/karachi/phase-1a-zoning-explorer.md) | How the lookup works and what each outcome means |
| [Legal retrieval engine](docs/karachi/retrieval/README.md) | Phase 2A: how provisions of law are found, and how well. Local only, not on the website |
| [Search on new questions](docs/karachi/retrieval/phase-2b/README.md) | Phase 2B: better search, area rules, evidence statements and question collection. Local only |
| [Dataset](data/karachi/zoning/README.md) | The source, how each value was checked, and known conflicts |

## Run locally

You need Git, Docker Desktop, Python 3.11, uv, Node.js 24 and npm. With Docker, one command migrates the database, imports the rules and starts everything:

```powershell
docker compose up -d --build --wait
```

Then open <http://127.0.0.1:3000>. To run the parts separately, follow the [setup guide](docs/karachi/local-development.md).

Local work never uses a hosted database, even if your `.env` holds a hosted URL.

## Checks

```powershell
uv sync --project backend --frozen --extra dev --extra corpus --extra retrieval
```

```powershell
npm --prefix frontend ci
```

```powershell
backend\.venv\Scripts\python scripts/verify.py
```

## Repository map

| Path | Holds |
|---|---|
| `frontend/` | Next.js page and API proxy |
| `backend/` | FastAPI service, rule matching and migrations |
| `data/karachi/` | The checked rules and the index of the [legal corpus](docs/karachi/legal-corpus/01_EXECUTIVE_SUMMARY.md) |
| `contracts/` | OpenAPI contract |
| `scripts/` | Import and checks |
| `docs/karachi/` | Current documentation |

## Earlier EU AI Act version

ClaimVeritas first checked claims against the EU AI Act. That application was removed. Its code is in the Git history up to `f7fb54a` and in the [v1.0 release branch](https://github.com/Sabeeh138/ClaimVeritas/tree/release/claimveritas-v1.0).

The other files in `docs/`, `evaluation/`, `final-presentation/` and `plan.md` are records of that version. Nothing in the application uses them.

## Team

Final Year Project · FAST National University of Computer & Emerging Sciences

**Project supervisor:** Dr Farrukh Shahid

| Member | Student ID | Role |
|---|---|---|
| Muhammad Abbas | 23K-0068 | Team Lead |
| Muhammad Sabeeh | 23K-0002 | Team Member |
| Zaid Bin Naveed | 23K-0028 | Team Member |
