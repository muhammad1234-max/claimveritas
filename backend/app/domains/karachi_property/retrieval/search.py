"""Find provisions: exact lookup, word search and meaning search, joined by rank.

Every candidate keeps the ranks and scores of each channel, so a result can always be explained.
The order is fixed for a given index and configuration.
"""

import json
import re
import time
from dataclasses import asdict, dataclass, field, replace
from functools import lru_cache

import numpy
from sqlalchemy import text
from sqlalchemy.engine import Connection, Engine

from ..legal_corpus.sources import CorpusError
from . import lexical, models, store
from .models import ModelUnavailable, fingerprint
from .query import QueryAnalysis, TitleBook, analyse
from .semantic import vector_search

MODES = ("exact", "lexical", "semantic", "hybrid")
SPECIAL_AREAS = {
    "CANTONMENTS", "CLIFTON_CANTONMENT", "DHA_KARACHI", "DHA_CITY", "PORT_LAND", "RAILWAY_LAND",
    "FEDERAL_LAND", "MDA_AREA", "LDA_AREA", "KDA_AREA",
}  # fmt: skip
# What the source registry of Phase 1B says about a law, in its own words.
EARLIER = re.compile(r"Older ")
NARROW = re.compile(r"Applies to one named")


@dataclass(frozen=True)
class RetrievalConfig:
    mode: str = "hybrid"
    lexical_method: str = "bm25"  # Or "postgres", for PostgreSQL's own ranking.
    lexical_limit: int = 50
    semantic_limit: int = 50
    rrf_k: int = 20
    lexical_weight: float = 1.0
    semantic_weight: float = 1.0
    expansion: bool = True  # Search the statute's own words as a channel of its own.
    lexical_expansion_weight: float = 1.5
    semantic_expansion_weight: float = 0.7
    fused_limit: int = 20
    top_k: int = 10
    k1: float = 1.2
    b: float = 0.75
    title_weight: float = 2.0
    priors: bool = True
    amending_factor: float = 0.6
    judgment_factor: float = 0.6
    guidance_factor: float = 0.9
    historical_factor: float = 0.5
    earlier_law_factor: float = 0.75
    narrow_law_factor: float = 0.5
    special_area_factor: float = 0.7
    area_match_factor: float = 1.4
    domain_factor: float = 1.6
    weak_text_factor: float = 0.9
    named_factor: float = 3.0
    rerank: bool = False
    rerank_pool: int = 10
    rerank_weight: float = 0.25  # Share of the final order that the reranker decides.
    references: bool = True
    reference_hops: int = 1
    reference_seeds: int = 5
    reference_limit: int = 12
    amendments: bool = True
    exact_vectors: bool = True
    ef_search: int = 400

    def __post_init__(self):
        if self.mode not in MODES:
            raise CorpusError(f"The mode must be one of {', '.join(MODES)}")
        if not 0 <= self.reference_hops <= 2 or not 0 <= self.reference_limit <= 12:
            raise CorpusError("References are followed for at most 2 steps and 12 provisions")
        if not 1 <= self.top_k <= 50 or not 1 <= self.fused_limit <= 100:
            raise CorpusError("Ask for 1 to 50 results")
        if not 1 <= self.rerank_pool <= 50:
            raise CorpusError("The reranker reads 1 to 50 candidates")

    @property
    def identity(self) -> str:
        return fingerprint(asdict(self))


@dataclass
class Candidate:
    """One provision, whatever copies of the law it was found in."""

    key: str
    unit: int  # Row in the catalogue: the copy that is shown.
    chunk: int
    score: float = 0.0
    ranks: dict[str, int] = field(default_factory=dict)
    scores: dict[str, float] = field(default_factory=dict)
    chunks: dict[str, int] = field(default_factory=dict)
    exact: str | None = None
    adjustments: dict[str, float] = field(default_factory=dict)
    copies: list[int] = field(default_factory=list)
    rerank_score: float | None = None
    fused_rank: int = 0
    rank: int = 0


@dataclass(frozen=True)
class Unit:
    revision: str
    id: str
    key: str
    kind: str
    number: str
    document: str
    instrument: str
    copy_rank: int
    candidate: bool
    context: bool
    user_evidence: bool
    quotable: bool
    ordinal: int


@dataclass
class SearchResult:
    analysis: QueryAnalysis
    config: RetrievalConfig
    candidates: list[Candidate]
    channels: dict[str, list[tuple[int, float]]]
    timing: dict[str, float]
    notices: list[str]
    facts: dict = field(default_factory=dict)  # Filled by the Phase 2B search.


