"""Where the corpus files live, and which websites documents may come from."""

import json
from pathlib import Path
from urllib.parse import urlsplit

from .schemas import Instrument, Source

ROOT = Path(__file__).resolve().parents[5]
DATA = ROOT / "data" / "karachi" / "legal_corpus"
RAW = ROOT / "data" / "raw" / "legal_corpus"

ALLOWED_HOSTS = {
    "pakistancode.gov.pk",
    "www.sindhlaws.gov.pk",
    "sja.gos.pk",
    "www.sbca.gos.pk",
    "kda.gos.pk",
    "www.dhakarachi.org",
    "download1.fbr.gov.pk",
    "cc.gov.pk",
    "caselaw.shc.gov.pk",
    "fccp.gov.pk",
    # Not official. Every document from here is stored as SECONDARY.
    "khalidzafar.com",
}
UNOFFICIAL_HOSTS = {"khalidzafar.com"}


class CorpusError(ValueError):
    """The corpus files cannot be trusted as they stand."""


def check_url(url: str) -> str:
    parts = urlsplit(url)
    if parts.scheme != "https":
        raise CorpusError(f"Only https sources are allowed: {url}")
    if parts.username or parts.password or parts.port:
        raise CorpusError(f"Credentials and ports are not allowed in a source URL: {url}")
    if parts.hostname not in ALLOWED_HOSTS:
        raise CorpusError(f"Host is not on the source allowlist: {parts.hostname}")
    return parts.hostname


def read_json(path: Path, default=None):
    if default is not None and not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value) -> None:
    """Write through a temporary file, so an interrupted run never leaves half a file."""
    write_text(path, json.dumps(value, ensure_ascii=False, indent=1) + "\n")


def _one_line(value) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(text, encoding="utf-8", newline="\n")
    temporary.replace(path)


def write_json_lines_object(path: Path, value: dict) -> None:
    """One provision on each line, so that a change shows up as a small difference in Git."""
    head = {k: v for k, v in value.items() if k != "provisions"}
    rows = ",\n".join(_one_line(row) for row in value["provisions"])
    write_text(path, f'{_one_line(head)[:-1]},"provisions":[\n{rows}\n]}}\n')


def write_json_rows(path: Path, name: str, rows: list[dict]) -> None:
    """Store column names once. Tens of thousands of links stay small and readable."""
    columns = list(rows[0]) if rows else []
    body = ",\n".join(_one_line([row[c] for c in columns]) for row in rows)
    write_text(path, f'{{"columns":{_one_line(columns)},"{name}":[\n{body}\n]}}\n')


def rows_of(value: dict) -> list[dict]:
    name = next(key for key in value if key != "columns")
    return [dict(zip(value["columns"], row, strict=True)) for row in value[name]]


def load_registry(data: Path = DATA) -> tuple[dict[str, Instrument], dict[str, Source]]:
    instruments: dict[str, Instrument] = {}
    for row in read_json(data / "instrument_registry.json")["instruments"]:
        item = Instrument.model_validate(row)
        if item.id in instruments:
            raise CorpusError(f"Duplicate instrument id: {item.id}")
        instruments[item.id] = item
    sources: dict[str, Source] = {}
    for row in read_json(data / "source_registry.json")["documents"]:
        item = Source.model_validate(row)
        host = check_url(item.url)
        if item.id in sources:
            raise CorpusError(f"Duplicate source id: {item.id}")
        if item.instrument_id not in instruments:
            raise CorpusError(f"{item.id} points to an unknown instrument")
        if host in UNOFFICIAL_HOSTS and item.authority_class != "SECONDARY":
            raise CorpusError(f"{item.id} is not from an official site and must be SECONDARY")
        sources[item.id] = item
    for item in instruments.values():
        if item.amends and item.amends not in instruments:
            raise CorpusError(f"{item.id} amends an unknown instrument")
    return instruments, sources
