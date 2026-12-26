"""The Phase 2B search: every provision gets a score from several independent signals.

Phase 2A joined short lists by rank and leaned on a hand-written list of legal phrases. Here the
question's own words, a general dictionary, the topic list, the references inside the laws and
the kind of law each give one signal. A linear rule with fixed, published weights adds them up,
so each result can be explained. Phase 2A stays available: a `RetrievalConfig` runs it unchanged.
"""

import json
import re
import time
from collections.abc import Mapping
from dataclasses import dataclass, replace
from pathlib import Path

import numpy
from sqlalchemy import text

from ..legal_corpus.sources import CorpusError
from . import jurisdiction, lexical, models, store, terminology, vocabulary
from .query import QueryAnalysis, analyse
from .search import (
    EARLIER,
    NARROW,
    Candidate,
    RetrievalConfig,
    Retriever,
    SearchResult,
    _ms,
)

ROOT = Path(__file__).resolve().parents[5]
CACHE = ROOT / "data" / "raw" / "legal_corpus" / "vectors"  # Private and ignored by Git.
FROZEN = ROOT / "data" / "karachi" / "retrieval" / "phase_2b_configuration.json"
FUSIONS = ("linear", "rrf", "rrf-by-question")
HIERARCHIES = ("none", "instrument-first", "parallel")
NOT_FOUND = -1e9
LOWEST = -3.0  # Standard score of a provision without a vector.
WORDS_TOP = 5.0  # The best word match gets this score, so words and meaning share a scale.
# Channel names of the evidence package. The first two are the question as it was written.
CHANNELS = (
    "semantic", "lexical", "semantic_general", "lexical_general", "semantic_expansion",
    "lexical_expansion", "semantic_plan", "lexical_plan",
)  # fmt: skip
PRIORS = (
    "amending", "judgment", "guidance", "older", "named", "area", "topic", "referred_to",
)  # fmt: skip
# Starting point. The frozen file holds the weights that were fitted on development questions.
WEIGHTS = {
    "semantic": 1.0, "lexical": 0.4, "semantic_general": 0.1, "lexical_general": 0.4,
    "semantic_expansion": 0.0, "lexical_expansion": 0.3, "semantic_plan": 0.5,
    "lexical_plan": 0.4, "amending": -0.5, "judgment": -1.1, "guidance": -0.3, "older": -1.5,
    "named": 2.0, "area": 1.6, "topic": 1.2, "referred_to": 0.9,
}  # fmt: skip


@dataclass(frozen=True)
class GeneralConfig(RetrievalConfig):
    fusion: str = "linear"
    weights: tuple[tuple[str, float], ...] = tuple(WEIGHTS.items())
    general_words: bool = True  # The dictionary of ordinary and Urdu words.
    topic_list: str = "cleaned"  # The hand-written list of Phase 2A: none, cleaned or full.
    jurisdiction: bool = True
    planner: bool = False
    hierarchy: str = "none"
    instruments: int = 10  # How many laws the first step keeps.
    most_per_law: int = 0  # Results of one law among the first ten. 0 means no limit.
    preserve: int = 0  # The first results of each single channel that always reach the pool.
    rerank: bool = True
    rerank_pool: int = 10
    rerank_weight: float = 0.5
    neighbours: int = 2  # Provisions before and after the first three results, for reading.
    general_version: int = 1

    def __post_init__(self):
        super().__post_init__()
        if self.fusion not in FUSIONS or self.hierarchy not in HIERARCHIES:
            raise CorpusError("Unknown kind of fusion or hierarchy")
        if self.topic_list not in terminology.CHOICES:
            raise CorpusError("Unknown choice of topic list")
        if unknown := {n for n, _ in self.weights} - {*CHANNELS, *PRIORS}:
            raise CorpusError(f"Unknown weights: {', '.join(sorted(unknown))}")
        if not 1 <= self.instruments <= 50 or not 0 <= self.preserve <= 5:
            raise CorpusError("The first step keeps 1 to 50 laws")
        if not 0 <= self.neighbours <= 3:
            raise CorpusError("At most 3 provisions on each side are added")

    def with_weights(self, weights: Mapping[str, float]) -> "GeneralConfig":
        return replace(self, weights=tuple(sorted(weights.items())))


def recommended(file: Path = FROZEN) -> GeneralConfig:
    """The frozen Phase 2B settings, or the starting point before they were frozen."""
    if not file.exists():
        return GeneralConfig()
    kept = json.loads(file.read_text(encoding="utf-8"))["configuration"]
    return GeneralConfig(**{**kept, "weights": tuple(tuple(x) for x in kept["weights"])})


