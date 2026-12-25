"""Validate the versioned dataset files and import them as an immutable snapshot.

- The same version with the same content is a no-op.
- The same version with different content is refused.
- A new version is stored beside the old one, with a list of what changed.
- Invalid rules and roads are quarantined, and a dataset with quarantined records is not
  activated unless the caller allows it, because a missing rule would look like a source gap.
- Blocking findings from the validation engine stop activation in the same way. Known conflicts
  in the source are warnings, so they do not.
"""

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pydantic import ValidationError
from sqlalchemy import text

from app.domains.karachi_property.zoning.records import (
    Acquisition,
    Authority,
    Dataset,
    Document,
    Instrument,
    InstrumentVersion,
    Notice,
    Page,
    Road,
    Rule,
)
from app.domains.karachi_property.zoning.validation import validate

FILES = ("sources.json", "rules.json", "roads.json")
SOURCE_TABLES = {
    "authorities": (Authority, "regulatory_authorities"),
    "instruments": (Instrument, "legal_instruments"),
    "instrument_versions": (InstrumentVersion, "instrument_versions"),
    "documents": (Document, "regulatory_documents"),
    "pages": (Page, "regulatory_pages"),
    "notices": (Notice, "regulatory_notices"),
    "acquisitions": (Acquisition, "regulatory_acquisitions"),
}
SETBACKS = ("front_setback", "side_setback", "rear_setback", "arcade")
JSON_COLUMNS = {"conditions", "exceptions", "known_conflicts", "manifest", "changes"}


class DatasetError(ValueError):
    """The dataset as a whole cannot be trusted."""


@dataclass(frozen=True)
class Quarantined:
    record_type: str
    position: int
    record_id: str | None
    reasons: list[str]


@dataclass(frozen=True)
class LoadedDataset:
    dataset: Dataset
    manifest: dict[str, Any]
    content_sha256: str
    quarantined: list[Quarantined] = field(default_factory=list)


def _digest(value) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode()).hexdigest()


def _reasons(error: ValidationError) -> list[str]:
    return [
        f"{'.'.join(map(str, item['loc'])) or 'record'}: {item['msg']}" for item in error.errors()
    ]


def _records(kind, model, rows, check, quarantined):
    accepted = {}
    for position, row in enumerate(rows):
        record_id = row.get("id") if isinstance(row, dict) else None
        try:
            record = model.model_validate(row)
            reasons = check(record)
            if record.id in accepted:
                reasons.append(f"id: duplicate of an earlier {kind}")
        except ValidationError as error:
            record, reasons = None, _reasons(error)
        if reasons:
            quarantined.append(
                Quarantined(
                    kind, position, record_id if isinstance(record_id, str) else None, reasons
                )
            )
        else:
            accepted[record.id] = record
    return accepted


def load_dataset(directory: Path) -> LoadedDataset:
    """Read, hash-check and validate the four dataset files. No database needed."""
    try:
        manifest = json.loads((directory / "dataset_manifest.json").read_text(encoding="utf-8"))
        raw = {name: (directory / name).read_bytes() for name in FILES}
    except (OSError, json.JSONDecodeError) as error:
        raise DatasetError(f"Cannot read the zoning dataset: {type(error).__name__}") from error
    for name, content in raw.items():
        # Hash the text with LF endings, so a Windows checkout still matches.
        actual = hashlib.sha256(content.replace(b"\r\n", b"\n")).hexdigest()
        if manifest.get("files", {}).get(name) != actual:
            raise DatasetError(f"{name} does not match the manifest hash")
    sources, rules, roads = (json.loads(raw[name]) for name in FILES)
    try:
        parsed = {
            name: tuple(model.model_validate(row) for row in sources[name])
            for name, (model, _table) in SOURCE_TABLES.items()
        }
    except (ValidationError, KeyError) as error:
        raise DatasetError("sources.json contains an invalid record") from error

    pages = {(page.document_id, page.pdf_page): page for page in parsed["pages"]}
    page_counts = {document.id: document.page_count for document in parsed["documents"]}
    if any(number > page_counts.get(document, 0) for document, number in pages):
        raise DatasetError("sources.json lists a page outside its document")
    versions = {version.id for version in parsed["instrument_versions"]}
    authorities = {authority.id for authority in parsed["authorities"]}

    def cited(record, notes=()):
        wanted = {(record.document_id, record.pdf_page)} | {
            (note.document_id or record.document_id, note.pdf_page) for note in notes
        }
        return [
            f"pdf_page: page {number} of {document} is not a verified page"
            for document, number in sorted(wanted - pages.keys())
        ]

    def check_rule(rule):
        reasons = cited(rule, (*rule.conditions, *rule.exceptions))
        if rule.instrument_version_id not in versions:
            reasons.append("instrument_version_id: unknown version")
        if rule.superseded_by and rule.superseded_by not in versions:
            reasons.append("superseded_by: unknown version")
        if rule.authority_id not in authorities:
            reasons.append("authority_id: unknown authority")
        return reasons

    quarantined: list[Quarantined] = []
    good_rules = _records("rule", Rule, rules, check_rule, quarantined)

    def check_road(road):
        reasons = cited(road)
        if road.rule_id not in good_rules:
            reasons.append("rule_id: unknown or quarantined rule")
        return reasons

    good_roads = _records("road", Road, roads, check_road, quarantined)
    dangling = {a.basis_rule_id for a in parsed["authorities"] if a.basis_rule_id} - set(good_rules)
    if dangling:
        raise DatasetError("An authority notice cites a rule that is missing or quarantined")
    return LoadedDataset(
        dataset=Dataset(
            version=manifest["dataset_version"],
            date_checked=manifest["date_checked"],
            rules=tuple(good_rules.values()),
            roads=tuple(good_roads.values()),
            **parsed,
        ),
        manifest=manifest,
        content_sha256=_digest({name: manifest["files"][name] for name in FILES}),
        quarantined=quarantined,
    )


