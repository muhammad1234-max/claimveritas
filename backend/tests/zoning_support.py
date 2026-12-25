"""Helpers for zoning tests. The real dataset is used; bad data is made in temp folders."""

import hashlib
import json
from functools import lru_cache
from pathlib import Path

from app.domains.karachi_property.schemas import LookupRequest
from app.domains.karachi_property.zoning.evaluator import evaluate
from app.domains.karachi_property.zoning.importer import FILES, load_dataset

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/karachi/zoning"
HOUSE = "residential_house"


@lru_cache
def dataset():
    return load_dataset(DATA).dataset


def look(investigation="building_limits", **values):
    defaults = {"authority": "sbca", "special_area": "none"}
    request = LookupRequest(investigation=investigation, **(defaults | values))
    return evaluate(request, dataset())


def shown(response, *roles):
    return [
        rule.id.removeprefix("kbtpr-")
        for rule in response.matching_rules
        if not roles or rule.role in roles
    ]


def printed(response, rule_id):
    rule = next(rule for rule in response.matching_rules if rule.id == f"kbtpr-{rule_id}")
    return {value.key: value for value in rule.values}


def write_dataset(directory, change=None, *, version=None):
    """Copy the dataset, apply `change(files)`, and write a manifest with fresh hashes."""
    files = {name: json.loads((DATA / name).read_text(encoding="utf-8")) for name in FILES}
    manifest = json.loads((DATA / "dataset_manifest.json").read_text(encoding="utf-8"))
    if change:
        change(files)
    for name, value in files.items():
        raw = json.dumps(value, ensure_ascii=False).encode()
        (directory / name).write_bytes(raw)
        manifest["files"][name] = hashlib.sha256(raw).hexdigest()
    if version:
        manifest["dataset_version"] = version
    (directory / "dataset_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    return directory
