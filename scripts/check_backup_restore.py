"""Restore the existing backup in a new network-isolated, memory-backed PG container.

Never connects to or changes the development database or its persistent volume.
Only the uniquely created disposable container is stopped/removed, without -v.
"""

import hashlib
import json
import subprocess
import time
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
IMAGE = (
    "pgvector/pgvector:0.8.2-pg17@sha256:"
    "feb68f4f15446397d8cac7f4fe48fe4586de83160d1fc48b46283312d1a33966"
)
BACKUP = ROOT / "artifacts/presentation-backup/postgres-20261202.dump"
EXPECTED = "2fa454904b81b9ec761d2bd54a55af30febfc9aaef8b0b074e0799f8f087b73f"
TABLES = (
    "documents",
    "sections",
    "section_references",
    "reference_diagnostics",
    "embedding_profiles",
    "section_embeddings",
    "embedding_chunks",
)


def command(*args, **kw):
    return subprocess.run(
        list(args), check=True, capture_output=True, text=True, timeout=60, **kw
    ).stdout


def main():
    if hashlib.sha256(BACKUP.read_bytes()).hexdigest() != EXPECTED:
        raise ValueError("Existing backup checksum mismatch")
    baseline = json.loads((ROOT / "artifacts/final-mvp-before.json").read_text())
    name = "claimveritas-restore-check-" + uuid4().hex[:12]
    created = False
    try:
        command(
            "docker",
            "run",
            "-d",
            "--pull",
            "never",
            "--name",
            name,
            "--network",
            "none",
            "--tmpfs",
            "/var/lib/postgresql/data",
            "-e",
            "POSTGRES_PASSWORD=isolated-restore-only",
            IMAGE,
        )
        created = True
        for _ in range(60):
            ready = subprocess.run(
                ["docker", "exec", name, "pg_isready", "-U", "postgres"], capture_output=True
            )
            if ready.returncode == 0:
                break
            time.sleep(0.5)
        else:
            raise ValueError("Isolated PostgreSQL did not become ready")
        command("docker", "cp", str(BACKUP), name + ":/tmp/source.dump")
        command(
            "docker",
            "exec",
            name,
            "pg_restore",
            "--exit-on-error",
            "--no-owner",
            "--no-privileges",
            "-U",
            "postgres",
            "-d",
            "postgres",
            "/tmp/source.dump",
        )
        rows = {}
        for table in (*TABLES, "runs", "atomic_results", "evidence_spans", "review_decisions"):
            query = (
                "SELECT count(*)::text || ':' || encode(sha256(convert_to("
                "string_agg(h,E'\\n' ORDER BY h),'UTF8')),'hex') FROM ("
                "SELECT encode(sha256(convert_to(row_to_json(t)::text,'UTF8')),'hex') h "
                f"FROM {table} t) hashes"
            )
            count, hash_value = (
                command(
                    "docker",
                    "exec",
                    name,
                    "psql",
                    "-U",
                    "postgres",
                    "-d",
                    "postgres",
                    "-Atc",
                    query,
                )
                .strip()
                .split(":")
            )
            expected = hashlib.sha256("\n".join(baseline["rows"][table]).encode()).hexdigest()
            if hash_value != expected or int(count) != len(baseline["rows"][table]):
                raise ValueError("Restored frozen table mismatch")
            rows[table] = int(count)
        for table in ("runs", "atomic_results", "evidence_spans", "review_decisions"):
            rows[table] = int(
                command(
                    "docker",
                    "exec",
                    name,
                    "psql",
                    "-U",
                    "postgres",
                    "-d",
                    "postgres",
                    "-Atc",
                    f"SELECT count(*) FROM {table}",
                ).strip()
            )
        migration = command(
            "docker",
            "exec",
            name,
            "psql",
            "-U",
            "postgres",
            "-d",
            "postgres",
            "-Atc",
            "SELECT version_num FROM alembic_version",
        ).strip()
        result = dict(
            backup_sha256=EXPECTED,
            restored=True,
            isolated_network="none",
            memory_backed=True,
            frozen_tables_match=True,
            historical_rows_match=True,
            migration=migration,
            rows=rows,
            development_database_modified=False,
        )
        (ROOT / "artifacts/final-mvp-backup-restore.json").write_text(json.dumps(result, indent=2))
        print(json.dumps(result))
    finally:
        if created:
            command("docker", "stop", name)
            command("docker", "rm", name)


if __name__ == "__main__":
    main()
