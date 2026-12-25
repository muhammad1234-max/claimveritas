"""A made-up corpus, a made-up embedder and a finished index for the retrieval tests.

The vectors count words, so tests need no model. They check the machinery and say nothing about
the quality of a real model.
"""

import hashlib
import json
import re

import numpy

from app.domains.karachi_property.legal_corpus import parsing, provenance
from app.domains.karachi_property.legal_corpus.acquisition import sha256
from app.domains.karachi_property.legal_corpus.normalization import join_pages
from app.domains.karachi_property.retrieval import store
from app.domains.karachi_property.retrieval.chunking import ChunkConfig
from app.domains.karachi_property.retrieval.corpus import RetrievalCorpus
from app.domains.karachi_property.retrieval.search import Retriever
from tests.legal_corpus_support import FILLER, instrument, pages

LONG = " ".join(f"Condition {n} of the tenancy must be kept by the tenant." for n in range(60))
RENT = [
    "THE TEST PREMISES ORDINANCE, 1990\n1. Short title.\u2014 This Ordinance may be called the "
    "Test Premises Ordinance, 1990. " + FILLER,
    "2. Definitions.\u2014 In this Ordinance, unless the context requires otherwise,\u2014\n"
    "(a) \u201crent\u201d means money;\n(b) \u201ctenant\u201d means a person who pays rent. "
    + FILLER,
    "3. Eviction of tenant.\u2014 (1) Subject to section 5, a landlord who wants to evict the "
    "tenant from the premises shall apply to the Controller. " + FILLER + "\n(2) " + LONG,
    "4. Fair rent.\u2014 The Controller shall fix the fair rent on the application of the tenant "
    "or landlord. " + FILLER + "\n5. Notice.\u2014 No order of eviction shall be made without "
    "notice as required by section 3. " + FILLER,
    "6. Deposit.\u2014 The deposit shall not be more than two months of rent. " + FILLER,
]
SALE = [
    "THE TEST SALE ACT, 1985\n1. Short title.\u2014 This Act may be called the Test Sale Act, "
    "1985. " + FILLER,
    "2. Meaning of transfer.\u2014 A transfer of property is an act by which a living person "
    "conveys property. " + FILLER,
    "3. Sale of plot.\u2014 A sale of a plot shall be made by a registered deed. "
    + FILLER
    + "\n3-A. Part performance.\u2014 A buyer who took possession under a written contract is "
    "protected. " + FILLER,
    "4. Savings.\u2014 Nothing in this Act affects a gift. " + FILLER,
]
CHANGE = [
    "THE TEST PREMISES (AMENDMENT) ACT, 1995\n1. Short title.\u2014 This Act may be called the "
    "Test Premises (Amendment) Act, 1995. " + FILLER,
    "2. Amendment of section 3.\u2014 In the said Ordinance, in section 3, the words \u201cthe "
    "tenant\u201d shall be substituted. " + FILLER,
]
SCAN = [
    "THE TEST PORT RULES, 1970\n1. Short title.\u2014 These rules may be called the Test Port "
    "Rules, 1970. " + FILLER,
    "2. Port plots.\u2014 A tenant of a port plot shall pay ground rent to the port each year. "
    + FILLER,
    "3. Notice.\u2014 The port shall give notice of a new rent. " + FILLER,
]
LAWS = {
    "test-rent": (RENT, "native", dict(title="Test Premises Ordinance", year=1990)),
    "test-sale": (SALE, "native", dict(title="Test Sale Act", year=1985, type="ACT", domains=("D",),
                                       territory="PAKISTAN")),
    "test-rent-am": (CHANGE, "native", dict(title="Test Premises (Amendment) Act, 1995", year=1995,
                                            type="ACT", role="AMENDING", amends="test-rent")),
    "test-port": (SCAN, "ocr", dict(title="Test Port Rules", year=1970, type="RULES",
                                    territory="PORT_LAND", applicability="HISTORICAL")),
}  # fmt: skip