class Catalogue:
    """Small facts about every instrument, provision and chunk of the active index."""

    def __init__(self, connection: Connection, run: dict):
        keys = {"d": run["dataset"], "c": run["chunking"]}
        self.instruments = {
            row["id"]: dict(row)
            for row in connection.execute(
                text("SELECT * FROM corpus_instruments WHERE dataset=:d ORDER BY id"), keys
            ).mappings()
        }
        self.parents: dict[str, str | None] = {}
        self.units: list[Unit] = []
        self.row: dict[str, int] = {}
        self.by_key: dict[str, list[int]] = {}
        self.members: dict[int, list[str]] = {}  # A provision with the clauses inside it.
        for r in connection.execute(
            text("""
SELECT p.revision,p.id,p.parent_id,p.citation_key,p.kind,p.number,d.document_id,d.instrument_id,
 d.copy_rank,p.candidate,p.context,p.user_evidence,p.quotable,p.ordinal
FROM corpus_provisions p JOIN corpus_dataset_documents d ON d.revision=p.revision AND d.dataset=:d
ORDER BY d.document_id,p.ordinal"""),
            keys,
        ):
            self.parents[r.id] = r.parent_id
            if r.kind in {"SUBSECTION", "CLAUSE"}:
                if (holder := self.unit_of(r.id)) is not None:
                    self.members[holder].append(r.id)
                continue
            unit = Unit(
                r.revision, r.id, r.citation_key, r.kind, r.number, r.document_id,
                r.instrument_id, r.copy_rank, r.candidate, r.context, r.user_evidence,
                r.quotable, r.ordinal,
            )  # fmt: skip
            self.row[r.id] = len(self.units)
            self.by_key.setdefault(unit.key, []).append(len(self.units))
            self.members[len(self.units)] = [r.id]
            self.units.append(unit)
        self.by_number: dict[tuple[str, str], list[int]] = {}
        for n, unit in enumerate(self.units):
            number = unit.number.split("~")[0].removeprefix("r").upper()
            self.by_number.setdefault((unit.instrument, number), []).append(n)
        rows = connection.execute(
            text("""
SELECT c.id, c.unit_id FROM corpus_chunks c JOIN corpus_dataset_documents d
 ON d.revision=c.revision AND d.dataset=:d WHERE c.chunking=:c ORDER BY c.id"""),
            keys,
        ).all()
        self.chunk_ids = numpy.array([r[0] for r in rows], dtype=numpy.int64)
        self.chunk_unit = numpy.array([self.unit_of(r[1]) for r in rows], dtype=numpy.int32)
        self.first_chunk: dict[int, int] = {}
        for chunk, unit in zip(self.chunk_ids, self.chunk_unit, strict=True):
            self.first_chunk.setdefault(int(unit), int(chunk))
        allowed = numpy.array([u.candidate for u in self.units], dtype=bool)
        self.allowed = allowed[self.chunk_unit] if len(rows) else numpy.zeros(0, dtype=bool)

    def unit_of(self, provision_id: str) -> int | None:
        """The section, regulation or paragraph that holds a clause."""
        seen = set()
        while provision_id and provision_id not in self.row:
            if provision_id in seen:
                return None
            seen.add(provision_id)
            provision_id = self.parents.get(provision_id)
        return self.row.get(provision_id) if provision_id else None

    def unit_for_chunk(self, chunk: int) -> int:
        return int(self.chunk_unit[numpy.searchsorted(self.chunk_ids, chunk)])

    def best_copy(self, key: str) -> int | None:
        rows = [n for n in self.by_key.get(key, []) if self.units[n].candidate]
        return min(rows, key=self.preference) if rows else None

    def preference(self, n: int):
        """A well-read copy comes before a scan. Then the registry's own order decides."""
        unit = self.units[n]
        return (not unit.user_evidence, not unit.quotable, unit.copy_rank, "~" in unit.id, unit.id)


