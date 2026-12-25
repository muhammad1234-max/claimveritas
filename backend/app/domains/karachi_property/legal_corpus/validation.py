"""Structural checks and usage rules. Passing them does not mean the law is legally correct."""

import re
from collections import Counter

from .extraction import sensitive_fields
from .normalization import fingerprint
from .provenance import Corpus
from .schemas import AiUse, TextStatus
from .sources import read_json

PERSONAL = {
    "cnic": re.compile(r"\b\d{5}-\d{7}-\d\b"),
    "phone": re.compile(r"(?<!\w)(?:\+92|0092|0)3\d{2}[- ]?\d{7}(?!\w)"),
    "email": re.compile(r"\b[\w.+-]+@(?!example\.)[\w-]+\.[a-z]{2,}\b", re.I),
}
STRICTEST = [
    AiUse.EXACT_QUOTATION,
    AiUse.QUALIFIED_RETRIEVAL,
    AiUse.HISTORICAL_ONLY,
    AiUse.REFERENCE_ONLY,
    AiUse.QUARANTINED,
    AiUse.EXCLUDED,
]


def personal_data(text: str) -> list[str]:
    return sorted(name for name, rule in PERSONAL.items() if rule.search(text))


def ai_use(corpus: Corpus, provision, status: TextStatus) -> AiUse:
    """The strictest limit wins. Good text never lifts a limit that comes from the law's status."""
    instrument = corpus.instruments[provision.instrument_id]
    source = corpus.sources[provision.document_id]
    unsafe = {TextStatus.UNREADABLE, TextStatus.REQUIRES_REVIEW}
    if status in unsafe or "COLUMNS_MIXED" in provision.flags:
        # Measured on typed passages, weak scans lost words such as "not" and "may".
        text_limit = AiUse.QUARANTINED
    elif status in {TextStatus.NATIVE_TEXT, TextStatus.VISUALLY_VERIFIED}:
        text_limit = AiUse.EXACT_QUOTATION
    else:
        text_limit = AiUse.QUALIFIED_RETRIEVAL
    if "EDITOR_NOTE_INSIDE" in provision.flags and text_limit == AiUse.EXACT_QUOTATION:
        text_limit = AiUse.QUALIFIED_RETRIEVAL  # A quotation could mix a note with the law.
    if source.authority_class == "SECONDARY":
        text_limit = AiUse.REFERENCE_ONLY
    own = instrument.ai_use
    if own == AiUse.QUALIFIED_RETRIEVAL:
        # The words may be quoted exactly. The status warning travels with every answer.
        own = AiUse.EXACT_QUOTATION
    return max(text_limit, own, key=STRICTEST.index)


def check(corpus: Corpus, *, files: bool = True) -> dict:
    problems, seen = [], {}
    hashes = Counter()
    for document_id, rows in corpus.by_document.items():
        entry = corpus.manifest.get(document_id)
        if not entry or not entry.get("file"):
            problems.append(f"{document_id}: provisions without a stored document")
            continue
        if files and not corpus.file_ok(document_id):
            problems.append(f"{document_id}: the stored file is missing or changed")
            continue
        text, total = corpus.text(document_id), len(corpus.pages(document_id))
        for item in rows:
            if item.id in seen:
                problems.append(f"{item.id}: used twice")
            seen[item.id] = item
            if item.document_sha256 != entry["sha256"]:
                problems.append(f"{item.id}: built from another version of the file")
            if fingerprint(text[item.start : item.end]) != item.text_sha256:
                problems.append(f"{item.id}: the text does not match its fingerprint")
            if item.end_page > total or corpus.page_at(document_id, item.start) != item.pdf_page:
                problems.append(f"{item.id}: wrong page")
            hashes[item.kind] += 1
        ids = {item.id for item in rows}
        for item in rows:
            if item.parent_id and item.parent_id not in ids:
                problems.append(f"{item.id}: the parent is missing")
            if item.heading and personal_data(item.heading):
                problems.append(f"{item.id}: personal data in the public index")
    return {"problems": problems, "provisions": len(seen), "kinds": dict(sorted(hashes.items()))}


def distance(expected, found) -> int:
    """Fewest edits to turn a part of `found` into `expected`. Text around that part is free."""
    row = [0] * (len(found) + 1)
    for i, wanted in enumerate(expected, 1):
        previous, row[0] = row[0], i
        for j, seen in enumerate(found, 1):
            previous, row[j] = (
                row[j],
                previous if wanted == seen else 1 + min(previous, row[j], row[j - 1]),
            )
    return min(row)


def ocr_accuracy(corpus: Corpus, labels: list[dict]) -> list[dict]:
    """Compare OCR text with passages that were typed from the page image."""
    rows = []
    for label in labels:
        entry = corpus.manifest[label["document_id"]]
        path = corpus.raw / "ocr" / entry["file"].rsplit(".", 1)[0] / f"{label['page']:04}.json"
        found, expected = read_json(path)["text"].split(), label["text"].split()
        characters = " ".join(expected)
        lost = Counter(x.lower() for x in sensitive_fields(characters))
        total = sum(lost.values())
        lost -= Counter(x.lower() for x in sensitive_fields(" ".join(found)))
        rows.append(
            {
                "document_id": label["document_id"],
                "page": label["page"],
                "condition": label["condition"],
                "words": len(expected),
                "word_errors": distance(expected, found),
                "characters": len(characters),
                "character_errors": distance(characters, " ".join(found)),
                "sensitive_fields": total,
                "sensitive_fields_lost": sorted(lost.elements()),
            }
        )
    return rows
