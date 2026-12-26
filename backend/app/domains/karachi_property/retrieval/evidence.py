"""The evidence package: what was found, in the law's own words, with everything that limits it.

A package holds source text and facts about that text. It holds no answer and no advice. Text
is copied from the stored official file and checked against its fingerprint and page each time.
"""

import hashlib
import re
import time
from collections import Counter

from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import text
from sqlalchemy.engine import Connection

from . import graph
from .coverage import CoverageStatus, decide
from .search import Candidate, Retriever, SearchResult, _ms

MAX_TEXT = 6000  # Characters of one provision. A longer one is shown around the match.
NAMES = {
    "SECTION": "Section",
    "ARTICLE": "Article",
    "RULE": "Rule",
    "REGULATION": "Regulation",
    "PARAGRAPH": "Paragraph",
    "SCHEDULE_ITEM": "Entry",
    "ORDER": "Order",
}
PROVISO = re.compile(
    r"\bProvided (?:further |also )?that\b|\bNotwithstanding\b|\bExplanation\b|\bException\b"
)
DEFINITIONS = re.compile(r"\b(?:definitions?|interpretation)\b", re.I)


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class TextSegment(Strict):
    """Words copied from the stored file. Offsets count characters of the document's text."""

    start: int
    end: int
    pdf_page: int
    text: str


class CitationCheck(Strict):
    valid: bool
    checks: dict[str, bool]


class PathStep(Strict):
    relation: str
    direction: str
    source_id: str
    target_id: str
    reference_text: str
    pdf_page: int
    resolution: str
    basis: str
    verification: str


class ReferencePath(Strict):
    hops: int
    steps: list[PathStep]


class RetrievalOrigin(Strict):
    origin: str  # SEARCH, REFERENCE, DEFINITIONS_OF_SAME_LAW, NEXT_TO_A_RESULT
    rank: int | None = None
    fused_rank: int | None = None
    score: float | None = None
    exact_match: str | None = None
    channel_ranks: dict[str, int] = {}
    channel_scores: dict[str, float] = {}
    adjustments: dict[str, float] = {}
    rerank_score: float | None = None
    hop: int | None = None
    reference_paths: list[ReferencePath] = []
    why: str


class MatchingChunk(Strict):
    chunk_id: int
    provision_id: str
    start: int
    end: int
    text: str | None
    tokens: int


class AmendmentStatus(Strict):
    applicability: str
    version_status: str
    recorded_changes: int  # Changes to this provision found in held amending laws.
    laws_not_mentioned_in_copy: list[str]
    chain_complete: bool | None  # None: nobody has confirmed it.
    note: str


class Provision(Strict):
    provision_id: str
    citation_key: str
    label: str
    instrument_id: str
    instrument_title: str
    instrument_type: str
    instrument_number: str | None
    instrument_year: int | None
    role: str
    kind: str
    number: str
    heading: str | None
    hierarchy: list[str]
    jurisdiction: str
    authority: str
    domains: list[str]
    text_class: str  # EXACT_SOURCE_TEXT, SCANNED_TEXT_UNCHECKED or NOT_SHOWN
    segments: list[TextSegment]
    text_shortened: bool
    text_status: str
    ai_use: str
    pdf_page: int
    end_page: int
    printed_page: str | None
    url: str
    publisher: str
    document_id: str
    document_sha256: str
    other_copies: list[str]
    copies_differ: bool
    limits_in_text: list[str]  # Provisos and similar words inside the provision itself.
    amendment: AmendmentStatus
    eligibility: dict[str, bool]
    warnings: list[str]
    matching_chunk: MatchingChunk | None
    retrieval: RetrievalOrigin
    citation: CitationCheck


class AmendmentRecord(Strict):
    id: str
    relation: str
    target_provision: str | None
    target_number: str | None
    amending_instrument: str
    amending_title: str
    amending_provision: str
    printed_date: str | None
    words: str
    pdf_page: int
    url: str
    verification: str


class UnresolvedReference(Strict):
    source_id: str
    reference_text: str
    target_label: str
    target_instrument: str | None
    pdf_page: int
    resolution: str
    basis: str


