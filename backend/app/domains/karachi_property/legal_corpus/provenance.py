"""Load the built corpus and tie each provision back to its file, page and official link."""

import bisect
import re
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path

from .acquisition import load_manifest, sha256, stored_path
from .normalization import join_pages, normalize, running_lines
from .schemas import Instrument, Provision, Source
from .sources import DATA, RAW, CorpusError, load_registry, read_json, rows_of

COLUMNS = tuple(
    name
    for name in Provision.model_fields
    if name not in {"instrument_id", "document_id", "document_sha256"}
)


def pack(document_id, instrument_id, sha, report, provisions) -> dict:
    """Store the repeated fields once. The text itself is never written to the public index."""
    rows = [[p[name] for name in COLUMNS] for p in (x.model_dump(mode="json") for x in provisions)]
    return {
        "document_id": document_id,
        "instrument_id": instrument_id,
        "document_sha256": sha,
        "report": report,
        "columns": list(COLUMNS),
        "provisions": rows,
    }


def unpack(value: dict) -> list[Provision]:
    shared = {k: value[k] for k in ("document_id", "instrument_id", "document_sha256")}
    return [
        Provision(**shared, **dict(zip(value["columns"], row, strict=True)))
        for row in value["provisions"]
    ]


@dataclass
class Corpus:
    data: Path = DATA
    raw: Path = RAW
    _texts: dict = field(default_factory=dict)
    _starts: dict = field(default_factory=dict)

    @cached_property
    def registry(self) -> tuple[dict[str, Instrument], dict[str, Source]]:
        return load_registry(self.data)

    @property
    def instruments(self):
        return self.registry[0]

    @property
    def sources(self):
        return self.registry[1]

    @cached_property
    def manifest(self) -> dict:
        return load_manifest(self.data / "acquisition_manifest.json")

    @cached_property
    def by_document(self) -> dict[str, list[Provision]]:
        files = sorted((self.data / "provisions").glob("*.json"))
        return {path.stem: unpack(read_json(path)) for path in files}

    @cached_property
    def provisions(self) -> dict[str, Provision]:
        return {p.id: p for rows in self.by_document.values() for p in rows}

    @cached_property
    def records(self) -> dict[str, dict]:
        path = self.data / "instruments" / "instrument_records.json"
        return {r["id"]: r for r in rows_of(read_json(path))} if path.exists() else {}

    def applicability(self, instrument_id: str) -> str:
        record = self.records.get(instrument_id)
        instrument = self.instruments[instrument_id]
        return record["current_applicability"] if record else instrument.applicability.value

    @cached_property
    def verified(self) -> dict[str, dict]:
        """Provisions that were compared with the page image, and the result."""
        found = read_json(self.data / "validation" / "visual_audit.json", {"provisions": []})
        return {row["provision_id"]: row for row in found["provisions"]}

    def pages(self, document_id: str) -> list[dict]:
        if document_id not in self._texts:
            path = self.raw / "text" / f"{document_id}.json"
            if not path.exists():
                raise CorpusError(f"The text of {document_id} is not on this computer")
            value = read_json(path)
            if value["sha256"] != self.manifest[document_id]["sha256"]:
                raise CorpusError(f"The text of {document_id} was read from another file version")
            self._texts[document_id] = (value["pages"], join_pages(value["pages"]))
        return self._texts[document_id][0]

    def text(self, document_id: str) -> str:
        self.pages(document_id)
        return self._texts[document_id][1]

    def page_at(self, document_id: str, offset: int) -> int:
        """PDF page of a position. Page starts are remembered, because every citation asks."""
        if document_id not in self._starts:
            text = self.text(document_id)
            self._starts[document_id] = [m.start() for m in re.finditer("\f", text)]
        return bisect.bisect_left(self._starts[document_id], offset) + 1

    def original(self, provision_id: str) -> str:
        item = self.provisions[provision_id]
        return self.text(item.document_id)[item.start : item.end]

    def normalized(self, provision_id: str) -> str:
        item = self.provisions[provision_id]
        return normalize(self.original(provision_id), running_lines(self.pages(item.document_id)))

    def file_ok(self, document_id: str) -> bool:
        entry = self.manifest.get(document_id, {})
        path = stored_path(self.raw, entry) if entry.get("file") else None
        return bool(path and path.exists() and sha256(path.read_bytes()) == entry["sha256"])

    def region(self, provision: Provision) -> list[dict] | None:
        """Boxes on the first page image, for pages that were read by OCR here."""
        entry = self.manifest[provision.document_id]
        path = self.raw / "ocr" / Path(entry["file"]).stem / f"{provision.pdf_page:04}.json"
        page = self.pages(provision.document_id)[provision.pdf_page - 1]
        if page["method"] != "ocr" or not path.exists():
            return None
        body = re.sub(r"\s+", " ", self.original(provision.id))
        lines = read_json(path)["lines"]
        return [line for line in lines if len(line["text"]) > 3 and line["text"] in body] or None


def page_url(source: Source, page: int, kind: str) -> str:
    return f"{source.url}#page={page}" if kind == "pdf" else source.url
