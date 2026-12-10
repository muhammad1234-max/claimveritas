"""Read-only G0/G2 Docker checks against already-running Compose services.

Does not start/stop services, migrate, create application tables, or touch volumes.
Run from any directory using the installed backend Python after Compose startup.
"""

import json
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def compose(*arguments: str) -> str:
    result = subprocess.run(
        ["docker", "compose", *arguments],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
        timeout=45,
    )
    if result.returncode:
        # Driver/Compose errors can contain settings; keep raw diagnostics out of output.
        raise RuntimeError("Docker check failed; inspect service status locally.")
    return result.stdout.strip()


def main() -> None:
    compose("config", "--quiet")
    sql = """SELECT json_build_object(
      'database', current_database(),
      'postgres_version', current_setting('server_version'),
      'vector_version', (SELECT extversion FROM pg_extension WHERE extname='vector'),
      'migration_versions', (SELECT json_agg(version_num ORDER BY version_num)
        FROM alembic_version),
      'public_tables', (SELECT json_agg(table_name ORDER BY table_name)
        FROM information_schema.tables WHERE table_schema='public' AND table_type='BASE TABLE'),
      'vector_indexes', (SELECT count(*) FROM pg_indexes WHERE schemaname='public'
        AND (indexdef ILIKE '%USING hnsw%' OR indexdef ILIKE '%USING ivfflat%'))
    );"""
    database = json.loads(
        compose(
            "exec",
            "-T",
            "db",
            "sh",
            "-c",
            'exec psql -X -U "$POSTGRES_USER" -d "$POSTGRES_DB" -At -v ON_ERROR_STOP=1 -c "$1"',
            "claimveritas-smoke",
            sql,
        )
    )
    stage = database["migration_versions"]
    if stage not in (
        ["0001_vector_extension"],
        ["0002_corpus_storage"],
        ["0003_runs_reviews"],
        ["0004_workflow_runs"],
    ):
        raise RuntimeError("Unexpected Alembic migration version.")
    if not database["vector_version"]:
        raise RuntimeError("pgvector extension is unavailable.")
    expected = ["alembic_version"]
    if stage in (["0002_corpus_storage"], ["0003_runs_reviews"], ["0004_workflow_runs"]):
        expected += [
            "documents",
            "embedding_chunks",
            "embedding_profiles",
            "reference_diagnostics",
            "section_embeddings",
            "section_references",
            "sections",
        ]
    if stage in (["0003_runs_reviews"], ["0004_workflow_runs"]):
        expected += ["runs", "atomic_results", "evidence_spans", "review_decisions"]
    if database["public_tables"] != sorted(expected) or database["vector_indexes"]:
        raise RuntimeError("Unexpected application tables or approximate vector indexes.")
    print(json.dumps(database, indent=2))
    backend_probe = """
import json
from sqlalchemy import create_engine, text
from app.core.config import Settings
s = Settings()
engine = create_engine(s.database_url.get_secret_value(), connect_args={'connect_timeout':5},
                       hide_parameters=True)
with engine.connect() as connection:
    assert connection.execute(text('SELECT 1')).scalar_one() == 1
engine.dispose()
assert not s.live_llm_enabled and s.llm_max_calls == 0 and s.llm_max_total_tokens == 0
print(json.dumps({'backend_database_connection': True, 'live_calls_disabled': True}))
"""
    print(compose("exec", "-T", "backend", "python", "-c", backend_probe))
    if stage in (["0002_corpus_storage"], ["0003_runs_reviews"], ["0004_workflow_runs"]):
        print(compose("exec", "-T", "backend", "python", "scripts/corpus_db.py", "check"))
    with urllib.request.urlopen("http://127.0.0.1:8000/api/v1/health", timeout=10) as response:
        health = json.load(response)
    if health != {"status": "ok", "stage": "G0"}:
        raise RuntimeError("Unexpected HTTP liveness result.")
    print("FastAPI HTTP health passed.")
    node = shutil.which("node")
    if not node:
        raise RuntimeError("Node.js required for the frontend render smoke.")
    subprocess.run(
        [node, "scripts/frontend-smoke.mjs"],
        cwd=ROOT,
        env=dict(os.environ, FRONTEND_URL="http://127.0.0.1:3000"),
        check=True,
        timeout=20,
    )
    print("Docker operational smoke passed; no inference or hosted API calls.")


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, OSError, ValueError, subprocess.SubprocessError) as error:
        print(
            f"Docker smoke failed ({type(error).__name__}); check local service status.",
            file=sys.stderr,
        )
        raise SystemExit(1) from None