def _row(record, **extra):
    row = record.model_dump()
    for name in SETBACKS:
        if name in row:
            value = row.pop(name) or {}
            row[f"{name}_ft"] = value.get("feet")
            row[f"{name}_m_printed"] = value.get("metres_printed")
            row[f"{name}_note"] = value.get("note")
    dumped = record.model_dump(mode="json")
    for name in JSON_COLUMNS & set(row):
        row[name] = json.dumps(dumped[name], ensure_ascii=False)
    for name, value in row.items():
        if isinstance(value, tuple):
            row[name] = list(value)
    return row | extra


def _insert(connection, table, rows):
    if not rows:
        return
    columns = list(rows[0])
    values = ",".join(
        f"CAST(:{name} AS jsonb)" if name in JSON_COLUMNS else f":{name}" for name in columns
    )
    connection.execute(text(f"INSERT INTO {table} ({','.join(columns)}) VALUES ({values})"), rows)


def _hashes(records):
    # Fields added to the format later are left out until a record uses them, so an untouched
    # record is not reported as changed.
    return {
        record.id: _digest(record.model_dump(mode="json", exclude_unset=True)) for record in records
    }


def _changes(connection, loaded, hashes):
    """Compare with the active snapshot, so a changed source is visible."""
    active = connection.execute(
        text("SELECT version FROM zoning_datasets WHERE domain=:d AND active"),
        {"d": loaded.manifest["domain"]},
    ).scalar_one_or_none()
    changes: dict[str, Any] = {"previous_version": active}
    for table in ("zoning_rules", "zoning_roads"):
        old = {
            row.id: row.content_sha256
            for row in connection.execute(
                text(f"SELECT id,content_sha256 FROM {table} WHERE dataset_version=:v"),
                {"v": active},
            )
        }
        new = hashes[table]
        changes[table] = {
            "added": sorted(new.keys() - old.keys()),
            "removed": sorted(old.keys() - new.keys()),
            "changed": sorted(key for key in new.keys() & old.keys() if new[key] != old[key]),
        }
    old_documents = {
        row.id: row.sha256
        for row in connection.execute(
            text("SELECT id,sha256 FROM regulatory_documents WHERE dataset_version=:v"),
            {"v": active},
        )
    }
    changes["documents_changed"] = sorted(
        document.id
        for document in loaded.dataset.documents
        if old_documents.get(document.id, document.sha256) != document.sha256
    )
    return changes


def import_dataset(engine, loaded: LoadedDataset, *, allow_quarantine: bool = False) -> dict:
    """Store one snapshot in a single transaction and make it the active one."""
    dataset, version = loaded.dataset, loaded.dataset.version
    blocking = [f.id for f in validate(loaded) if f.severity == "BLOCKING"]
    activate = allow_quarantine or not blocking
    summary = {
        "version": version,
        "rules": len(dataset.rules),
        "roads": len(dataset.roads),
        "quarantined": len(loaded.quarantined),
        "blocking": blocking,
    }
    with engine.begin() as connection:
        connection.execute(text("SELECT pg_advisory_xact_lock(hashtext('zoning_datasets'))"))
        existing = connection.execute(
            text("SELECT content_sha256,active FROM zoning_datasets WHERE version=:v"),
            {"v": version},
        ).one_or_none()
        if existing is not None:
            if existing.content_sha256 != loaded.content_sha256:
                raise DatasetError(
                    f"Version {version} is already imported with different content. "
                    "Give the changed dataset a new version."
                )
            if activate and not existing.active:
                _activate(connection, loaded.manifest["domain"], version)
            return summary | {"status": "unchanged", "active": activate or existing.active}
        hashes = {
            "zoning_rules": _hashes(dataset.rules),
            "zoning_roads": _hashes(dataset.roads),
        }
        changes = _changes(connection, loaded, hashes)
        _insert(
            connection,
            "zoning_datasets",
            [
                dict(
                    version=version,
                    domain=loaded.manifest["domain"],
                    content_sha256=loaded.content_sha256,
                    manifest=json.dumps(loaded.manifest),
                    changes=json.dumps(changes),
                    date_checked=dataset.date_checked,
                )
            ],
        )
        for name, (_model, table) in SOURCE_TABLES.items():
            _insert(
                connection,
                table,
                [_row(record, dataset_version=version) for record in getattr(dataset, name)],
            )
        for table, records in (("zoning_rules", dataset.rules), ("zoning_roads", dataset.roads)):
            _insert(
                connection,
                table,
                [
                    _row(record, dataset_version=version, content_sha256=hashes[table][record.id])
                    for record in records
                ],
            )
        _insert(
            connection,
            "zoning_quarantine",
            [dict(vars(item), dataset_version=version) for item in loaded.quarantined],
        )
        if activate:
            _activate(connection, loaded.manifest["domain"], version)
    return summary | {"status": "imported", "active": activate, "changes": changes}


def _activate(connection, domain, version):
    for value, clause in ((False, "active"), (True, "version=:v")):
        connection.execute(
            text(f"UPDATE zoning_datasets SET active=:a WHERE domain=:d AND {clause}"),
            {"a": value, "d": domain, "v": version},
        )