def corpus(folder, version="1", laws=LAWS) -> RetrievalCorpus:
    """Write a small corpus in the layout of Phase 1B, with references and one change."""
    data, raw = folder / "data", folder / "raw"
    instruments, sources, entries, offsets = [], [], [], {}
    for name, (texts, method, changes) in laws.items():
        law = instrument(id=name, **changes)
        content = f"made-up file of {name}".encode()
        digest = sha256(content)
        url = f"https://pakistancode.gov.pk/pdffiles/{name}.pdf"
        found, report = parsing.parse_document(law, name, digest, pages(texts, method))
        offsets[name] = join_pages(pages(texts, method))
        instruments.append(law.model_dump(mode="json"))
        sources.append(
            dict(id=name, instrument_id=name, url=url, publisher="Test publisher",
                 authority_class="OFFICIAL_LEGISLATION_PORTAL")
        )  # fmt: skip
        entries.append(dict(id=name, url=url, file=f"{name}.pdf", kind="pdf", sha256=digest,
                            outcome="ACQUIRED"))  # fmt: skip
        _write(data / "provisions" / f"{name}.json",
               provenance.pack(name, name, digest, report, found))  # fmt: skip
        _write(raw / "text" / f"{name}.json", {"sha256": digest, "pages": pages(texts, method)})
        stored = raw / "documents" / f"{name}.pdf"
        stored.parent.mkdir(parents=True, exist_ok=True)
        stored.write_bytes(content)
    _write(data / "instrument_registry.json", {"instruments": instruments})
    _write(data / "source_registry.json", {"documents": sources})
    _write(data / "acquisition_manifest.json", {"documents": entries})

    def edge(n, relation, source, target, words, resolution="RESOLVED"):
        law = source.split(":")[0]
        at = offsets[law].index(words)
        return dict(
            id=f"{source}>ref{n}", relation=relation, source_id=source, source_instrument=law,
            target_provision=target, target_instrument=target.split(":")[0] if target else None,
            target_label=words, resolution=resolution, basis="EXPLICIT_TEXT", text=words,
            pdf_page=3, start=at, end=at + len(words), verification="MACHINE_EXTRACTED",
        )  # fmt: skip

    edges, operations = [], []
    if laws is LAWS:
        edges = [
            edge(1, "SUBJECT_TO", "test-rent:s3.1", "test-rent:s5", "section 5"),
            edge(2, "REFERENCES", "test-rent:s5", "test-rent:s3", "section 3"),
            edge(3, "REFERENCES", "test-rent:s5", None, "notice as required", "UNRESOLVED"),
        ]
        at = offsets["test-rent-am"].index("in section 3")
        operations = [
            dict(id="test-rent-am:s2>am1", relation="SUBSTITUTES",
                 amending_instrument="test-rent-am", amending_provision="test-rent-am:s2",
                 target_instrument="test-rent", target_number="3", target_provision="test-rent:s3",
                 pdf_page=2, start=at, end=at + 40, basis="EXPLICIT_TEXT",
                 verification="MACHINE_EXTRACTED")
        ]  # fmt: skip
    _write(data / "references" / "cross_references.json", _table(edges))
    _write(data / "amendments" / "operations.json", _table(operations))
    _write(data / "amendments" / "footnotes.json", _table([]))
    digest = hashlib.sha256(f"{version}{sorted(offsets.items())}".encode()).hexdigest()
    _write(data / "dataset_manifest.json",
           {"dataset": "test-corpus", "version": version, "sha256": digest})  # fmt: skip
    return RetrievalCorpus(data, raw)


def _table(rows) -> dict:
    columns = list(rows[0]) if rows else []
    return {"columns": columns, "rows": [[r[c] for c in columns] for r in rows]}


def _write(path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


def count(texts):
    """One token for each word or sign, plus two for the ends."""
    return [len(re.findall(r"\w+|[^\w\s]", t)) + 2 for t in texts]


class WordEmbedder:
    """Vectors of word counts. Texts that share words are close to each other."""

    dimensions = 64

    def __init__(self, name="test/words"):
        self.profile = {"model": name, "revision": "1", "dimensions": 64, "weights_sha256": []}
        self.calls = 0

    def _vectors(self, texts):
        self.calls += 1
        rows = numpy.zeros((len(texts), self.dimensions), dtype=numpy.float32)
        for row, words in zip(rows, texts, strict=True):
            for word in re.findall(r"\w{3,}", words.lower()):
                row[int(hashlib.md5(word.encode()).hexdigest(), 16) % self.dimensions] += 1
            row[0] += 0.01
        return rows / numpy.linalg.norm(rows, axis=1, keepdims=True)

    queries = passages = _vectors


class WordReranker:
    name = "test/reranker"

    def scores(self, query, passages, batch=8):
        wanted = set(re.findall(r"\w{4,}", query.lower()))
        return [float(len(wanted & set(re.findall(r"\w{4,}", p.lower())))) for p in passages]


def build_index(engine, folder, embedder=None, **config):
    """Import, cut, embed and switch on. The same steps as scripts/legal_index.py."""
    made = corpus(folder)
    store.import_corpus(engine, made)
    chunks = store.chunk_corpus(engine, made, ChunkConfig(max_tokens=80, **config), count, "words")
    assert not chunks["failures"]
    profile = None
    if embedder:
        profile = store.embed_chunks(engine, embedder, chunks["chunking"])["profile"]
        store.build_hnsw(engine, profile)
    done = store.activate(engine, chunks["chunking"], profile, {})
    assert done["active"], done
    return made, chunks["chunking"], profile


def retriever(engine, embedder=None, reranker=None) -> Retriever:
    return Retriever(engine, embedder, reranker, cache=None)
