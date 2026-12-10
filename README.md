# ClaimVeritas

ClaimVeritas is a research project that checks short English regulatory claims against a frozen subset of the EU Artificial Intelligence Act. It shows a verdict for each claim, exact source quotations when available, and how the system found the evidence. The results are for research and decision support. They are not legal advice or compliance certification.

[Live showcase](https://claimveritas.vercel.app/) · [System demo](https://claimveritas.vercel.app/#demo) · [Verification workspace](https://claimveritas.vercel.app/workspace) · [Evaluation](https://claimveritas.vercel.app/#evaluation)

## Documentation

| Document | What it covers |
|---|---|
| [ClaimVeritas Report (PDF)](docs/ClaimVeritas-Report.pdf) | Abstract, related research, system design, experimental method, results, limitations, and references |
| [Website master guide (PDF)](docs/ClaimVeritas-Master-Guide.pdf) | Step-by-step instructions for navigating the site, replaying cases, reading evidence, and presenting the project |
| [Final evaluation artifacts](https://github.com/Sabeeh138/ClaimVeritas/tree/release/claimveritas-v1.0/evaluation/results/admission-v3) | Scored cases, analysis, benchmark receipts, and charts |
| [Read-only scoring instructions](https://github.com/Sabeeh138/ClaimVeritas/blob/release/claimveritas-v1.0/evaluation/results/admission-v3/reproduce.md) | Recompute published scores from saved artifacts without new provider calls |
| [Presentation slides (PDF)](https://github.com/Sabeeh138/ClaimVeritas/blob/release/claimveritas-v1.0/final-presentation/ClaimVeritas_Final_Presentation.pdf) | Final presentation deck |
| [Release and verification notes](https://github.com/Sabeeh138/ClaimVeritas/blob/release/claimveritas-v1.0/docs/release-verification.md) | Verified checkpoints, exclusions, and release constraints |

## Try it

1. Open the [System demo](https://claimveritas.vercel.app/#demo) and choose **CV-01** to see a supported case from a historical OpenAI run.
2. Open **Evidence & findings** and compare the exact quote with its original context.
3. Select **Investigation replay** to see how the stored run reached its decision.
4. Open [Evaluation](https://claimveritas.vercel.app/#evaluation) to inspect all 20 outcomes or filter the case list.

The public homepage is a read-only showcase of saved results. The workspace can read a run when it exists in the connected database. The GitHub release restricts new browser submissions to localhost, so public workspace submissions return HTTP 403. The hosted backend runs in offline mode with provider calls disabled.

## Architecture

```text
Next.js workspace → FastAPI → LangGraph
  → PostgreSQL full-text search + local FastEmbed / pgvector
  → reciprocal rank fusion → audited reference traversal
  → exact quote verification → structured assessment
  → deterministic verdict → stored result + append-only review
```

The frozen English corpus comes from the [original Official Journal edition](https://eur-lex.europa.eu/eli/reg/2024/1689/oj). It contains **347 sections** from **15 articles and five annexes**, with **375 embedding chunks**. Local CPU embeddings use `BAAI/bge-small-en-v1.5` (384 dimensions). Search combines lexical and dense rankings. The graph can follow 12 audited reference occurrences, up to two hops. The quote verifier checks the original text and exact offsets. Human review records append to the history alongside the machine verdict.

| Mode | What runs |
|---|---|
| Saved showcase | Bundled original results and traces. No inference or API credits on playback. |
| Offline mock | Real retrieval and quotation checks with scripted assessments. |
| Bounded local OpenAI | Live structured model calls under a fresh owner-approved session with spending limits. |

The evaluated application is [`62e64cf`](https://github.com/Sabeeh138/ClaimVeritas/commit/62e64cf). The citation-first showcase is [`bf0fcc0`](https://github.com/Sabeeh138/ClaimVeritas/commit/bf0fcc0). The public deployment uses Vercel and Railway. The homepage routing, favicon and workspace styling were deployed separately from the measured application release.

## Final benchmark · admission-v3

| Measure | Result |
|---|---:|
| Completed cases / execution failures | 20/20 · 0 failures |
| Verdict agreement | 75% (15/20), 95% Wilson interval 53.1–88.8% |
| Retrieval case hit@5 | 100% (15/15 eligible) |
| Retrieval recall@5 | 77.3% micro (17/22 IDs) · 85.6% macro |
| Exact quotation integrity | 100% (30/30 returned spans) |
| Logged tool success | 100% (106/106) |
| Insufficient-evidence recall | 40% (2/5) |
| Strict multi-hop evidence coverage | 0/5 |
| Worker latency | 25.371 s median · 35.993 s p95 |
| Provider usage | 64 calls · 63,889 tokens · $0.180826 historical estimated cost |

The 20 references were AI-annotated and frozen before execution. They were not independently validated by human experts. Hit@5 means at least one required section appeared in the first five results. A quotation can be exact even when it misses the decisive provision. Five verdicts differed from their references. Several multi-hop cases used parent article or annex IDs or lacked the required audited path. See the [error analysis](https://github.com/Sabeeh138/ClaimVeritas/blob/release/claimveritas-v1.0/evaluation/results/admission-v3/analysis.md).


## Run locally

Use Git, Docker Desktop configured for Linux containers, Python 3.11, uv 0.13.7, Node.js 24 and npm. First setup needs access to dependencies, container images, and the pinned embedding files.

```powershell
git clone --branch release/claimveritas-v1.0 https://github.com/Sabeeh138/ClaimVeritas.git
Set-Location ClaimVeritas
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
uv sync --project backend --frozen --extra dev
npm --prefix frontend ci
docker compose config --quiet
docker compose up -d --build
```

Keep `LIVE_LLM_ENABLED=false` and `APP_INFERENCE_MODE=mock` for offline assessment. For a new empty database, prepare the pinned model cache, check the source snapshot, and ingest once. The ingestion tool rejects divergent source or database state.

```powershell
.\backend\.venv\Scripts\python.exe scripts/corpus_db.py prepare-model
.\backend\.venv\Scripts\python.exe scripts/ingest.py --check
.\backend\.venv\Scripts\python.exe scripts/corpus_db.py ingest
.\backend\.venv\Scripts\python.exe scripts/corpus_db.py check
.\backend\.venv\Scripts\python.exe scripts/docker_smoke.py
```

On Linux/macOS, use `backend/.venv/bin/python` in place of the Windows path. Run the commands from the checkout root.

- [Local workspace](http://localhost:3000/)
- [Local showcase](http://localhost:3000/showcase)
- [Local backend API docs](http://127.0.0.1:8000/docs)
- [Local readiness endpoint](http://127.0.0.1:8000/api/v1/ready)

The local release uses `/` for the workspace. The public Vercel site uses `/` for the showcase and `/workspace` for the form. A fresh database contains the ingested corpus. Historic runs require an authorized backup or the bundled read-only showcase.

To stop local services while preserving the database volume, use `docker compose stop`. For the optional live model workflow, follow the [owner-approved OpenAI operating guide](https://github.com/Sabeeh138/ClaimVeritas/blob/release/claimveritas-v1.0/docs/hosted-application.md). Keep provider keys on the backend.


## Verify and troubleshoot

From the repository root, run the standard checks and the frontend contract checks:

```powershell
.\backend\.venv\Scripts\python.exe scripts/verify.py
node scripts/test-workspace.mjs
node scripts/test-presentation.mjs
```

For tests that require a running database and the local embedding cache, run `.venv\Scripts\python.exe -m pytest --run-db --run-model -ra` from `backend/`. The default test run skips those opt-ins.

| Problem | What to check |
|---|---|
| Local database is unavailable | Run `docker compose ps` and check service startup and migrations. |
| Source or model cache is missing | Restore the pinned assets and rerun the corpus check. See the [corpus guide](https://github.com/Sabeeh138/ClaimVeritas/blob/release/claimveritas-v1.0/docs/corpus.md). |
| Public form returns 403 | Use the local verification form for new offline claims, or choose a saved case in the public showcase. |
| Saved run is missing | Confirm its UUID and database. See [backup and restore](https://github.com/Sabeeh138/ClaimVeritas/blob/release/claimveritas-v1.0/docs/backup-restore.md) or open the equivalent bundled case. |
| Hosted admission is blocked | Review the owner approval, runtime configuration and remaining session allowance. See the [live-mode policy](https://github.com/Sabeeh138/ClaimVeritas/blob/release/claimveritas-v1.0/docs/hosted-application.md). |


## Repository map

| Path | Responsibility |
|---|---|
| `frontend/` | Next.js workspace, presentation, and showcase |
| `backend/` | FastAPI service, orchestration, retrieval, citation checks, migrations |
| `contracts/` | API contracts and controlled fixtures |
| `data/` | Source provenance, frozen corpus and model pins |
| `evaluation/` | Benchmark inputs, saved outputs and scoring |
| `scripts/` | Corpus ingestion, diagnostics and verification |
| `docs/` | Research, deployment, and user documentation |

## Known limitations

- The prototype covers a frozen subset of the original English EU AI Act edition. It does not check the full current law or certify compliance.
- The evaluation sample is small and AI-annotated. It does not estimate performance against independent human judgments.
- Retrieval can miss required sections or emit a coarser source ID. Exact text matching establishes quotation provenance, not legal entailment.
- Public browser submissions are blocked by the localhost origin restriction, and the historical database views depend on stored runs.
- The release’s live mode is designed for a local single-owner session, with no automatic provider fallback.

## Team

Final Year Project · FAST National University of Computer & Emerging Sciences

**Project supervisor:** Dr Farrukh Shahid

| Member | Student ID | Role |
|---|---|---|
| Muhammad Abbas | 23K-0068 | Team Lead |
| Muhammad Sabeeh | 23K-0002 | Team Member |
| Zaid Bin Naveed | 23K-0028 | Team Member |

