"""Were the sealed files, the frozen search and the corpus the same before and after?"""

import subprocess
from collections import Counter
from datetime import UTC, datetime

from . import files

CONTAINER = "claimveritas-db-1"
READ_ONLY = 'PGOPTIONS="-c default_transaction_read_only=on"'


def originals() -> dict[str, str]:
    """The hash of every original file outside the frozen copy of the search."""
    found = {}
    for part in ("blind", "private", "results"):
        for path in sorted((files.WORKSPACE / part).rglob("*")):
            if path.is_file():
                found[path.relative_to(files.WORKSPACE).as_posix()] = files.sha256(path)
    return found


def psql(statement: str):
    """The local corpus database in a session that cannot write, without any `.env` file.

    `docker exec` can only reach the container on this computer, so no hosted database is possible.
    """
    command = (
        f'{READ_ONLY} psql -U "$POSTGRES_USER" -d claimveritas_karachi -v ON_ERROR_STOP=1 -qAt'
    )
    return subprocess.Popen(["docker", "exec", "-i", CONTAINER, "sh", "-c", f'{command} -c "$1"',
                             "sh", statement], stdout=subprocess.PIPE)  # fmt: skip


def table_state(table: str) -> dict:
    import hashlib

    digest, count = hashlib.sha256(), 0
    process = psql(f"COPY (SELECT md5(t::text) FROM {table} t ORDER BY 1) TO STDOUT")
    for line in process.stdout:
        digest.update(line.strip())
        count += 1
    if process.wait():
        raise RuntimeError(f"{table} could not be read")
    return {"rows": count, "sha256": digest.hexdigest()}


def tampered(expected: dict[str, str], actual: dict[str, str]) -> list[str]:
    return sorted(k for k in expected if actual.get(k) != expected[k])


def predictions_ok(rows: list[dict], ids: set[str]) -> dict:
    seen = Counter(r["id"] for r in rows)
    ranks = [r["id"] for r in rows
             if [x["rank"] for x in r["ranked"]] != list(range(1, len(r["ranked"]) + 1))
    ]  # fmt: skip
    return {
        "rows": len(rows), "unique_ids": len(seen), "missing": sorted(ids - seen.keys()),
        "unknown": sorted(seen.keys() - ids), "repeated": [i for i, n in seen.items() if n > 1],
        "ranks_not_1_to_n": ranks,
        "repeated_provision_in_ranking": sum(
            len({x["key"] for x in r["ranked"]}) != len(r["ranked"]) for r in rows),
        "ranked_depths": dict(Counter(len(r["ranked"]) for r in rows)),
    }  # fmt: skip


def report(database: bool = True) -> dict:
    now = originals()
    run = f"results/{files.RUN}/"
    listed = files.load(files.RESULTS / "artifact_checksums.json")
    expected: dict[str, tuple[str, str]] = {
        run + k: (v, "artifact_checksums.json") for k, v in listed.items()
    }
    conversion = files.load(files.RESULTS / "conversion.json")
    for part in conversion["originals"].values():
        expected[f"private/originals/{part['file']}"] = (part["sha256"], "conversion.json")
    expected["blind/Karachi_Blind_150.jsonl"] = (conversion["blind_sha256"], "conversion.json")
    expected["private/ClaimVeritas_Phase2C_Key_150.jsonl"] = (
        conversion["key_sha256"],
        "conversion.json",
    )
    mapping = files.load(files.PRIVATE / files.RUN / "mapping_manifest.json")
    for name, digest in mapping["files"].items():
        expected[f"private/{files.RUN}/{name}"] = (digest, "mapping_manifest.json")
    seal = files.load(files.RESULTS / "protocol_seal.json")
    manifest = files.load(files.RESULTS / "prediction_manifest.json")
    older = files.load(files.RESULTS / "baseline_2a/prediction_manifest.json")
    independent = {
        run + "predictions.jsonl": manifest["predictions_sha256"],
        run + "retrieval_traces.jsonl": manifest["traces_sha256"],
        run + "baseline_2a/predictions.jsonl": older["predictions_sha256"],
        run + "baseline_2a/retrieval_traces.jsonl": older["traces_sha256"],
        run + "evaluation_protocol.json": seal["sha256"],
        run + "freeze_manifest.json": manifest["freeze_manifest_sha256"],
        f"private/{files.RUN}/mapping_manifest.json": manifest["ticket"]["mapping_manifest_sha256"],
    }
    ids = {r["id"] for r in files.lines(files.BLIND)}
    frozen = files.load(files.RESULTS / "freeze_manifest.json")["frozen"]
    actual = {n: files.sha256(files.SNAPSHOT / n) if (files.SNAPSHOT / n).exists() else None
              for n in frozen["files"]}  # fmt: skip
    out = {
        "checked_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "files": len(now),
        "differences_from_manifests": tampered({k: v[0] for k, v in expected.items()}, now),
        "differences_from_earlier_seals": tampered(independent, now),
        "files_with_a_seal_made_before_scoring": sorted(
            {*independent, *(k for k, v in expected.items() if v[1] != "artifact_checksums.json")}),
        "files_hashed_only_after_scoring": sorted(
            k for k, v in expected.items() if v[1] == "artifact_checksums.json"
            and k not in independent),
        "files_without_any_original_hash": sorted(set(now) - set(expected) - set(independent)),
        "blind_file_used_by_both_runs": manifest["ticket"]["blind_sha256"]
        == older["ticket"]["blind_sha256"] == now["blind/Karachi_Blind_150.jsonl"],
        "predictions": predictions_ok(files.lines(files.RESULTS / "predictions.jsonl"), ids),
        "baseline_predictions": predictions_ok(
            files.lines(files.RESULTS / "baseline_2a/predictions.jsonl"), ids),
        "frozen_files": len(actual),
        "frozen_files_changed": tampered(frozen["files"], actual),
        "configuration_id": frozen["configuration_id"],
        "hashes": now,
    }  # fmt: skip
    if database:
        state = {t: table_state(t) for t in frozen["database"]["tables"]}
        out["database_tables_changed"] = sorted(
            t for t, v in frozen["database"]["tables"].items() if state[t] != v
        )
        out["database_tables"] = state
    return out