class Retriever:
    """Search over the active index. Build it once and use it for many queries."""

    def __init__(self, engine: Engine, embedder=None, reranker=None, *, cache=lexical.CACHE):
        self.engine, self.embedder, self.reranker = engine, embedder, reranker
        self.cache = cache
        with engine.connect() as connection:
            self.run = store.active_run(connection)
            self.catalogue = Catalogue(connection, self.run)
            self.bm25 = lexical.Bm25.load(
                connection, self.run["dataset"], self.run["chunking"], cache
            )
        self.titles = TitleBook(self.catalogue.instruments.values())
        if embedder is not None and self.run["profile"]:
            if fingerprint(embedder.profile) != self.run["profile"]:
                raise CorpusError(
                    "The model is not the one that built this index. Vectors of two models "
                    "cannot be compared."
                )
        self._vector = lru_cache(maxsize=256)(self._embed)

    def _embed(self, words: str):
        return self.embedder.queries([words])[0]

    def can_search_meaning(self) -> str | None:
        """None when meaning search works, or the reason why it does not."""
        if not self.run["profile"]:
            return "The active index has no vectors, so only exact and word search ran."
        if self.embedder is None:
            return "No embedding model is loaded, so only exact and word search ran."
        return None

    # Channels

    def exact(self, analysis: QueryAnalysis) -> list[tuple[int, str]]:
        """Provisions that the query names by instrument and number. Numbers must be equal."""
        found = []
        for named in analysis.instruments:
            for wanted in analysis.identifiers:
                rows = [
                    n
                    for n in self.catalogue.by_number.get((named.id, wanted.number.upper()), [])
                    if self.catalogue.units[n].kind in wanted.kinds
                ]
                if wanted.kinds == ("ORDER_RULE",):
                    key = f"{named.id}:o{wanted.number.replace('.', '.r')}"
                    rows = self.catalogue.by_key.get(key, [])
                keys = dict.fromkeys(self.catalogue.units[n].key for n in rows)
                found += [
                    (best, "INSTRUMENT_AND_NUMBER")
                    for key in keys
                    if (best := self.catalogue.best_copy(key)) is not None
                ]
        return sorted(set(found), key=lambda x: self._exact_order(x[0]))

    def _exact_order(self, n: int):
        unit = self.catalogue.units[n]
        row = self.catalogue.instruments[unit.instrument]
        return (row["territory"] == "PAKISTAN", -row["priority"], unit.key)

    def _lexical(self, connection, words: str, config, limit) -> list[tuple[int, float]]:
        stems = lexical.stems(connection, words)
        if config.lexical_method == "postgres":
            return lexical.postgres_search(
                connection, self.run["dataset"], self.run["chunking"], stems, limit
            )
        return self.bm25.search(
            stems,
            limit,
            k1=config.k1,
            b=config.b,
            title_weight=config.title_weight,
            allowed=self.catalogue.allowed,
        )

    def _semantic(self, connection, words: str, config, limit) -> list[tuple[int, float]]:
        return vector_search(
            connection,
            self.run["dataset"],
            self.run["chunking"],
            self.run["profile"],
            self.run["dimensions"],
            self._vector(words),
            limit,
            exact=config.exact_vectors,
            ef_search=config.ef_search,
        )

    def channels(self, analysis, config, timing, notices) -> dict[str, list[tuple[int, float]]]:
        # Chunks of one long section can fill a list, so more chunks than provisions are read.
        lists: dict[str, list[tuple[int, float]]] = {}
        words = config.mode in {"lexical", "hybrid"}
        meaning = config.mode in {"semantic", "hybrid"}
        why_not = self.can_search_meaning() if meaning else None
        if meaning and not why_not:
            try:
                self._vector(analysis.query)
            except Exception as error:  # A damaged model or too little memory.
                why_not = f"The embedding model failed ({type(error).__name__}). Word search ran."
        if why_not:
            if config.mode == "semantic":
                raise ModelUnavailable(why_not)
            notices.append(why_not)
            meaning = False
        expansion = analysis.expansion if config.expansion else ""
        with self.engine.connect() as connection:
            if words:
                started = time.perf_counter()
                limit = config.lexical_limit * 3
                lists["lexical"] = self._lexical(connection, analysis.normalized, config, limit)
                if expansion:
                    lists["lexical_expansion"] = self._lexical(connection, expansion, config, limit)
                phrases = re.findall(r"[\"\u201c]([^\"\u201d]{4,200})[\"\u201d]", analysis.query)
                for phrase in phrases[:2]:
                    lists["phrase"] = lists.get("phrase", []) + lexical.phrase_search(
                        connection, self.run["dataset"], self.run["chunking"], phrase, limit
                    )
                timing["lexical_ms"] = _ms(started)
            if meaning:
                started = time.perf_counter()
                limit = config.semantic_limit * 3
                lists["semantic"] = self._semantic(connection, analysis.query, config, limit)
                if expansion:
                    lists["semantic_expansion"] = self._semantic(
                        connection, expansion, config, limit
                    )
                timing["semantic_ms"] = _ms(started)
        return lists

    # Joining

    def fuse(self, analysis, config, lists) -> list[Candidate]:
        """Reciprocal rank fusion over provisions. Copies of one law count once in each list."""
        weights = {
            "lexical": (config.lexical_weight, config.lexical_limit),
            "lexical_expansion": (config.lexical_expansion_weight, config.lexical_limit),
            "phrase": (2.0, config.lexical_limit),
            "semantic": (config.semantic_weight, config.semantic_limit),
            "semantic_expansion": (config.semantic_expansion_weight, config.semantic_limit),
        }
        found: dict[str, Candidate] = {}
        for channel, hits in lists.items():
            weight, limit = weights[channel]
            seen: dict[str, int] = {}
            for chunk, score in hits:
                n = self.catalogue.unit_for_chunk(chunk)
                key = self.catalogue.units[n].key
                if key not in seen and len(seen) >= limit:
                    continue
                item = found.setdefault(key, Candidate(key, n, chunk))
                if n not in item.copies:
                    item.copies.append(n)
                if key in seen:
                    continue
                seen[key] = rank = len(seen) + 1
                item.ranks[channel], item.scores[channel] = rank, round(score, 4)
                item.chunks[channel] = chunk
                item.score += weight / (config.rrf_k + rank)
        for item in found.values():
            self._choose_copy(item, lists)
            if config.priors:
                item.adjustments = self.adjustments(item, analysis, config)
                for factor in item.adjustments.values():
                    item.score *= factor
        return sorted(found.values(), key=self._order)

    def _choose_copy(self, item: Candidate, lists) -> None:
        """Show the best copy that matched, with the chunk that matched in that copy."""
        item.copies.sort(key=self.catalogue.preference)
        item.unit = item.copies[0]
        for channel in ("lexical", "semantic", "phrase", "lexical_expansion", "semantic_expansion"):
            for chunk, _ in lists.get(channel, []) if channel in item.ranks else []:
                if self.catalogue.unit_for_chunk(chunk) == item.unit:
                    item.chunk = chunk
                    return

    def _order(self, item: Candidate):
        return (-round(item.score, 12), item.key)

    def adjustments(self, item, analysis: QueryAnalysis, config) -> dict[str, float]:
        """Small, named changes of rank. Each one is reported with the result."""
        unit = self.catalogue.units[item.unit]
        row = self.catalogue.instruments[unit.instrument]
        found: dict[str, float] = {}
        if row["role"] == "AMENDING" and not analysis.about_amendments:
            found["amending_law"] = config.amending_factor
        elif row["role"] == "JUDGMENT":
            found["judgment"] = config.judgment_factor
        elif row["role"] == "GUIDANCE":
            found["guidance"] = config.guidance_factor
        if row["applicability"] == "HISTORICAL" and not analysis.historical_year:
            found["historical"] = config.historical_factor
        elif row["applicability"] == "HISTORICAL":
            found["historical_asked"] = 1 / config.historical_factor
        named = any(row["id"] == n.id for n in analysis.instruments)
        if not named and EARLIER.match(row["note"] or ""):
            found["earlier_law"] = config.earlier_law_factor
        if not named and NARROW.search(row["note"] or ""):
            found["narrow_law"] = config.narrow_law_factor
        if row["territory"] in analysis.territories:
            found["area_named"] = config.area_match_factor
        elif row["territory"] in SPECIAL_AREAS:
            found["other_area"] = config.special_area_factor
        if set(row["domains"]) & set(analysis.domains):
            found["legal_area"] = config.domain_factor
        if named:
            found["named_law"] = config.named_factor
        if not unit.user_evidence:
            found["weak_scan"] = config.weak_text_factor
        return {name: factor for name, factor in found.items() if factor != 1}

    def rerank(self, analysis, config, items, timing, notices) -> list[Candidate]:
        """Let a cross-encoder reorder the first results. Without it the fused order stays."""
        if self.reranker is None:
            notices.append("No reranking model is loaded. The fused order was kept.")
            return items
        started = time.perf_counter()
        pool = [x for x in items if not x.exact][: config.rerank_pool]
        rest = [x for x in items if x not in pool and not x.exact]
        words = analysis.query
        if analysis.language != "en" and analysis.expansion:
            words = analysis.expansion  # The reranker reads English only.
        texts = self.chunk_texts([x.chunk for x in pool])
        try:
            scores = self.reranker.scores(words, [texts[x.chunk] for x in pool])
        except Exception as error:  # A damaged model or too little memory.
            notices.append(
                f"The reranker did not run ({type(error).__name__}). The fused order was kept."
            )
            return items
        for item, score in zip(pool, scores, strict=True):
            item.rerank_score = round(score, 4)
        by_model = sorted(pool, key=lambda x: (-x.rerank_score, x.key))
        place = {x.key: n for n, x in enumerate(by_model, 1)}
        share, k = config.rerank_weight, 10
        pool.sort(
            key=lambda x: (
                -((1 - share) / (k + x.fused_rank) + share / (k + place[x.key])),
                x.key,
            )
        )
        timing["rerank_ms"] = _ms(started)
        return [x for x in items if x.exact] + pool + rest

    def chunk_texts(self, chunks: list[int]) -> dict[int, str]:
        with self.engine.connect() as connection:
            return {
                row[0]: f"{row[1]}\n{row[2]}"
                for row in connection.execute(
                    text(
                        "SELECT id, context_prefix, search_text FROM corpus_chunks "
                        "WHERE id = ANY(:i)"
                    ),
                    {"i": chunks},
                )
            }

    def search(self, query: str, config: RetrievalConfig | None = None) -> SearchResult:
        config = config or RetrievalConfig()
        query = re.sub(r"\s+", " ", query).strip()
        if not query or len(query) > 1000:
            raise CorpusError("A query needs 1 to 1000 characters")
        started = time.perf_counter()
        timing: dict[str, float] = {}
        notices: list[str] = []
        analysis = analyse(query, self.titles)
        timing["analysis_ms"] = _ms(started)
        at = time.perf_counter()
        exact = self.exact(analysis)
        timing["exact_ms"] = _ms(at)
        lists = self.channels(analysis, config, timing, notices) if config.mode != "exact" else {}
        at = time.perf_counter()
        items = self.fuse(analysis, config, lists)
        items = self._put_exact_first(exact, items)
        timing["fusion_ms"] = _ms(at)
        for n, item in enumerate(items, 1):
            item.fused_rank = n
        items = items[: max(config.fused_limit, config.rerank_pool if config.rerank else 0)]
        if config.rerank and config.mode != "exact":
            items = self.rerank(analysis, config, items, timing, notices)
        items = items[: config.fused_limit]
        for n, item in enumerate(items, 1):
            item.rank = n
        timing["search_ms"] = _ms(started)
        return SearchResult(analysis, config, items, lists, timing, notices)

    def _put_exact_first(self, exact, items: list[Candidate]) -> list[Candidate]:
        byname = {x.key: x for x in items}
        first = []
        for n, basis in exact:
            key = self.catalogue.units[n].key
            item = byname.get(key) or Candidate(
                key, n, self.catalogue.first_chunk.get(n, 0), copies=[n]
            )
            if n != item.unit:
                item.unit, item.chunk = n, self.catalogue.first_chunk.get(n, item.chunk)
            item.exact = basis
            first.append(item)
        return first + [x for x in items if not x.exact]

    def configuration(self, config: RetrievalConfig) -> dict:
        """What really ran, for the evidence package and the benchmark."""
        return {
            **asdict(config),
            "configuration_id": config.identity[:16],
            "dataset": self.run["dataset"],
            "dataset_version": self.run["version"],
            "chunking": self.run["chunk_config"],
            "embedding_model": self.run["model"] if self.can_search_meaning() is None else None,
            "embedding_profile": self.run["profile"],
            "reranking_model": self.reranker.name if config.rerank and self.reranker else None,
        }


def _ms(started: float) -> float:
    return round((time.perf_counter() - started) * 1000, 1)


def open_retriever(engine: Engine, *, reranker: bool = False, threads: int = 4) -> Retriever:
    """The active index with the model that built it. A missing model leaves word search."""
    with engine.connect() as connection:
        run = store.active_run(connection)
    embedder = scorer = None
    built_with = models.spec_for(run["profile_config"]) if run["profile"] else None
    if built_with and models.is_prepared(built_with):
        embedder = models.LocalEmbedder(built_with, threads=threads)
    spec = models.spec(models.DEFAULT_RERANKER)
    if reranker and models.is_prepared(spec):
        scorer = models.LocalReranker(spec, threads=threads)
    return Retriever(engine, embedder, scorer)


def with_changes(config: RetrievalConfig, changes: dict) -> RetrievalConfig:
    return replace(config, **changes)


def describe(config: RetrievalConfig) -> str:
    return json.dumps(asdict(config), sort_keys=True)
