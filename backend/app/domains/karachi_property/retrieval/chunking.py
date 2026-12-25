"""Cut provisions into search chunks along their own structure.

Five texts are kept apart: the original words (offsets into the stored text), the searchable
text (page furniture and editors' notes left out), the context prefix that we write, the
embedding input (prefix and searchable text), and the quotation, which is always taken from the
original. A chunk can never run past the token limit: a longer unit is cut at its clauses, then
at sentences, then at words, and every cut keeps its offsets.
"""

import hashlib
import re
from bisect import bisect_left
from collections.abc import Callable
from dataclasses import asdict, dataclass

from ..legal_corpus.normalization import normalize, running_lines
from ..legal_corpus.provenance import Corpus
from .models import fingerprint

VERSION = 2
NAMES = {
    "SECTION": "Section",
    "ARTICLE": "Article",
    "RULE": "Rule",
    "REGULATION": "Regulation",
    "PARAGRAPH": "Paragraph",
    "SCHEDULE": "Schedule",
    "SCHEDULE_ITEM": "Schedule entry",
    "ORDER": "Order",
    "PAGE": "Page",
}
SENTENCE = re.compile(r"(?<=[.;:])\s+(?=[A-Z(\u201c\"])|\n\s*(?=Provided|Explanation|\(\w{1,4}\))")
PROVISO = re.compile(r"\s*(?:Provided|Explanation|Exception|Illustration)\b", re.I)


@dataclass(frozen=True)
class ChunkConfig:
    max_tokens: int = 256
    prefix_tokens: int = 72
    strategy: str = "packed"  # "packed" joins short neighbours, "leaf" keeps each clause alone.
    context: bool = True

    @property
    def identity(self) -> str:
        return fingerprint({"version": VERSION, **asdict(self)})


@dataclass(frozen=True)
class Chunk:
    document_id: str
    ordinal: int
    provision_id: str  # The smallest provision that holds the whole chunk.
    unit_id: str  # The section, regulation or paragraph it belongs to.
    member_ids: tuple[str, ...]
    start: int
    end: int
    token_count: int
    prefix: str
    text: str

    @property
    def embedding_input(self) -> str:
        return f"{self.prefix}\n{self.text}" if self.prefix else self.text

    @property
    def input_sha256(self) -> str:
        return hashlib.sha256(self.embedding_input.encode("utf-8")).hexdigest()


def searchable(text: str, furniture=frozenset()) -> str:
    """Words joined over line breaks, without running titles. Never used as a quotation."""
    return normalize(re.sub(r"([a-z])-[ \t]*\n[ \t]*([a-z])", r"\1\2", text), furniture)


