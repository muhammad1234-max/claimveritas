"""Count what the corpus holds, for each legal domain. The denominator is our own inventory.

No share of "all Karachi property law" is given, because no complete official list exists.
"""

import statistics
from collections import Counter

from .citations import text_status
from .extraction import sensitive_fields
from .provenance import Corpus
from .schemas import DOMAINS, TERRITORIES
from .sources import read_json

SUPPORTED = {"FULLY_SUPPORTED_BY_AVAILABLE_CORPUS"}
PARTIAL = {"PARTIALLY_SUPPORTED", "REQUIRES_CLARIFICATION"}


def tally(corpus: Corpus, instrument_ids: set[str], edges, questions) -> dict:
    items = [corpus.instruments[i] for i in sorted(instrument_ids)]
    held = {
        s.instrument_id
        for s in corpus.sources.values()
        if corpus.manifest.get(s.id, {}).get("file")
    }
    documents = [s for s in corpus.sources if corpus.sources[s].instrument_id in instrument_ids]
    documents = [d for d in documents if corpus.manifest.get(d, {}).get("file")]
    methods, kinds, status = Counter(), Counter(), Counter()
    for document in documents:
        methods.update(p["method"] for p in corpus.pages(document))
        for p in corpus.by_document.get(document, []):
            kinds[p.kind] += 1
            status[text_status(corpus, p).value] += 1

    def pair(*roles):
        ids = [i.id for i in items if i.role in roles]
        return {"identified": len(ids), "acquired": sum(i in held for i in ids)}

    links = Counter(e["resolution"] for e in edges if e["source_instrument"] in instrument_ids)
    return {
        "principal": pair("PRINCIPAL"),
        "amendments": pair("AMENDING"),
        "rules_and_notifications": pair("SUBORDINATE"),
        "guidance": pair("GUIDANCE"),
        "judgments": pair("JUDGMENT"),
        "documents": len(documents),
        "pages": sum(methods.values()),
        "pages_by_method": dict(sorted(methods.items())),
        "provisions": sum(kinds.values()),
        "provisions_by_kind": dict(sorted(kinds.items())),
        "text_status": dict(sorted(status.items())),
        "visually_verified": status["VISUALLY_VERIFIED"],
        "references": dict(sorted(links.items())),
        "applicability": dict(sorted(Counter(corpus.applicability(i.id) for i in items).items())),
        "questions": dict(sorted(Counter(q["coverage"] for q in questions).items())),
    }


def report(corpus: Corpus, edges: list[dict]) -> dict:
    questions = read_json(corpus.data / "coverage" / "question_bank.json", {"questions": []})[
        "questions"
    ]
    rows = {}
    for code, name in DOMAINS.items():
        ids = {i.id for i in corpus.instruments.values() if code in i.domains}
        mine = [q for q in questions if code in q["domains"]]
        rows[code] = {"name": name} | tally(corpus, ids, edges, mine)
    return {
        "denominator": "The instrument registry and question bank in this folder",
        "total": tally(corpus, set(corpus.instruments), edges, questions),
        "domains": rows,
    }


def jurisdiction_matrix(corpus: Corpus) -> dict:
    return {
        code: {
            "meaning": meaning,
            "instruments": sorted(i.id for i in corpus.instruments.values() if i.territory == code),
        }
        for code, meaning in TERRITORIES.items()
    }


def extraction_quality(corpus: Corpus) -> list[dict]:
    """How each document was read. Confidence is what the OCR engine reported, not accuracy."""
    rows = []
    for document_id in sorted(corpus.by_document):
        pages = corpus.pages(document_id)
        report = read_json(corpus.data / "provisions" / f"{document_id}.json")["report"]
        scanned = [p for p in pages if p["method"] == "ocr"]
        scores = [p["confidence"] for p in scanned if p.get("confidence")]
        known = [p["known_words"] for p in pages if p.get("known_words") is not None]
        poor = [
            p["page"]
            for p in pages
            if p["method"] == "unread"
            or (p["method"] == "ocr" and (p.get("confidence") or 0) < 0.95)
            or (p.get("known_words") is not None and p["known_words"] < 0.75)
        ]
        rows.append(
            {
                "document_id": document_id,
                "pages": len(pages),
                "methods": dict(sorted(Counter(p["method"] for p in pages).items())),
                "ocr_confidence": round(statistics.mean(scores), 3) if scores else None,
                "low_confidence_boxes": sum(p.get("low_confidence", 0) for p in scanned),
                "sensitive_fields_in_ocr": sum(len(sensitive_fields(p["text"])) for p in scanned),
                "known_word_share": round(statistics.mean(known), 3) if known else None,
                "pages_to_review": poor,
                "structure": report["structure"],
                "missing_numbers": report["missing_numbers"][:60],
            }
        )
    return rows


def refresh_every(instrument) -> str:
    """How often a person should look again. Nothing runs by itself."""
    if instrument.role == "JUDGMENT":
        return "ONCE_A_YEAR"
    if instrument.role == "AMENDING":
        return "ONLY_IF_THE_LINK_CHANGES"
    if instrument.priority == 0 or "L" in instrument.domains:
        return "MONTHLY"
    return "EVERY_THREE_MONTHS"


def freshness(corpus: Corpus) -> list[dict]:
    rows = []
    for source in sorted(corpus.sources.values(), key=lambda s: s.id):
        entry = corpus.manifest.get(source.id, {})
        record = corpus.records.get(source.instrument_id, {})
        rows.append(
            {
                "document_id": source.id,
                "acquisition_status": "HELD" if entry.get("file") else "NOT_HELD",
                "last_successful_check": entry.get("checked_at") if entry.get("file") else None,
                "sha256": entry.get("sha256"),
                "last_modified": entry.get("last_modified"),
                "error": entry.get("error"),
                "depends_on_amendments": [
                    a["instrument_id"] for a in record.get("amending_instruments", [])
                ],
                "refresh": refresh_every(corpus.instruments[source.instrument_id]),
            }
        )
    return rows