class CitationRecord(Strict):
    provision_id: str
    label: str
    url: str
    pdf_page: int
    may_be_quoted: bool
    valid: bool


class Coverage(Strict):
    status: CoverageStatus
    reasons: list[str]
    warnings: list[str]
    note: str = "The status describes the search. It does not say that the law applies to a case."


class EvidencePackage(Strict):
    query: str
    query_analysis: dict
    retrieval_configuration: dict
    primary_provisions: list[Provision]
    related_provisions: list[Provision]
    definitions: list[Provision]
    exceptions: list[Provision]
    amendments: list[AmendmentRecord]
    judicial_material: list[Provision]
    citation_records: list[CitationRecord]
    source_limitations: list[str]
    missing_information: list[str]
    unresolved_references: list[UnresolvedReference]
    coverage_status: Coverage
    timing: dict[str, float]
    disclaimer: str = Field(
        "Search result for research. It is not legal advice, and no lawyer has reviewed it."
    )


ROWS = text("""
SELECT p.*, d.document_id, d.instrument_id, o.url, o.publisher, o.file_kind, o.file_sha256,
 o.authority_class
FROM corpus_provisions p JOIN corpus_dataset_documents d ON d.revision=p.revision AND d.dataset=:d
 JOIN corpus_documents o ON o.revision=p.revision WHERE p.id = ANY(:ids)""")
PAGES = text("""
SELECT g.revision, g.page, g.start_offset, g.raw_text FROM corpus_pages g
JOIN corpus_provisions p ON p.revision=g.revision AND g.page BETWEEN p.pdf_page AND p.end_page
JOIN corpus_dataset_documents d ON d.revision=p.revision AND d.dataset=:d
WHERE p.id = ANY(:ids) ORDER BY g.revision, g.page""")
NOTES = text("""
SELECT n.revision, n.start_offset, n.end_offset FROM corpus_notes n
JOIN corpus_provisions p ON p.revision=n.revision
 AND n.start_offset < p.end_offset AND n.end_offset > p.start_offset
JOIN corpus_dataset_documents d ON d.revision=p.revision AND d.dataset=:d
WHERE p.id = ANY(:ids) ORDER BY n.revision, n.start_offset""")
CHUNKS = text("""
SELECT id, provision_id, start_offset, end_offset, token_count FROM corpus_chunks
WHERE id = ANY(:ids)""")
CHANGES = text("""
SELECT a.*, i.title, i.printed_date, o.url, o.file_kind,
 (SELECT substr(p.raw_text, a.start_offset-p.start_offset+1, least(a.end_offset-a.start_offset,400))
  FROM corpus_provisions p WHERE p.revision=d.revision AND p.id=a.amending_provision) AS words
FROM corpus_amendments a
 JOIN corpus_instruments i ON i.dataset=a.dataset AND i.id=a.amending_instrument
 JOIN corpus_dataset_documents d ON d.dataset=a.dataset AND d.instrument_id=a.amending_instrument
  AND d.document_id = split_part(a.amending_provision, ':', 1)
 JOIN corpus_documents o ON o.revision=d.revision
WHERE a.dataset=:d AND a.target_id = ANY(:ids) ORDER BY i.printed_date NULLS LAST, a.id""")


