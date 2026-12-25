"""Make and check exact citations.

A citation that passes proves that the words are in the stored official file at that place. It
does not prove that the law is still in force, or that a conclusion drawn from it is right.
"""

from pydantic import ValidationError

from .normalization import fingerprint
from .provenance import Corpus, page_url
from .schemas import Citation, TextStatus
from .sources import CorpusError

NAMES = {
    "SECTION": "Section",
    "ARTICLE": "Article",
    "RULE": "Rule",
    "REGULATION": "Regulation",
    "PARAGRAPH": "paragraph",
    "SUBSECTION": "subsection",
    "CLAUSE": "clause",
    "ORDER": "Order",
    "SCHEDULE": "",
    "SCHEDULE_ITEM": "entry",
    "PAGE": "",
}
SCANNED = {"ocr", "embedded_ocr", "unread", "needs_ocr"}


def text_status(corpus: Corpus, provision) -> TextStatus:
    audit = corpus.verified.get(provision.id)
    if audit and audit["text_sha256"] == provision.text_sha256:
        return TextStatus(audit["status"])
    return provision.text_status


def locate(body: str, words: list[str]) -> tuple[int, int] | None:
    """Find words in order. Line breaks are page layout, so any space matches any other."""
    start = body.find(words[0])
    while start >= 0:
        position = start + len(words[0])
        for word in words[1:]:
            following = position
            while following < len(body) and body[following].isspace():
                following += 1
            if following == position or not body.startswith(word, following):
                break
            position = following + len(word)
        else:
            return start, position
        start = body.find(words[0], start + 1)
    return None


def cite(corpus: Corpus, provision_id: str, quote: str) -> Citation:
    """Build a citation for words that occur in one provision. Paraphrases are refused."""
    provision = corpus.provisions.get(provision_id)
    if provision is None:
        raise CorpusError(f"There is no provision {provision_id}")
    if len(quote.strip()) < 3:
        raise CorpusError("The quotation is too short to identify")
    body = corpus.original(provision_id)
    span = locate(body, quote.split())
    if span is None:
        raise CorpusError("The quotation is not in that provision")
    start = provision.start + span[0]
    return Citation(
        provision_id=provision_id,
        document_id=provision.document_id,
        document_sha256=provision.document_sha256,
        start=start,
        end=provision.start + span[1],
        pdf_page=corpus.page_at(provision.document_id, start),
        quote_sha256=fingerprint(body[span[0] : span[1]]),
        text_status=text_status(corpus, provision),
    )


def verify(corpus: Corpus, value: dict | Citation, *, check_file: bool = True) -> dict:
    """Run the ten checks and report every one. Nothing is corrected on the way."""
    checks = dict.fromkeys(
        (
            "document_exists",
            "fingerprint_matches",
            "version_exists",
            "provision_exists",
            "hierarchy_is_valid",
            "quote_at_offsets",
            "quote_on_recorded_page",
            "quote_not_modified",
            "metadata_belongs_to_document",
            "text_quality_is_labelled",
        ),
        False,
    )
    result = {"valid": False, "checks": checks}
    try:
        item = value if isinstance(value, Citation) else Citation.model_validate(value)
    except ValidationError as error:
        return result | {
            "error": f"The citation record is not valid ({error.error_count()} errors)"
        }
    source = corpus.sources.get(item.document_id)
    entry = corpus.manifest.get(item.document_id, {})
    checks["document_exists"] = bool(source and entry.get("file"))
    if not checks["document_exists"]:
        return result
    checks["version_exists"] = entry["sha256"] == item.document_sha256
    checks["fingerprint_matches"] = checks["version_exists"] and (
        not check_file or corpus.file_ok(item.document_id)
    )
    provision = corpus.provisions.get(item.provision_id)
    checks["provision_exists"] = provision is not None
    if provision is None or not checks["version_exists"]:
        return result
    checks["metadata_belongs_to_document"] = (
        provision.document_id == item.document_id
        and provision.document_sha256 == item.document_sha256
        and source.instrument_id == provision.instrument_id
        and entry["url"] == source.url
    )
    checks["hierarchy_is_valid"] = valid_hierarchy(corpus, provision)
    text = corpus.text(item.document_id)
    quote = text[item.start : item.end]
    checks["quote_at_offsets"] = bool(quote) and (
        provision.start <= item.start < item.end <= provision.end
    )
    checks["quote_not_modified"] = (
        fingerprint(quote) == item.quote_sha256
        and fingerprint(text[provision.start : provision.end]) == provision.text_sha256
    )
    checks["quote_on_recorded_page"] = corpus.page_at(item.document_id, item.start) == item.pdf_page
    checks["text_quality_is_labelled"] = item.text_status == text_status(
        corpus, provision
    ) and not (
        item.text_status == TextStatus.NATIVE_TEXT
        and corpus.pages(item.document_id)[item.pdf_page - 1]["method"] in SCANNED
    )
    return result | {"valid": all(checks.values())}


def valid_hierarchy(corpus: Corpus, provision) -> bool:
    seen = set()
    while provision.parent_id:
        if provision.id in seen:
            return False
        seen.add(provision.id)
        parent = corpus.provisions.get(provision.parent_id)
        if parent is None or parent.document_id != provision.document_id:
            return False
        # Decimal regulations follow their parent on the page instead of sitting inside it.
        inside = parent.start <= provision.start and provision.end <= parent.end
        if not inside and provision.kind != "REGULATION":
            return False
        provision = parent
    return True


def format_citation(corpus: Corpus, item: Citation) -> dict:
    provision = corpus.provisions[item.provision_id]
    instrument = corpus.instruments[provision.instrument_id]
    source = corpus.sources[item.document_id]
    chain = [provision]
    while chain[-1].parent_id and provision.kind != "REGULATION":
        chain.append(corpus.provisions[chain[-1].parent_id])
    parts = []
    for unit in reversed(chain):
        number = unit.heading if unit.kind == "SCHEDULE" else unit.number.removeprefix("r")
        if unit.kind in {"SUBSECTION", "CLAUSE"}:
            number = f"({number})"
        if unit.kind != "PAGE":
            parts.append(f"{NAMES[unit.kind]} {number}".strip())
    pages = corpus.pages(item.document_id)
    printed = pages[item.pdf_page - 1].get("printed_page")
    if pages[0].get("paged", True):
        parts += [f"printed page {printed}"] if printed else []
        parts.append(f"PDF page {item.pdf_page}")
    title = instrument.title
    if instrument.year and str(instrument.year) not in title and instrument.role != "JUDGMENT":
        title += f" ({instrument.year})"
    warnings = []
    if item.text_status in {TextStatus.OCR_UNVERIFIED, TextStatus.REQUIRES_REVIEW}:
        warnings.append("This text was read from a scan by software and nobody has checked it.")
    if source.authority_class == "SECONDARY":
        warnings.append("This copy is not from an official source.")
    return {
        "label": ", ".join([title, *parts]),
        "quote": corpus.text(item.document_id)[item.start : item.end],
        "url": page_url(source, item.pdf_page, corpus.manifest[item.document_id]["kind"]),
        "authority": instrument.authority,
        "jurisdiction": instrument.territory,
        "number": instrument.number,
        "version_status": instrument.version_status.value,
        "applicability": corpus.applicability(instrument.id),
        "text_status": item.text_status.value,
        "image_region": corpus.region(provision),
        "warnings": warnings,
        "limit": "The quotation is authentic. Whether it applies to a case is a separate question.",
    }