class GeneralRetriever(Retriever):
    """Runs both generations over one index. The type of the configuration decides."""

    def __init__(self, engine, embedder=None, reranker=None, *, cache=lexical.CACHE,
                 vectors: Path | None = CACHE, planner=None):  # fmt: skip
        super().__init__(engine, embedder, reranker, cache=cache)
        self.planner = planner
        catalogue = self.catalogue
        self.keys = sorted({u.key for u in catalogue.units})
        place = {key: n for n, key in enumerate(self.keys)}
        self.place = place
        rows = numpy.array([place[u.key] for u in catalogue.units], dtype=numpy.int32)
        self.chunk_key = (
            rows[catalogue.chunk_unit] if len(rows) else numpy.zeros(0, dtype=numpy.int32)
        )
        self.laws = sorted({u.instrument for u in catalogue.units})
        law_at = {law: n for n, law in enumerate(self.laws)}
        self.key_law = numpy.zeros(len(self.keys), dtype=numpy.int32)
        for unit in catalogue.units:
            self.key_law[place[unit.key]] = law_at[unit.instrument]
        self.best = [catalogue.best_copy(key) for key in self.keys]
        self.open = numpy.array([b is not None for b in self.best], dtype=bool)
        # The words of the laws, so that an English word is never read as a Roman Urdu one.
        counts = numpy.diff(self.bm25.starts)
        self.english = frozenset(w for w, n in zip(self.bm25.words, counts, strict=True) if n >= 5)
        with engine.connect() as connection:
            self.vectors = self._vectors(connection, vectors)
            self.referred = self._references(connection)
        self.fixed = self._law_signals()

    def _vectors(self, connection, cache: Path | None):
        """All chunk vectors in one array, in the order of the catalogue."""
        ids = self.catalogue.chunk_ids
        if not self.run["profile"] or not len(ids):
            return None
        name = "-".join(x[:16] for x in (self.run["dataset"], self.run["chunking"],
                                         self.run["profile"]))  # fmt: skip
        file = cache / f"{name}.npz" if cache else None
        if file and file.exists():
            with numpy.load(file, allow_pickle=False) as kept:
                if numpy.array_equal(kept["ids"], ids):
                    return kept["vectors"]
        found = numpy.zeros((len(ids), self.run["dimensions"]), dtype=numpy.float32)
        for chunk, words in connection.execution_options(stream_results=True).execute(
            text(
                "SELECT c.id, e.embedding::text FROM corpus_chunks c "
                "JOIN corpus_dataset_documents d ON d.revision=c.revision AND d.dataset=:d "
                "JOIN corpus_embeddings e ON e.input_sha256=c.input_sha256 AND e.profile=:p "
                "WHERE c.chunking=:c"
            ),
            {"d": self.run["dataset"], "p": self.run["profile"], "c": self.run["chunking"]},
        ):
            found[numpy.searchsorted(ids, chunk)] = json.loads(words)
        if file:
            cache.mkdir(parents=True, exist_ok=True)
            partial = file.with_suffix(".tmp.npz")
            numpy.savez(partial, ids=ids, vectors=found)
            partial.replace(file)
        return found

    def _references(self, connection):
        """How often other provisions refer to each one. Counted from the corpus, not judged."""
        found = numpy.zeros(len(self.keys))
        for key, count in connection.execute(
            text(
                "SELECT p.citation_key, count(*) FROM corpus_references r "
                "JOIN corpus_provisions p ON p.id=r.target_id "
                "JOIN corpus_dataset_documents d ON d.revision=p.revision AND d.dataset=:d "
                "WHERE r.dataset=:d AND r.resolution='RESOLVED' GROUP BY 1"
            ),
            {"d": self.run["dataset"]},
        ):
            if key in self.place:
                found[self.place[key]] = count
        return numpy.log1p(found)

    def _law_signals(self) -> dict[str, numpy.ndarray]:
        rows = [self.catalogue.instruments[law] for law in self.laws]

        def spread(values):
            return numpy.array(values, dtype=numpy.float64)[self.key_law]

        return {
            "amending": spread([r["role"] == "AMENDING" for r in rows]),
            "judgment": spread([r["role"] == "JUDGMENT" for r in rows]),
            "guidance": spread([r["role"] == "GUIDANCE" for r in rows]),
            "historical": spread([r["applicability"] == "HISTORICAL" for r in rows]),
            "earlier": spread(
                [bool(EARLIER.match(r["note"] or "") or NARROW.search(r["note"] or ""))
                 for r in rows]
            ),
        }  # fmt: skip

    # Signals

    def _to_keys(self, chunk_scores, empty: float):
        found = numpy.full(len(self.keys), empty)
        allowed = self.catalogue.allowed
        numpy.maximum.at(found, self.chunk_key[allowed], chunk_scores[allowed])
        return found

    def _word_scores(self, connection, words: str, config):
        return self.bm25.scores(
            lexical.stems(connection, words), k1=config.k1, b=config.b,
            title_weight=config.title_weight, allowed=self.catalogue.allowed,
        )  # fmt: skip

    def _signal(self, chunk_scores, meaning: bool):
        """One comparable score for each provision."""
        if not meaning:
            found = self._to_keys(chunk_scores, 0.0)
            return found / (found.max() + 1e-9) * WORDS_TOP
        found = self._to_keys(chunk_scores, -1.0)
        has = found > -1
        if not has.any():
            return numpy.full(len(found), LOWEST)
        return numpy.where(has, (found - found[has].mean()) / (found[has].std() + 1e-9), LOWEST)

    def variants(self, analysis: QueryAnalysis, config, plan=None) -> dict[str, list[str]]:
        """The texts to search, by family. Paraphrases share a family and never add up."""
        found = {"": [analysis.normalized]}
        if config.general_words:
            words = vocabulary.restate(analysis.normalized, analysis.language, self.english)
            if words:
                found["general"] = [words]
        if config.expansion and analysis.expansion:
            found["expansion"] = [analysis.expansion]
        if plan is not None:
            texts = [plan.plan.english_search, *plan.plan.search_queries]
            found["plan"] = list(dict.fromkeys(texts))[:5]
        return found

    def _measure(self, connection, variants, analysis, config, meaning):
        """Signals over provisions, and the raw chunk scores behind them."""
        signals, raw = {}, {}
        weights = dict(config.weights)

        def used(channel):  # A signal without weight costs time and changes nothing.
            return config.fusion != "linear" or weights.get(channel, 0) != 0

        for family, texts in variants.items():
            name = f"_{family}" if family else ""
            if config.mode in {"lexical", "hybrid"} and used(f"lexical{name}"):
                scores = [self._word_scores(connection, t, config) for t in texts]
                best = numpy.maximum.reduce(scores)
                raw[f"lexical{name}"], signals[f"lexical{name}"] = best, self._signal(best, False)
            if meaning and used(f"semantic{name}"):
                asked = [analysis.query] if not family else texts
                scores = [self.vectors @ numpy.asarray(self._vector(t)) for t in asked]
                best = numpy.maximum.reduce(scores)
                raw[f"semantic{name}"] = best
                signals[f"semantic{name}"] = self._signal(best, True)
        return signals, raw

    def _context(self, analysis, area, config) -> dict[str, numpy.ndarray]:
        """What is known about each law before its words are read."""
        rows = [self.catalogue.instruments[law] for law in self.laws]
        named = {n.id for n in analysis.instruments}
        is_named = numpy.array([law in named for law in self.laws], dtype=float)[self.key_law]
        fixed = self.fixed
        historical = numpy.zeros(len(self.keys)) if analysis.historical_year else fixed[
            "historical"
        ]  # fmt: skip
        found = {
            "amending": numpy.zeros(len(self.keys))
            if analysis.about_amendments
            else fixed["amending"],
            "judgment": fixed["judgment"],
            "guidance": fixed["guidance"],
            "older": numpy.maximum(historical, fixed["earlier"]) * (1 - is_named),
            "named": is_named,
            "referred_to": self.referred,
        }
        if analysis.domains:
            letters = set(analysis.domains)
            found["topic"] = numpy.array(
                [bool(set(r["domains"]) & letters) for r in rows], dtype=float
            )[self.key_law]
        if config.jurisdiction:
            own = jurisdiction.own_subjects(area, rows)
            found["area"] = numpy.log(
                numpy.array([jurisdiction.factor(area, r, own) for r in rows])
            )[self.key_law]
        return found

    # Search

    def search(self, query: str, config=None, *, established: tuple[str, ...] = ()):
        config = config if config is not None else recommended()
        if not isinstance(config, GeneralConfig):
            return super().search(query, config)
        query = re.sub(r"\s+", " ", query).strip()
        if not query or len(query) > 1000:
            raise CorpusError("A query needs 1 to 1000 characters")
        started = time.perf_counter()
        timing, notices = {}, []
        analysis = analyse(query, self.titles, terminology.concepts(config.topic_list))
        if analysis.language == "en" and vocabulary.is_roman_urdu(analysis.normalized):
            analysis = replace(analysis, language="roman-ur")
        area = jurisdiction.resolve(query, established)
        exact = self.exact(analysis)
        timing["analysis_ms"] = _ms(started)
        plan = None
        if config.planner:
            at = time.perf_counter()
            plan = self.planner.plan(query) if self.planner else None
            if plan is None:
                notices.append("No checked plan was available. The search ran without one.")
            timing["planner_ms"] = _ms(at)
        facts = {"area": area, "plan": plan, "variants": {}, "excluded": [], "signals": {}}
        if config.mode == "exact":
            items, lists = [], {}
        else:
            items, lists = self._score(analysis, area, plan, config, timing, notices, facts)
        items = self._put_exact_first(exact, items)
        for n, item in enumerate(items, 1):
            item.fused_rank = n
        if config.rerank and config.mode != "exact" and items:
            items = self.rerank(self._for_model(analysis, facts), config, items, timing, notices)
        items = items[: config.fused_limit]
        for n, item in enumerate(items, 1):
            item.rank = n
        timing["search_ms"] = _ms(started)
        return SearchResult(analysis, config, items, lists, timing, notices, facts)

    def _for_model(self, analysis, facts) -> QueryAnalysis:
        """The reranker reads English, so an Urdu question is given in English words."""
        words = facts["variants"].get("general")
        if facts["plan"] is not None and analysis.language != "en":
            words = [facts["plan"].plan.english_search]
        return replace(analysis, expansion=words[0]) if words else analysis

    def _score(self, analysis, area, plan, config, timing, notices, facts):
        at = time.perf_counter()
        meaning = config.mode in {"semantic", "hybrid"}
        why_not = self.can_search_meaning() if meaning else None
        if meaning and not why_not:
            try:
                self._vector(analysis.query)
            except Exception as error:  # A damaged model or too little memory.
                why_not = f"The embedding model failed ({type(error).__name__}). Word search ran."
        if why_not:
            if config.mode == "semantic":
                raise CorpusError(why_not)
            notices.append(why_not)
            meaning = False
        variants = facts["variants"] = self.variants(analysis, config, plan)
        with self.engine.connect() as connection:
            signals, raw = self._measure(connection, variants, analysis, config, meaning)
        timing["channels_ms"] = _ms(at)
        at = time.perf_counter()
        usable = self.open.copy()
        if config.jurisdiction:
            named = {n.id for n in analysis.instruments}
            for n, law in enumerate(self.laws):
                why = jurisdiction.exclusion(area, self.catalogue.instruments[law])
                if why and law not in named:  # A law that the user names is always shown.
                    usable &= self.key_law != n
                    facts["excluded"].append(why)
        ranks = {c: self._places(s, usable, config, c) for c, s in signals.items()}
        context = self._context(analysis, area, config)
        weights = dict(config.weights)
        if config.fusion == "linear":
            total = sum(
                weights.get(n, 0.0) * s for n, s in {**signals, **context}.items()
            )  # fmt: skip
        else:
            total = self._by_rank(ranks, context, weights, config, analysis)
        total = numpy.where(usable, total, NOT_FOUND)
        facts["laws"] = self._laws(total)
        order = self._order_keys(total, ranks, config)
        facts["signals"] = {**signals, **context}
        items = [
            self._candidate(int(k), total, ranks, raw, signals, context, weights)
            for k in order[: max(config.fused_limit, 100)]
        ]
        lists = {
            c: [(self._chunk_of(k, raw[c]), float(signals[c][k])) for k in list(found)[:20]]
            for c, found in ranks.items()
        }
        timing["fusion_ms"] = _ms(at)
        return items, lists

    def _places(self, signal, usable, config, channel) -> dict[int, int]:
        """The first provisions of one channel with their places."""
        limit = config.lexical_limit if channel.startswith("lex") else config.semantic_limit
        floor = 0.0 if channel.startswith("lex") else LOWEST
        scores = numpy.where(usable & (signal > floor), signal, NOT_FOUND)
        order = numpy.argsort(-scores, kind="stable")[:limit]
        return {int(k): n for n, k in enumerate(order, 1) if scores[k] > NOT_FOUND}

    def _by_rank(self, ranks, context, weights, config, analysis):
        """Rank fusion for the comparisons, with the same knowledge about laws."""
        total = numpy.zeros(len(self.keys))
        for channel, places in ranks.items():
            share = weights.get(channel, 0.0)
            if config.fusion == "rrf-by-question":
                # Untranslated Urdu words match nothing in English laws. A named law or number
                # is a matter of words.
                foreign = analysis.language != "en"
                if channel in {"lexical", "semantic"} and foreign:
                    share *= 0.25
                if channel.startswith("lex") and (analysis.instruments or analysis.identifiers):
                    share *= 2
            for k, place in places.items():
                total[k] += share / (config.rrf_k + place)
        shift = sum(
            weights.get(n, 0.0) * s for n, s in context.items()
        )  # fmt: skip
        return total * numpy.exp(numpy.clip(shift, -3, 3) / 2)

    def _laws(self, total) -> list[tuple[int, float]]:
        """Laws by their best provision."""
        best = numpy.full(len(self.laws), NOT_FOUND)
        numpy.maximum.at(best, self.key_law, total)
        order = numpy.argsort(-best, kind="stable")
        return [(int(n), float(best[n])) for n in order[:20] if best[n] > NOT_FOUND]

    def _order_keys(self, total, ranks, config) -> list[int]:
        depth = max(config.fused_limit, 100)
        order = [int(k) for k in numpy.argsort(-total, kind="stable")[: depth * 3]
                 if total[k] > NOT_FOUND]  # fmt: skip
        if config.hierarchy != "none":
            kept = {n for n, _ in self._laws(total)[: config.instruments]}
            inside = [k for k in order if self.key_law[k] in kept]
            if config.hierarchy == "instrument-first":
                order = inside
            else:
                joined: dict[int, float] = {}
                for found in (order, inside):
                    for n, k in enumerate(found, 1):
                        joined[k] = joined.get(k, 0) + 1 / (config.rrf_k + n)
                order = sorted(joined, key=lambda k: (-joined[k], k))
        if config.preserve:
            first = config.preserve
            pool = config.rerank_pool
            saved = [
                k for places in ranks.values() for k, n in places.items()
                if n <= first and total[k] > NOT_FOUND
            ]  # fmt: skip
            missing = [k for k in dict.fromkeys(saved) if k not in order[:pool]]
            # The pool keeps its size. The weakest of the joined results give way.
            room = missing[: pool // 2]
            head = order[: pool - len(room)] + room
            order = head + [k for k in order if k not in set(head)]
        if config.most_per_law:
            seen: dict[int, int] = {}
            head, rest = [], []
            for k in order:
                law = int(self.key_law[k])
                seen[law] = seen.get(law, 0) + 1
                (head if seen[law] <= config.most_per_law and len(head) < 10 else rest).append(k)
            order = head + rest
        return order[:depth]

    def _chunk_of(self, key: int, chunk_scores, unit: int | None = None) -> int:
        """The best matching chunk of a provision, in the copy that is shown."""
        unit = self.best[key] if unit is None else unit
        rows = self._rows(unit)
        if not len(rows):
            return 0
        return int(self.catalogue.chunk_ids[rows[numpy.argmax(chunk_scores[rows])]])

    def _rows(self, unit: int):
        if not hasattr(self, "_rows_of"):
            order = numpy.argsort(self.catalogue.chunk_unit, kind="stable")
            values = self.catalogue.chunk_unit[order]
            self._rows_of = (order, values)
        order, values = self._rows_of
        a, b = numpy.searchsorted(values, [unit, unit + 1])
        return order[a:b]

    def _candidate(self, k, total, ranks, raw, signals, context, weights) -> Candidate:
        unit = self.best[k]
        places = {c: found[k] for c, found in ranks.items() if k in found}
        lead = min(places, key=lambda c: (places[c], c)) if places else next(iter(raw))
        item = Candidate(self.keys[k], unit, self._chunk_of(k, raw[lead]), float(total[k]))
        item.ranks = places
        item.scores = {c: round(float(raw[c][self._rows(unit)].max()), 4)
                       for c in places if len(self._rows(unit))}  # fmt: skip
        item.adjustments = {
            n: round(weights.get(n, 0.0) * float(s[k]), 3)
            for n, s in {**signals, **context}.items()
            if abs(weights.get(n, 0.0) * float(s[k])) >= 0.005
        }
        item.copies = [
            n for n in self.catalogue.by_key[item.key] if self.catalogue.units[n].candidate
        ]
        return item


def open_general(engine, *, reranker=True, threads=4, planner=None, vectors=CACHE):
    """The active index for both generations. A missing model leaves word search."""
    with engine.connect() as connection:
        run = store.active_run(connection)
    embedder = scorer = None
    built_with = models.spec_for(run["profile_config"]) if run["profile"] else None
    if built_with and models.is_prepared(built_with):
        embedder = models.LocalEmbedder(built_with, threads=threads)
    spec = models.spec(models.DEFAULT_RERANKER)
    if reranker and models.is_prepared(spec):
        scorer = models.LocalReranker(spec, threads=threads)
    return GeneralRetriever(engine, embedder, scorer, planner=planner, vectors=vectors)