class Source:
    """Rows of the provisions in one package, read together."""

    def __init__(self, connection: Connection, dataset: str, ids: list[str], chunks: list[int]):
        keys = {"d": dataset, "ids": ids}
        self.rows = {r["id"]: r for r in connection.execute(ROWS, keys).mappings()}
        self.pages: dict[str, dict[int, tuple[int, str]]] = {}
        for r in connection.execute(PAGES, keys):
            self.pages.setdefault(r.revision, {})[r.page] = (r.start_offset, r.raw_text)
        self.notes: dict[str, list[tuple[int, int]]] = {}
        for r in connection.execute(NOTES, keys):
            spans = self.notes.setdefault(r.revision, [])
            if (r.start_offset, r.end_offset) not in spans:
                spans.append((r.start_offset, r.end_offset))
        self.chunks = {r.id: r for r in connection.execute(CHUNKS, {"ids": chunks})}

    def page_at(self, revision: str, offset: int, fallback: int) -> int:
        pages = [(s, n) for n, (s, _) in self.pages.get(revision, {}).items() if s <= offset]
        return max(pages)[1] if pages else fallback

    def segments(self, row, start: int, end: int) -> list[TextSegment]:
        """The words between editors' notes. Each piece is one unbroken run of the source."""
        found, at = [], start
        for a, b in [*self.notes.get(row["revision"], []), (end, end)]:
            stop = min(max(a, at), end)
            words = row["raw_text"][at - row["start_offset"] : stop - row["start_offset"]]
            if re.search(r"\w", words):
                lead = len(words) - len(words.lstrip())
                body = words.strip()
                begin = at + lead
                page = self.page_at(row["revision"], begin, row["pdf_page"])
                found.append(
                    TextSegment(start=begin, end=begin + len(body), pdf_page=page, text=body)
                )
            at = max(at, min(b, end))
            if at >= end:
                break
        return found

    def check(self, row, segments: list[TextSegment], instrument: dict | None) -> CitationCheck:
        """Compare the words with the fingerprint of the provision and with the stored pages."""
        raw, start = row["raw_text"], row["start_offset"]
        pages = self.pages.get(row["revision"], {})
        body = "".join(raw.split())
        paged = "".join(
            "".join(words[max(0, start - s) : max(0, row["end_offset"] - s)].split())
            for _, (s, words) in sorted(pages.items())
            if s < row["end_offset"] and s + len(words) > start
        )
        checks = {
            "provision_exists": bool(raw),
            "text_matches_fingerprint": hashlib.sha256(raw.encode("utf-8")).hexdigest()
            == row["text_sha256"],
            "words_are_at_their_offsets": all(
                start <= s.start < s.end <= row["end_offset"]
                and raw[s.start - start : s.end - start] == s.text
                for s in segments
            ),
            "words_are_on_the_stored_pages": body == paged,
            "page_is_in_the_document": all(
                row["pdf_page"] <= s.pdf_page <= row["end_page"] for s in segments
            ),
            "law_and_file_belong_together": instrument is not None
            and row["url"].startswith("http")
            and bool(row["file_sha256"]),
        }
        return CitationCheck(valid=all(checks.values()), checks=checks)


def _similar(first: str, second: str) -> bool:
    """Whether two copies say nearly the same. Only words and numbers count, not layout."""
    a, b = (Counter(re.findall(r"[a-z]{3,}|\d+", x.lower())) for x in (first, second))
    total = max(sum(a.values()), sum(b.values()), 1)
    return sum((a & b).values()) / total >= 0.75