class DocumentChunker:
    def __init__(self, corpus: Corpus, document_id: str, config: ChunkConfig, count: Callable):
        self.corpus, self.config, self.count_many = corpus, config, count
        self.document_id = document_id
        self.text = corpus.text(document_id)
        self.furniture = running_lines(corpus.pages(document_id))
        self.rows = corpus.by_document[document_id]
        self.byid = {p.id: p for p in self.rows}
        self.instrument = corpus.instruments[corpus.sources[document_id].instrument_id]
        self.notes = sorted(corpus.notes.get(document_id, []))
        self.children: dict[str, list] = {}
        for item in self.rows:
            if item.parent_id and self.inside(item, self.byid[item.parent_id]):
                self.children.setdefault(item.parent_id, []).append(item)
        self.failures: list[dict] = []

    @staticmethod
    def inside(item, parent) -> bool:
        return parent.start <= item.start and item.end <= parent.end

    def clean(self, start: int, end: int) -> str:
        """Searchable words of a span. Editors' notes are cut out, and stay in corpus_notes."""
        parts, at = [], start
        index = max(0, bisect_left(self.notes, (start, 0)) - 1)
        for a, b in self.notes[index:]:
            if a >= end:
                break
            if b > at:
                parts.append(self.text[at : max(at, a)])
                at = b
        parts.append(self.text[at:end] if at < end else "")
        return searchable("\n".join(parts), self.furniture)

    def count(self, text: str) -> int:
        return self.count_many([text])[0]

    def fit(self, text: str, limit: int) -> str:
        words = text.split()
        while words and self.count(" ".join(words)) > limit:
            words = words[: int(len(words) * 0.85)]
        return " ".join(words)

    def prefix(self, unit) -> str:
        if not self.config.context:
            return ""
        title = self.instrument.title
        if self.instrument.year and str(self.instrument.year) not in title:
            title += f", {self.instrument.year}"
        number = unit.number.split("~")[0].removeprefix("r")
        name = f"{NAMES.get(unit.kind, unit.kind.title())} {number}"
        parts = [title, *unit.path[:1], f"{name}. {unit.heading}" if unit.heading else name]
        if unit.kind == "REGULATION" and unit.parent_id:
            parent = self.byid[unit.parent_id]
            if parent.heading and parent.heading != unit.heading:
                parts.insert(-1, parent.heading)
        elif unit.parent_id and self.byid[unit.parent_id].heading:
            parts.insert(-1, self.byid[unit.parent_id].heading)
        return self.fit(
            " | ".join(re.sub(r"\s+", " ", p) for p in parts), self.config.prefix_tokens
        )

    def units(self):
        """Provisions that are not held inside another one. Containers such as a schedule or an
        order hand over to the entries inside them."""
        for item in self.rows:
            parent = self.byid.get(item.parent_id) if item.parent_id else None
            container = item.kind in {"SCHEDULE", "ORDER"} and item.id in self.children
            if container:
                first = self.children[item.id][0].start
                if self.text[item.start : first].strip():
                    yield item, item.start, first
            elif (
                parent is None
                or parent.kind in {"SCHEDULE", "ORDER"}
                or not self.inside(item, parent)
            ):
                yield item, item.start, item.end

    def pieces(self, item, start: int, end: int) -> list[tuple[int, int, str]]:
        """Neighbouring spans that cover the unit, each named after its own clause."""
        inner = self.children.get(item.id, [])
        if not inner:
            return [(start, end, item.id)]
        found, at = [], start
        for child in inner:
            if child.start > at:
                found.append((at, child.start, item.id))
            found.append((max(at, child.start), child.end, child.id))
            at = max(at, child.end)
        if at < end:
            found.append((at, end, item.id))
        return [row for row in found if self.text[row[0] : row[1]].strip()]

    def cut(self, start: int, end: int, limit: int) -> list[tuple[int, int]]:
        """Cut a long span at sentences, and at words if one sentence is still too long."""
        marks = [m.end() for m in SENTENCE.finditer(self.text, start, end)]
        edges = [start, *[m for m in marks if start < m < end], end]
        spans = [(a, b) for a, b in zip(edges, edges[1:], strict=False) if b > a]
        sizes = self.count_many([self.clean(a, b) for a, b in spans])
        fine = []
        for (a, b), size in zip(spans, sizes, strict=True):
            while size > limit:
                room = max(1, int((b - a) * limit / size * 0.8))
                space = self.text.rfind(" ", a + 1, a + room)
                line = self.text.rfind("\n", a + 1, a + room)
                stop = max(space, line)
                stop = stop + 1 if stop > a else a + room
                fine.append((a, stop, self.count(self.clean(a, stop))))
                a, size = stop, self.count(self.clean(stop, b))
            fine.append((a, b, size))
        joined: list[list[int]] = []
        for a, b, size in fine:
            if joined and joined[-1][2] + size <= limit:
                joined[-1][1], joined[-1][2] = b, joined[-1][2] + size
            else:
                joined.append([a, b, size])
        return [(a, b) for a, b, _ in joined]

    def split(self, item, start, end, limit) -> list[tuple[int, int, str]]:
        """Spans of at most `limit` tokens, following clauses first."""
        if self.count(self.clean(start, end)) <= limit:
            return [(start, end, item.id)]
        rows = []
        for a, b, owner in self.pieces(item, start, end):
            if owner != item.id:
                rows += self.split(self.byid[owner], a, b, limit)
            else:
                rows += [(x, y, owner) for x, y in self.cut(a, b, limit)]
        return rows if self.config.strategy == "leaf" else self.pack(item, rows, limit)

    def pack(self, item, rows, limit):
        """Join neighbours while they fit, so a proviso stays with the words it limits."""
        sizes = self.count_many([self.clean(a, b) for a, b, _ in rows])
        out: list[list] = []
        for (a, b, owner), size in zip(rows, sizes, strict=True):
            if out and out[-1][3] + size <= limit:
                same = out[-1][2] == owner
                out[-1] = [out[-1][0], b, owner if same else item.id, out[-1][3] + size]
            else:
                out.append([a, b, owner, size])
        return [(a, b, owner) for a, b, owner, _ in out]

    def lead(self, unit, start: int, first_end: int) -> str:
        """Opening words of the section, for later chunks that would not make sense alone."""
        words = self.clean(unit.start, first_end).split()[:28]
        return " ".join(words)

    def build(self) -> list[Chunk]:
        chunks = []
        for unit, start, end in self.units():
            allowed = self.corpus.eligibility[unit.id]
            if not allowed.indexable:
                continue
            prefix = self.prefix(unit)
            special = self.count("")
            room = self.config.max_tokens - (self.count(prefix) - special) - 4
            spans = self.split(unit, start, end, room)
            if len(spans) > 1 and self.config.context:
                room -= 48
                spans = self.split(unit, start, end, room)
            queue = [(index, span) for index, span in enumerate(spans)][::-1]
            while queue:
                index, (a, b, owner) = queue.pop()
                text = self.clean(a, b)
                if not re.search(r"\w", text):
                    self.failures.append({"unit": unit.id, "start": a, "reason": "NO_WORDS"})
                    continue
                own = prefix
                if index and self.config.context:
                    lead = self.fit(self.lead(unit, start, min(spans[0][1], end)), 44)
                    own = f"{prefix} | Opening words: {lead}" if lead else prefix
                members = [
                    p.id
                    for p in self.inner(unit)
                    if p.start < b and p.end > a and (p.start >= a or p.id in (owner, unit.id))
                ]
                chunk = Chunk(
                    self.document_id,
                    len(chunks),
                    owner,
                    unit.id,
                    tuple(dict.fromkeys([unit.id, owner, *members])),
                    a,
                    b,
                    0,
                    own,
                    text,
                )
                size = self.count(chunk.embedding_input)
                if size > self.config.max_tokens:
                    # Never shortened in silence: the prefix gives way first, then it is reported.
                    chunk = Chunk(**{**vars(chunk), "prefix": prefix})
                    size = self.count(chunk.embedding_input)
                    if size > self.config.max_tokens:
                        middle = self.text.rfind(" ", a + 1, (a + b) // 2) + 1 or (a + b) // 2
                        if a < middle < b:
                            queue += [(index, (middle, b, owner)), (index, (a, middle, owner))]
                        else:
                            row = {"unit": unit.id, "start": a, "reason": "TOO_LONG"}
                            self.failures.append(row)
                        continue
                chunks.append(Chunk(**{**vars(chunk), "token_count": size}))
        return chunks

    def inner(self, unit):
        yield unit
        for child in self.children.get(unit.id, []):
            if unit.kind not in {"SCHEDULE", "ORDER"}:
                yield from self.inner(child)
