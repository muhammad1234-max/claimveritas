"""A small made-up law and corpus. None of this text is real legislation."""

import json

from app.domains.karachi_property.legal_corpus import parsing, provenance
from app.domains.karachi_property.legal_corpus.acquisition import sha256
from app.domains.karachi_property.legal_corpus.schemas import Instrument

URL = "https://pakistancode.gov.pk/pdffiles/test.pdf"
FILLER = (
    "The words of this section are long enough to look like the body of a real section of law. "
)

LAW = [
    "THE TEST PREMISES ORDINANCE, 1990\nCONTENTS\n1. Short title.\n2. Definitions.\n"
    "3. Fair rent.\n3-A. Deposit.\n4. Repeal.\n",
    "CHAPTER I\nPRELIMINARY\n1. Short title.\u2014 (1) This Ordinance may be "
    "called the Test Premises "
    "Ordinance, 1990.\n(2) It extends to the whole of Test District except cantonment areas.\n"
    + FILLER
    + "\n2. Definitions.\u2014 In this Ordinance, unless the context requires otherwise,\u2014\n"
    "(a) \u201crent\u201d means money;\n(b) \u201ctenant\u201d means a person who pays rent; and\n"
    "(c) \u201clandlord\u201d means the owner.\n" + FILLER,
    "CHAPTER II\nRENT\n3. Fair rent.\u2014 (1) The rent shall not rise by more "
    "than ten per cent in a\n",
    "year on the existing rent:\nProvided that nothing here applies to a new building.\n"
    "Explanation.\u2014 A year means twelve months.\n"
    "(2) Subject to section 2, a landlord may apply under section 15 of the Transfer of Property "
    "Act, 1882.\n" + FILLER + "\n2 Subs. by Act No. IV of 1995, s. 3.\n"
    "3-A. Deposit.\u2014 No deposit shall be more than two months of rent. " + FILLER,
    "4. Repeal.\u2014 The Old Test Ordinance, 1950 is hereby repealed. "
    + FILLER
    + "\nSCHEDULE I\n1. First form of notice.\n",
]


def pages(texts, method="native"):
    return [{"page": n, "text": t, "method": method} for n, t in enumerate(texts, 1)]


def instrument(**changes):
    value = dict(
        id="test-law",
        title="Test Premises Ordinance, 1990",
        year=1990,
        type="ORDINANCE",
        role="PRINCIPAL",
        territory="SINDH",
        domains=("C",),
        authority="Test authority",
        priority=0,
        version_status="ORIGINAL_ENACTMENT",
        applicability="CURRENT_UNCONFIRMED",
        ai_use="QUALIFIED_RETRIEVAL",
    )
    return Instrument(**(value | changes))


def parse(texts, method="native", **changes):
    return parsing.parse_document(instrument(**changes), "test-law", "0" * 64, pages(texts, method))


def by_id(provisions):
    return {item.id.split(":")[1]: item for item in provisions}


def build_corpus(folder, texts=LAW, method="native", source=None, **changes):
    """Write a complete corpus with one document into a temporary folder."""
    data, raw = folder / "data", folder / "raw"
    content = b"%PDF-1.4 made-up file for tests"
    law, digest = instrument(**changes), sha256(content)
    found, report = parsing.parse_document(law, "test-law", digest, pages(texts, method))
    entry = dict(id="test-law", url=URL, file="test-law.pdf", kind="pdf", sha256=digest)
    record = dict(
        id="test-law",
        instrument_id="test-law",
        url=URL,
        publisher="Test",
        authority_class="OFFICIAL_LEGISLATION_PORTAL",
    ) | (source or {})
    files = {
        data / "instrument_registry.json": {"instruments": [law.model_dump(mode="json")]},
        data / "source_registry.json": {"documents": [record]},
        data / "acquisition_manifest.json": {"documents": [entry | {"outcome": "ACQUIRED"}]},
        data / "provisions" / "test-law.json": provenance.pack(
            "test-law", "test-law", digest, report, found
        ),
        raw / "text" / "test-law.json": {"sha256": digest, "pages": pages(texts, method)},
    }
    for path, value in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value), encoding="utf-8")
    stored = raw / "documents" / "test-law.pdf"
    stored.parent.mkdir(parents=True)
    stored.write_bytes(content)
    return provenance.Corpus(data, raw)