class PackageBuilder:
    def __init__(self, retriever: Retriever):
        self.retriever = retriever
        self.catalogue = retriever.catalogue
        self.definitions: dict[str, int] | None = None

    def build(self, query: str, config=None) -> EvidencePackage:
        return self.package(self.retriever.search(query, config))

    def _definition_units(self, connection) -> dict[str, int]:
        """The definitions section of each law, found by its heading."""
        if self.definitions is None:
            found: dict[str, int] = {}
            for (name,) in connection.execute(
                text("""
SELECT p.id FROM corpus_provisions p JOIN corpus_dataset_documents d ON d.revision=p.revision
 AND d.dataset=:d WHERE p.kind IN ('SECTION','ARTICLE','RULE','REGULATION') AND p.context
 AND p.heading ~* '\\m(definitions?|interpretation)\\M' ORDER BY d.copy_rank, p.ordinal"""),
                {"d": self.retriever.run["dataset"]},
            ):
                n = self.catalogue.row.get(name)
                if n is not None:
                    found.setdefault(self.catalogue.units[n].instrument, n)
            self.definitions = found
        return self.definitions

    def package(self, result: SearchResult) -> EvidencePackage:
        config, catalogue = result.config, self.catalogue
        dataset, timing = self.retriever.run["dataset"], dict(result.timing)
        kept = result.candidates[: config.top_k]
        started = time.perf_counter()
        with self.retriever.engine.connect() as connection:
            seeds = [
                c.unit
                for c in kept
                if catalogue.instruments[catalogue.units[c.unit].instrument]["role"] != "JUDGMENT"
            ][: config.reference_seeds]
            related, between = [], {}
            if config.references:
                related, between = graph.expand(
                    connection,
                    catalogue,
                    dataset,
                    seeds,
                    hops=config.reference_hops,
                    limit=config.reference_limit,
                    also_found=frozenset(c.unit for c in result.candidates),
                )
                related = [
                    r for r in related
                    if catalogue.units[r.unit].key not in {c.key for c in kept}
                ]  # fmt: skip
            timing["references_ms"] = _ms(started)
            at = time.perf_counter()
            meanings = []
            if config.references:
                used = {c.unit for c in kept} | {r.unit for r in related}
                laws = dict.fromkeys(catalogue.units[n].instrument for n in seeds[:3])
                known = self._definition_units(connection)
                meanings = [known[x] for x in laws if x in known and known[x] not in used][:2]
            used = {c.unit for c in kept} | {r.unit for r in related} | set(meanings)
            beside = self._beside(seeds[:3], getattr(config, "neighbours", 0), used)
            units = [c.unit for c in kept] + [r.unit for r in related] + meanings + list(beside)
            copies = {
                n: [m for m in catalogue.by_key[catalogue.units[n].key] if m != n] for n in units
            }
            ids = [catalogue.units[n].id for n in units]
            ids += [catalogue.units[m].id for c in kept for m in copies[c.unit]]
            source = Source(connection, dataset, list(dict.fromkeys(ids)), [c.chunk for c in kept])
            changes = []
            if config.amendments:
                changes = [
                    dict(r)
                    for r in connection.execute(
                        CHANGES, {"d": dataset, "ids": self._targets(kept, copies)}
                    ).mappings()
                ]
            loose = graph.unresolved(connection, catalogue, dataset, seeds)
        counts = Counter(self._key_of(r["target_id"]) for r in changes)
        searched = [
            self._provision(
                c.unit, source, copies[c.unit], counts,
                _origin(c, between.get(c.unit, [])), chunk=c.chunk,
            )
            for c in kept
        ]  # fmt: skip
        linked = {
            r.unit: self._provision(r.unit, source, copies[r.unit], counts, _linked(r))
            for r in related
        }
        defined = [
            self._provision(
                n, source, copies[n], counts,
                RetrievalOrigin(
                    origin="DEFINITIONS_OF_SAME_LAW",
                    why="The definitions section of a law that was found.",
                ),
            )
            for n in meanings
        ]  # fmt: skip
        nearby = [
            self._provision(
                n, source, copies[n], counts,
                RetrievalOrigin(
                    origin="NEXT_TO_A_RESULT",
                    why=f"It stands next to {catalogue.units[seed].key} in the same law. "
                    "The search did not choose it.",
                ),
            )
            for n, seed in beside.items()
        ]  # fmt: skip
        defined += [linked[r.unit] for r in related if "DEFINES" in r.relations]
        limiting = [linked[r.unit] for r in related if r.relations & graph.LIMITING]
        provisions = [*searched, *linked.values(), *defined, *nearby]
        conflicts = [p.label for p in searched[:1] if p.copies_differ]
        by_unit = {p.provision_id: p for p in searched}
        status, reasons, missing = decide(
            result.analysis,
            kept,
            evidence_allowed=lambda c: by_unit[catalogue.units[c.unit].id].eligibility[
                "user_evidence"
            ],
            conflicts=conflicts,
            meaning_searched="semantic" in result.channels,
        )
        timing["evidence_ms"] = _ms(at)
        timing["total_ms"] = round(timing.get("search_ms", 0) + _ms(started), 1)
        seen: dict[str, CitationRecord] = {}
        for p in provisions:
            seen.setdefault(
                p.provision_id,
                CitationRecord(
                    provision_id=p.provision_id,
                    label=p.label,
                    url=p.url,
                    pdf_page=p.pdf_page,
                    may_be_quoted=p.eligibility["quotable"] and p.citation.valid,
                    valid=p.citation.valid,
                ),
            )
        return EvidencePackage(
            query=result.analysis.query,
            query_analysis=result.analysis.as_dict(),
            retrieval_configuration=self.retriever.configuration(config),
            primary_provisions=[p for p in searched if p.role != "JUDGMENT"],
            related_provisions=[
                p for p in linked.values() if p not in limiting and p not in defined
            ]
            + nearby,
            definitions=list({p.provision_id: p for p in defined}.values()),
            exceptions=limiting,
            amendments=[self._change(r) for r in changes[:25]],
            judicial_material=[p for p in searched if p.role == "JUDGMENT"],
            citation_records=list(seen.values()),
            source_limitations=self._limitations(searched, changes),
            missing_information=missing,
            unresolved_references=[
                UnresolvedReference(
                    source_id=r["source_id"],
                    reference_text=r["reference_text"],
                    target_label=r["target_label"],
                    target_instrument=r["target_instrument"],
                    pdf_page=r["pdf_page"],
                    resolution=r["resolution"],
                    basis=r["basis"],
                )
                for r in loose
            ],
            coverage_status=Coverage(
                status=status, reasons=reasons, warnings=self._warnings(result, searched)
            ),
            timing=timing,
        )

    def _beside(self, seeds: list[int], reach: int, used: set[int]) -> dict[int, int]:
        """Provisions printed just before and after the first results. Rows of the catalogue
        follow the order of each document."""
        found: dict[int, int] = {}
        units, keys = self.catalogue.units, {self.catalogue.units[n].key for n in used}
        for seed in seeds:
            for step in sorted(range(-reach, reach + 1), key=abs):
                n = seed + step
                if not 0 <= n < len(units) or units[n].document != units[seed].document:
                    continue
                if n not in found and units[n].context and units[n].key not in keys:
                    found[n] = seed
                    keys.add(units[n].key)
        return found

    def _targets(self, kept: list[Candidate], copies) -> list[str]:
        return [
            member
            for c in kept
            for n in (c.unit, *copies[c.unit])
            for member in self.catalogue.members[n]
        ]

    def _key_of(self, provision_id: str) -> str:
        n = self.catalogue.unit_of(provision_id)
        return self.catalogue.units[n].key if n is not None else provision_id

    def _provision(self, n, source: Source, copies, counts, origin, chunk=None) -> Provision:
        unit = self.catalogue.units[n]
        row = source.rows[unit.id]
        law = self.catalogue.instruments[unit.instrument]
        start, end = row["start_offset"], row["end_offset"]
        match = source.chunks.get(chunk) if chunk else None
        if match is not None and not (start <= match.start_offset and match.end_offset <= end):
            match = None
        shortened = end - start > MAX_TEXT
        if shortened:
            centre = match.start_offset if match is not None else start
            start = max(start, min(centre - MAX_TEXT // 4, end - MAX_TEXT))
            while (
                start > row["start_offset"]
                and not row["raw_text"][start - row["start_offset"] - 1].isspace()
            ):
                start -= 1
            end = start + MAX_TEXT
            while (
                end < row["end_offset"] and not row["raw_text"][end - row["start_offset"]].isspace()
            ):
                end += 1
        shown = row["user_evidence"]
        segments = source.segments(row, start, end) if shown else []
        check = source.check(row, segments, law)
        kind = NAMES.get(row["kind"])
        number = row["number"].split("~")[0].removeprefix("r")
        title = law["title"]
        if law["year"] and str(law["year"]) not in title and law["role"] != "JUDGMENT":
            title += f", {law['year']}"
        if row["kind"] == "RULE" and ":o" in unit.id:
            order = unit.id.split(":o")[1].split(".")[0]
            kind = f"Order {order}, Rule"
        place = f"{kind} {number}" if kind else (row["heading"] or f"page {row['pdf_page']}")
        texts = [source.rows[self.catalogue.units[m].id]["raw_text"] for m in copies
                 if self.catalogue.units[m].id in source.rows
                 and self.catalogue.units[m].quotable]  # fmt: skip
        missing = [
            a.get("number") or a["instrument_id"]
            for a in law["amending_instruments"]
            if a.get("mentioned_in_copy", {}).get(unit.document) is False
        ]
        allowed = {
            k: row[k]
            for k in ("indexable", "candidate", "context", "quotable", "numerical", "user_evidence")
        }
        allowed["quotable"] = allowed["quotable"] and check.valid
        return Provision(
            provision_id=unit.id,
            citation_key=unit.key,
            label=f"{title}, {place}",
            instrument_id=unit.instrument,
            instrument_title=law["title"],
            instrument_type=law["type"],
            instrument_number=law["number"],
            instrument_year=law["year"],
            role=law["role"],
            kind=row["kind"],
            number=number,
            heading=row["heading"],
            hierarchy=list(row["path"]),
            jurisdiction=law["territory"],
            authority=law["authority"],
            domains=list(law["domains"]),
            text_class=(
                "NOT_SHOWN"
                if not shown or not check.valid
                else "EXACT_SOURCE_TEXT"
                if row["quotable"]
                else "SCANNED_TEXT_UNCHECKED"
            ),
            segments=segments if check.valid else [],
            text_shortened=shortened,
            text_status=row["text_status"],
            ai_use=row["ai_use"],
            pdf_page=row["pdf_page"],
            end_page=row["end_page"],
            printed_page=row["printed_page"],
            url=row["url"] + (f"#page={row['pdf_page']}" if row["file_kind"] == "pdf" else ""),
            publisher=row["publisher"],
            document_id=unit.document,
            document_sha256=row["file_sha256"],
            other_copies=[self.catalogue.units[m].id for m in copies],
            copies_differ=row["quotable"] and any(not _similar(row["raw_text"], x) for x in texts),
            limits_in_text=list(dict.fromkeys(PROVISO.findall(row["raw_text"]))),
            amendment=AmendmentStatus(
                applicability=law["applicability"],
                version_status=law["version_status"],
                recorded_changes=counts.get(unit.key, 0),
                laws_not_mentioned_in_copy=missing,
                chain_complete=False
                if missing or law["applicability"] == "AMENDMENT_CHAIN_INCOMPLETE"
                else None,
                note=_amendment_note(law, missing),
            ),
            eligibility=allowed,
            warnings=_warn(row, law, missing, shortened),
            matching_chunk=None
            if match is None
            else MatchingChunk(
                chunk_id=match.id,
                provision_id=match.provision_id,
                start=match.start_offset,
                end=match.end_offset,
                tokens=match.token_count,
                text=row["raw_text"][
                    match.start_offset - row["start_offset"] : match.end_offset
                    - row["start_offset"]
                ]
                if shown and check.valid
                else None,
            ),
            retrieval=origin,
            citation=check,
        )

    def _change(self, row: dict) -> AmendmentRecord:
        page = f"#page={row['pdf_page']}" if row["file_kind"] == "pdf" else ""
        return AmendmentRecord(
            id=row["id"],
            relation=row["relation"],
            target_provision=row["target_id"],
            target_number=row["target_number"],
            amending_instrument=row["amending_instrument"],
            amending_title=row["title"],
            amending_provision=row["amending_provision"],
            printed_date=str(row["printed_date"]) if row["printed_date"] else None,
            words=re.sub(r"\s+", " ", row["words"] or "").strip(),
            pdf_page=row["pdf_page"],
            url=row["url"] + page,
            verification=row["verification"],
        )

    def _limitations(self, searched: list[Provision], changes) -> list[str]:
        found = [
            "No version of any law here has been confirmed as the one in force today.",
            "References and changes were read by software. No lawyer has checked them.",
        ]
        for p in searched[:5]:
            if p.amendment.chain_complete is False:
                found.append(f"{p.instrument_title}: {p.amendment.note}")
        if len(changes) > 25:
            found.append(f"{len(changes)} recorded changes were found and the first 25 are listed.")
        return list(dict.fromkeys(found))

    def _warnings(self, result: SearchResult, searched: list[Provision]) -> list[str]:
        """Flags that go with the status and never replace it."""
        flags = list(result.notices)
        top = searched[:5]
        if any(p.text_class == "SCANNED_TEXT_UNCHECKED" for p in top):
            flags.append("Some top results were read from scans and nobody has checked them.")
        if any(p.text_class == "NOT_SHOWN" for p in top):
            flags.append("Some top results may not be shown as evidence.")
        if any(p.amendment.applicability == "HISTORICAL" for p in top):
            flags.append("A historical law is among the top results.")
        if any(p.amendment.chain_complete is False for p in top):
            flags.append("Changes to a law among the top results may be missing.")
        if any(p.copies_differ for p in top):
            flags.append("Stored copies of a top result differ from each other.")
        if any(not p.citation.valid for p in searched):
            flags.append("A citation failed its check and its text was removed.")
        if result.analysis.jurisdiction_note:
            flags.append(result.analysis.jurisdiction_note)
        return list(dict.fromkeys(flags))


def _amendment_note(law: dict, missing: list[str]) -> str:
    if law["applicability"] == "HISTORICAL":
        return "Older law. It is kept for questions about the past."
    if missing:
        return (
            f"The stored copy does not mention {len(missing)} known amending "
            f"law{'s' if len(missing) > 1 else ''}, so its text may be out of date."
        )
    if law["applicability"] == "AMENDMENT_CHAIN_INCOMPLETE":
        return "The chain of changes is not complete, so the text may be out of date."
    return "Nobody has confirmed that this text is the one in force today."


def _warn(row, law, missing, shortened) -> list[str]:
    found = []
    if row["text_status"] in {"OCR_UNVERIFIED", "REQUIRES_REVIEW"}:
        found.append("Read from a scan by software. Nobody has checked the words or numbers.")
    if row["text_status"] == "PARTIALLY_VERIFIED":
        found.append("Compared with the page image only in part.")
    if "COLUMNS_MIXED" in row["flags"]:
        found.append("Two columns of the page may be mixed in this text.")
    if row["authority_class"] == "SECONDARY":
        found.append("This copy is not from an official source.")
    if missing or law["applicability"] == "AMENDMENT_CHAIN_INCOMPLETE":
        found.append("Changes to this law may be missing from this copy.")
    if law["applicability"] == "HISTORICAL":
        found.append("This is a historical law.")
    if law["note"]:
        found.append(f"Source registry: {law['note']}")
    if not row["numerical"] and row["user_evidence"]:
        found.append("Do not rely on the figures in this text without looking at the page.")
    if shortened:
        found.append("The provision is long. Only the part around the match is shown.")
    return found


def _paths(trails) -> list[ReferencePath]:
    return [
        ReferencePath(
            hops=len(trail),
            steps=[
                PathStep(**{k: v for k, v in vars(s).items() if k != "reference_id"}) for s in trail
            ],
        )
        for trail in trails
    ]


CHANNELS = {
    "lexical": "the words of the question",
    "phrase": "the quoted phrase",
    "lexical_expansion": "the legal words for the topic",
    "semantic": "the meaning of the question",
    "semantic_expansion": "the meaning of the legal words",
    "lexical_general": "legal words from the general dictionary",
    "semantic_general": "the meaning of the words from the general dictionary",
    "lexical_plan": "the words of the search plan",
    "semantic_plan": "the meaning of the search plan",
}


def _origin(item: Candidate, trails) -> RetrievalOrigin:
    by = [f"{CHANNELS[c]} (place {r})" for c, r in sorted(item.ranks.items(), key=lambda x: x[1])]
    why = "The question names this provision." if item.exact else ""
    if by:
        why = f"{why} Found by {', '.join(by)}.".strip()
    if trails:
        why += " Another result also refers to it, or it refers to that result."
    return RetrievalOrigin(
        origin="SEARCH",
        rank=item.rank,
        fused_rank=item.fused_rank,
        score=round(item.score, 6),
        exact_match=item.exact,
        channel_ranks=item.ranks,
        channel_scores=item.scores,
        adjustments=item.adjustments,
        rerank_score=item.rerank_score,
        reference_paths=_paths(trails),
        why=why,
    )


def _linked(item: graph.Related) -> RetrievalOrigin:
    step = item.paths[0][-1]
    verb = "refers to it" if step.direction == "OUTGOING" else "is named by it"
    return RetrievalOrigin(
        origin="REFERENCE",
        score=round(item.score, 6),
        hop=item.hop,
        reference_paths=_paths(item.paths),
        why=f"A found provision {verb}: \u201c{step.reference_text}\u201d.",
    )
