"""Phase 2B: find where search loses provisions, compare designs and freeze one.

    retrieval_experiments.py audit            classify the hand-written topic list
    retrieval_experiments.py fit              fit the weights in grouped folds and on all questions
    retrieval_experiments.py list-weight      how much the topic list should count
    retrieval_experiments.py run NAME ...     run named experiments on development questions
    retrieval_experiments.py table            join the results with confidence intervals
    retrieval_experiments.py diagnose         follow each expected provision through every stage
    retrieval_experiments.py calibrate        fit the evidence check in grouped folds
    retrieval_experiments.py multilingual     spelling and mixed language, synthetic questions
    retrieval_experiments.py areas            questions that name an authority, synthetic
    retrieval_experiments.py demonstrate      ten questions that Phase 2A missed
    retrieval_experiments.py regressions      exact lookups, quotations, speed and memory
    retrieval_experiments.py freeze           write the Phase 2B settings
    retrieval_experiments.py diagnostic       once: the old held-out questions, totals only
    retrieval_experiments.py blind NAME       once: a frozen set of independent questions

Development questions were read while the topic list was written, so results with that list are
too good. Every design is therefore also measured "as unseen": a pattern of the list counts only
if it fits a question that shares no expected provision. Weights always come from other folds.
"""

import argparse
import contextlib
import hashlib
import json
import pickle
import statistics
import sys
import time
from collections import Counter, defaultdict
from dataclasses import asdict, replace
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "backend"), str(ROOT / "scripts")]

import numpy  # noqa: E402
from app.domains.karachi_property.retrieval import (  # noqa: E402
    evaluation,
    general,
    jurisdiction,
    lexical,
    query,
    terminology,
)
from app.domains.karachi_property.retrieval.coverage import SUFFICIENT  # noqa: E402
from app.domains.karachi_property.retrieval.general import (  # noqa: E402
    CHANNELS,
    FROZEN,
    GeneralConfig,
    open_general,
)
from app.domains.karachi_property.retrieval.search import RetrievalConfig  # noqa: E402
from app.domains.karachi_property.retrieval.sufficiency import (  # noqa: E402
    CHECK,
    FEATURES,
    LIKELY,
    ResearchBuilder,
    assess,
    features,
    judge,
    strength,
)
from legal_index import local_engine, memory  # noqa: E402

DATA = ROOT / "data" / "karachi" / "retrieval"
RESULTS = DATA / "results" / "phase-2b"
PRIVATE = ROOT / "data" / "raw" / "legal_corpus" / "experiments"  # Ignored by Git.
WEIGHTS_FILE = RESULTS / "weights.json"
SEED, FOLDS = 7, 5
FIXED = {"named": 2.0, "semantic_plan": 0.5, "lexical_plan": 0.4}  # Too few examples to fit.
FREE_SIGN = {"amending", "judgment", "guidance", "older"}


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def development(labelled=True) -> list[dict]:
    rows = [q for q in read(DATA / "development_set.json")["questions"] if q["type"] != "exact"]
    return [q for q in rows if q["evidence_groups"]] if labelled else rows


def groups(questions: list[dict]) -> list[int]:
    """Questions that share an expected provision always stay together."""
    parent = list(range(len(questions)))

    def root(n):
        while parent[n] != n:
            n = parent[n]
        return n

    first: dict[str, int] = {}
    for n, q in enumerate(questions):
        for key in sum(q["evidence_groups"], []):
            if key in first:
                parent[root(n)] = root(first[key])
            first[key] = n
    return [root(n) for n in range(len(questions))]


def folds(questions: list[dict]) -> list[int]:
    """The largest groups are placed first, each in the smallest fold."""
    group = groups(questions)
    size = Counter(group)
    load, place = [0] * FOLDS, {}
    for g in sorted(size, key=lambda g: (-size[g], g)):
        place[g] = load.index(min(load))
        load[place[g]] += size[g]
    return [place[g] for g in group]


class Lists:
    """The topic list in the state that an experiment asks for."""

    def __init__(self, questions):
        self.words = {q["id"]: query.simplify(q["question"]) for q in questions}
        labelled = [q for q in questions if q["evidence_groups"]]
        self.group = dict(zip([q["id"] for q in labelled], groups(labelled), strict=True))
        self.whole = query.CONCEPTS

    @contextlib.contextmanager
    def state(self, name: str, question: dict):
        chosen = self.whole
        if name == "unseen":
            mine = self.group.get(question["id"], question["id"])
            others = [t for i, t in self.words.items() if self.group.get(i, i) != mine]
            chosen = terminology.unseen(self.words[question["id"]], others)
        elif name in {"none", "cleaned"}:
            chosen = terminology.concepts(name)
        query.CONCEPTS = chosen
        try:
            yield
        finally:
            query.CONCEPTS = self.whole


class RememberedReranker:
    """Keeps scores between experiments. The model gives the same score to the same pair."""

    def __init__(self, model, file: Path):
        self.model, self.file, self.name = model, file, model.name
        self.kept = pickle.loads(file.read_bytes()) if file.exists() else {}  # noqa: S301
        self.new = 0

    def scores(self, words, passages):
        keys = [hashlib.sha256(f"{words}\0{p}".encode()).digest() for p in passages]
        need = [n for n, k in enumerate(keys) if k not in self.kept]
        if need:
            found = self.model.scores(words, [passages[n] for n in need])
            self.kept.update({keys[n]: float(s) for n, s in zip(need, found, strict=True)})
            self.new += len(need)
        return [self.kept[k] for k in keys]

    def save(self):
        if self.new:
            self.file.parent.mkdir(parents=True, exist_ok=True)
            kept = pickle.loads(self.file.read_bytes()) if self.file.exists() else {}  # noqa: S301
            partial = self.file.with_suffix(f".{time.time_ns()}")
            partial.write_bytes(pickle.dumps(kept | self.kept))
            partial.replace(self.file)
            self.new = 0


def open_all(rerank=True):
    engine = local_engine()
    found = open_general(engine, reranker=rerank)
    if found.reranker:
        found.reranker = RememberedReranker(found.reranker, PRIVATE / "reranker_scores.pkl")
    return found


# Weights


def signals(retriever, questions, lists) -> tuple[list, list[str]]:
    """The signals of the provisions that any channel puts forward, for each question."""
    config = GeneralConfig(topic_list="full", rerank=False, fused_limit=1)
    config = config.with_weights({**dict(config.weights), **dict.fromkeys(CHANNELS, 0.3)})
    names = [n for n in (*CHANNELS, *general.PRIORS) if n not in FIXED]
    rows = []
    for q in questions:
        with lists.state("unseen", q):
            facts = retriever.search(q["question"], config).facts["signals"]
        pool = set()
        for name in CHANNELS:
            if name in facts:
                pool |= set(numpy.argsort(-facts[name], kind="stable")[:60].tolist())
        wanted = sum(q["evidence_groups"], [])
        right = {
            retriever.place[k] for k in retriever.place if evaluation.matches(k, wanted)
        } if any("*" in w or "?" in w or "[" in w for w in wanted) else {
            retriever.place[k] for k in wanted if k in retriever.place
        }  # fmt: skip
        pool = sorted(k for k in pool | right if retriever.open[k])
        empty = {n: general.LOWEST if n.startswith("sem") else 0.0 for n in names}
        table = numpy.stack(
            [facts[n][pool] if n in facts else numpy.full(len(pool), empty[n]) for n in names], 1
        )
        rows.append((table, numpy.isin(pool, sorted(right))))
    return rows, names


def fit_weights(rows, names, l2=0.02, steps=250, rate=0.05) -> dict[str, float]:
    """A softmax over the candidates of each question, with a small pull towards zero."""
    rows = [r for r in rows if r[1].any()]
    size = max(len(r[1]) for r in rows)
    x = numpy.zeros((len(rows), size, len(names)), numpy.float32)
    real, right = numpy.zeros((2, len(rows), size), bool)
    for n, (table, good) in enumerate(rows):
        x[n, : len(good)], real[n, : len(good)], right[n, : len(good)] = table, True, good
    signed = numpy.array([n in FREE_SIGN for n in names])
    w = numpy.where([n in CHANNELS for n in names], 0.3, 0.0)
    m = v = 0.0
    for t in range(1, steps + 1):
        s = numpy.where(real, x @ w, -1e9)
        p = numpy.exp(s - s.max(1, keepdims=True))
        q = p * right
        gap = p / p.sum(1, keepdims=True) - q / numpy.maximum(q.sum(1, keepdims=True), 1e-30)
        g = l2 * w + numpy.einsum("ij,ijk->k", gap, x) / len(rows)
        m, v = 0.9 * m + 0.1 * g, 0.99 * v + 0.01 * g * g
        w = w - rate * (m / (1 - 0.9**t)) / (numpy.sqrt(v / (1 - 0.99**t)) + 1e-8)
        w = numpy.where(signed, w, numpy.maximum(w, 0))  # A match can never count against.
    return {n: round(float(a), 4) for n, a in zip(names, w, strict=True)} | FIXED


VARIANTS = {
    "all": (),
    "no-general": ("semantic_general", "lexical_general"),
    "no-list": ("semantic_expansion", "lexical_expansion", "topic"),
    "neither": ("semantic_general", "lexical_general", "semantic_expansion", "lexical_expansion",
                "topic"),
    "no-references": ("referred_to",),
}  # fmt: skip


def fit(args):
    questions = development()
    retriever, lists = open_all(False), Lists(development(False))
    rows, names = signals(retriever, questions, lists)
    fold = numpy.array(folds(questions))
    out = {"names": names, "l2": 0.02, "questions": len(questions),
           "folds": Counter(fold.tolist()), "groups": len(set(groups(questions))),
           "variants": {}}  # fmt: skip
    for variant, left_out in VARIANTS.items():
        use = [n for n, name in enumerate(names) if name not in left_out]
        kept = [names[n] for n in use]
        cut = [(t[:, use], y) for t, y in rows]
        out["variants"][variant] = {
            "folds": [
                fit_weights([r for r, f in zip(cut, fold, strict=True) if f != k], kept)
                for k in range(FOLDS)
            ],
            "all": fit_weights(cut, kept),
        }
        print(variant, out["variants"][variant]["all"], flush=True)
    out["variants"]["chosen"] = with_list(out["variants"]["all"], *LIST_WEIGHTS)
    write(WEIGHTS_FILE, out)


# Fitted as unseen, the list gets almost no weight, because the patterns made for a question are
# taken away while fitting. In use the whole list is there. "list-weight" compared these values.
LIST_WEIGHTS = (0.5, 0.3)
LIST_CHOICES = (None, (0.3, 0.2), (0.5, 0.3), (0.5, 0.6), (0.8, 0.4), (0.8, 0.8), (1.2, 1.0))


def with_list(variant, words, meaning) -> dict:
    more = {"lexical_expansion": words, "semantic_expansion": meaning}
    return {"folds": [{**w, **more} for w in variant["folds"]], "all": {**variant["all"], **more}}


def list_weight(args):
    """How much the topic list should count: on questions it has not seen, and on known topics."""
    questions, spelled = development(), challenge("multilingual")
    retriever, lists = open_all(False), Lists(development(False))
    fitted = read(WEIGHTS_FILE)["variants"]["all"]
    cases = [("development as unseen", "unseen", q, fitted["folds"][k])
             for q, k in zip(questions, folds(questions), strict=True)]  # fmt: skip
    cases += [("synthetic, topics that the list knows", "cleaned", q, fitted["all"])
              for q in spelled]  # fmt: skip
    rows = defaultdict(list)
    for part, state, q, weights in cases:
        # The tiny weight makes the search compute a channel that would be skipped at zero.
        config = _new().with_weights({**weights, "semantic_expansion": 1e-9})
        with lists.state(state, q):
            facts = retriever.search(q["question"], config).facts
        out_of_area = {e.instrument for e in facts["excluded"]}
        usable = retriever.open & ~numpy.isin(
            retriever.key_law, [n for n, law in enumerate(retriever.laws) if law in out_of_area]
        )
        for choice in LIST_CHOICES:
            names = ("lexical_expansion", "semantic_expansion")
            now = weights | (dict(zip(names, choice, strict=True)) if choice else {})
            total = sum(now.get(n, 0.0) * x for n, x in facts["signals"].items())
            order = numpy.argsort(-numpy.where(usable, total, -1e9), kind="stable")[:20]
            keys = [retriever.keys[k] for k in order]
            rows[str(choice or "fitted"), part].append(
                evaluation.ranking_metrics(keys, q["evidence_groups"], [])
            )
    out = {"chosen": str(LIST_WEIGHTS), "note": "Words and meaning of the topic list. No reranker.",
           "choices": defaultdict(dict)}  # fmt: skip
    for (choice, part), found in rows.items():
        out["choices"][choice][part] = {"n": len(found)} | {
            m: round(statistics.fmean(r[m] for r in found), 4)
            for m in ("instrument_hit5", "provision_hit5", "recall10", "mrr")
        }
        print(choice, part, out["choices"][choice][part])
    write(RESULTS / "topic_list_weight.json", out)


# Experiments: name, what it is, the topic list, weights, and the settings


def _two_a(**changes):
    kept = read(DATA / "frozen_configuration.json")["configuration"]
    return RetrievalConfig(**{**kept, "fused_limit": 100, **changes})


def _new(**changes):
    base = {"topic_list": "full", "rerank": False, "fused_limit": 100}
    return GeneralConfig(**{**base, **changes})


ONLY_MEANING = tuple({"semantic": 1.0}.items())
RANKS = {
    "semantic": 1.0, "lexical": 1.0, "semantic_general": 1.0, "lexical_general": 1.0,
    "semantic_expansion": 0.7, "lexical_expansion": 1.5, "amending": -1.0, "judgment": -1.0,
    "guidance": -0.2, "older": -1.0, "named": 2.2, "area": 2.0, "topic": 0.9,
}  # fmt: skip
RRF = tuple(RANKS.items())
PLAIN = tuple((n, 1.0) for n in CHANNELS)

EXPERIMENTS = {
    # The ladder of the brief
    "A": ("Frozen Phase 2A", "full", None, lambda: _two_a()),
    "A-unseen": ("Phase 2A as a new question meets it", "unseen", None, lambda: _two_a()),
    "A-unseen-rerank": ("Phase 2A as a new question meets it, with its reranker", "unseen", None,
                        lambda: _two_a(rerank=True)),
    "A-none": ("Phase 2A without the topic list", "none", None, lambda: _two_a()),
    "B": ("Meaning search alone", "none", None, lambda: _new(
        mode="semantic", general_words=False, jurisdiction=False, weights=ONLY_MEANING)),
    "C": ("Phase 2A with the cleaned list", "cleaned", None, lambda: _two_a()),
    "D": ("Rank fusion with the general dictionary and area rules", "unseen", None,
          lambda: _new(fusion="rrf-by-question", weights=RRF)),
    "D-no-area": ("The same without area rules", "unseen", None, lambda: _new(
        fusion="rrf-by-question", weights=RRF, jurisdiction=False)),
    "E": ("D with parallel search in the ten best laws", "unseen", None, lambda: _new(
        fusion="rrf-by-question", weights=RRF, hierarchy="parallel")),
    "G": ("Fitted signals", "unseen", "all", lambda: _new()),
    "G-rerank": ("Fitted signals and reranker, as unseen", "unseen", "all",
          lambda: _new(rerank=True, rerank_weight=0.5)),
    "G-rerank-list": ("The same with the whole list, which has seen these questions", "full", "all",
               lambda: _new(rerank=True, rerank_weight=0.5)),
    "G-rerank-cleaned": ("The same with the cleaned list", "cleaned", "all",
                  lambda: _new(rerank=True, rerank_weight=0.5)),
    "I": ("The complete search, as unseen", "unseen", "chosen", lambda: _new(rerank=True)),
    "I-cleaned": ("The complete search with the cleaned list", "cleaned", "chosen",
                  lambda: _new(rerank=True)),
    "I-list": ("The complete search with the whole list, which has seen these questions", "full",
               "chosen", lambda: _new(rerank=True)),
    "I-no-rerank": ("The complete search without reranker, as unseen", "unseen", "chosen",
                    lambda: _new()),
    # How much the handwritten words matter
    "words-neither": ("No dictionary and no list", "none", "neither", lambda: _new(
        general_words=False)),
    "words-general": ("General dictionary only", "none", "no-list", lambda: _new()),
    "words-list": ("Topic list only, as unseen", "unseen", "no-general", lambda: _new(
        general_words=False)),
    "words-corpus": ("Words taken from the five passages nearest in meaning", "none", "no-list",
                     lambda: _new(general_words=False)),
    "words-general-rerank": ("General dictionary only, with reranker", "none", "no-list",
                             lambda: _new(rerank=True)),
    "no-references": ("Fitted signals without reference counts", "unseen", "no-references",
                      lambda: _new()),
    # Laws first
    "laws-3": ("Only the three best laws", "unseen", "all", lambda: _new(
        hierarchy="instrument-first", instruments=3)),
    "laws-5": ("Only the five best laws", "unseen", "all", lambda: _new(
        hierarchy="instrument-first", instruments=5)),
    "laws-10": ("Only the ten best laws", "unseen", "all", lambda: _new(
        hierarchy="instrument-first", instruments=10)),
    "laws-parallel": ("All laws and the ten best laws in parallel", "unseen", "all",
                      lambda: _new(hierarchy="parallel")),
    "laws-parallel-rerank": ("The same with reranker", "unseen", "all",
                             lambda: _new(hierarchy="parallel", rerank=True)),
    # Joining
    "fusion-A": ("Equal rank fusion of all channels", "unseen", None, lambda: _new(
        fusion="rrf", weights=PLAIN + RRF[6:])),
    "fusion-B": ("Weighted rank fusion", "unseen", None, lambda: _new(fusion="rrf", weights=RRF)),
    "fusion-C": ("Weights that depend on the question", "unseen", None, lambda: _new(
        fusion="rrf-by-question", weights=RRF)),
    "fusion-D": ("C, keeping the first two of each channel, and reranker", "unseen", None,
                 lambda: _new(fusion="rrf-by-question", weights=RRF, preserve=2, rerank=True)),
    "fusion-E": ("Fitted signals, at most three of one law in ten", "unseen", "all",
                 lambda: _new(most_per_law=3)),
    "fusion-F": ("Fitted signals and laws in parallel", "unseen", "all",
                 lambda: _new(hierarchy="parallel")),
    "fusion-G": ("Fitted signals with a small union pool and reranker", "unseen", "all",
                 lambda: _new(preserve=2, rerank=True)),
    "rerank-20": ("Reranker over 20", "unseen", "all",
                  lambda: _new(rerank=True, rerank_pool=20)),
    "rerank-25": ("Reranker with a quarter of the vote", "unseen", "all",
                  lambda: _new(rerank=True, rerank_weight=0.25)),
}  # fmt: skip


def words_from_corpus(retriever, take=12, passages=5):
    """Vocabulary from the laws themselves: the rarest shared words of the nearest passages."""
    bm25, plain = retriever.bm25, type(retriever).variants
    order = numpy.argsort(bm25.rows, kind="stable")
    word_of = numpy.repeat(numpy.arange(len(bm25.words)), numpy.diff(bm25.starts))[order]
    begin = numpy.searchsorted(bm25.rows[order], numpy.arange(len(bm25.chunk_ids) + 1))
    rarity = numpy.log(len(bm25.chunk_ids) / (1 + numpy.diff(bm25.starts)))

    def variants(analysis, config, plan=None):
        found = plain(retriever, analysis, config, plan)
        near = retriever.vectors @ numpy.asarray(retriever._vector(analysis.query))
        points: Counter = Counter()
        for chunk in numpy.argsort(-near)[:passages]:
            for word in word_of[begin[chunk] : begin[chunk + 1]]:
                if bm25.words[word].isalpha() and len(bm25.words[word]) > 2:
                    points[word] += rarity[word]
        found["general"] = [" ".join(bm25.words[w] for w, _ in points.most_common(take))]
        return found

    return variants


def depth(ranked, evidence, n):
    return sum(any(evaluation.matches(k, g) for k in ranked[:n]) for g in evidence) / len(evidence)


def measure(retriever, lists, questions, fold, name):
    _, state, weights, make = EXPERIMENTS[name]
    fitted = read(WEIGHTS_FILE)["variants"][weights]["folds"] if weights else None
    base, rows, times = make(), [], []
    if isinstance(base, GeneralConfig):
        base = replace(base, topic_list="full")  # The state of the list decides.
    if name == "words-corpus":
        retriever.variants = words_from_corpus(retriever)
    for q, k in zip(questions, fold, strict=True):
        config = base.with_weights(fitted[k]) if fitted else base
        with lists.state(state, q):
            started = time.perf_counter()
            found = retriever.search(q["question"], config)
            times.append((time.perf_counter() - started) * 1000)
        ranked = [c.key for c in found.candidates]
        row = evaluation.ranking_metrics(ranked[:20], q["evidence_groups"], q.get("supporting", []))
        row |= {f"candidates{n}": depth(ranked, q["evidence_groups"], n) for n in (20, 50, 100)}
        laws = {p.split(":")[0] for g in q["evidence_groups"] for p in g}
        row["right_law_wrong_provision"] = float(
            row["provision_hit5"] == 0 and any(x.split(":")[0] in laws for x in ranked[:5])
        )
        row |= {"id": q["id"], "language": q["language"], "domain": q["domain"],
                "ranked": ranked[:10], "ms": round(times[-1], 1)}  # fmt: skip
        rows.append(row)
    vars(retriever).pop("variants", None)
    if isinstance(retriever.reranker, RememberedReranker):
        retriever.reranker.save()
    write(PRIVATE / "runs" / f"{name}.json",
          {"name": name, "configuration": asdict(base), "weights": weights, "list": state,
           "rows": rows})  # fmt: skip
    return rows


SHOWN = (
    "instrument_hit5", "provision_hit1", "provision_hit5", "recall10", "mrr", "ndcg10",
    "candidates20", "candidates50", "candidates100", "right_law_wrong_provision",
)  # fmt: skip


def means(rows) -> dict:
    return {"n": len(rows)} | {m: round(statistics.fmean(r[m] for r in rows), 4) for m in SHOWN}


def run(args):
    questions = development()
    retriever, lists = open_all(), Lists(development(False))
    fold = folds(questions)
    for name in args.names:
        found = means(measure(retriever, lists, questions, fold, name))
        print(f"{name:<22}", " ".join(f"{k[-12:]}={v:.3f}" for k, v in found.items()), flush=True)


def interval(values, seed=SEED, draws=4000) -> list[float]:
    values = numpy.asarray(values, dtype=float)
    rng = numpy.random.default_rng(seed)
    picked = values[rng.integers(0, len(values), (draws, len(values)))].mean(1)
    return [round(float(x), 4) for x in numpy.percentile(picked, [2.5, 97.5])]


def table(args):
    questions = {q["id"]: q for q in development()}
    out = {"measured_at": datetime.now(UTC).isoformat(timespec="seconds"),
           "partition": "development", "questions": len(questions),
           "labels_sha256": evaluation.labels_sha256(list(questions.values())),
           "note": "Labels are AI-made. Weights come from other folds. 'unseen' removes patterns "
                   "of the topic list that fit only this question or its group.",
           "experiments": {}}  # fmt: skip
    kept = {n: read(f) for n in EXPERIMENTS if (f := PRIVATE / "runs" / f"{n}.json").exists()}
    base = {r["id"]: r for r in kept["A-unseen"]["rows"]}
    retriever = open_all(False)
    laws = retriever.catalogue.instruments
    # Only questions that name one authority can show a law for another area.
    named = {i: area for i, q in questions.items()
             if (area := jurisdiction.resolve(q["question"])).known}  # fmt: skip
    out |= {"dataset": retriever.run["dataset"], "chunking": retriever.run["chunk_config"],
            "embedding_profile": retriever.run["profile"],
            "questions_that_name_an_area": len(named),
            "latency_note": "Search only, while other programs ran. Many reranker scores were "
                            "remembered. See regressions.json for real times."}  # fmt: skip
    for name, found in kept.items():
        rows = found["rows"]
        change = {m: [r[m] - base[r["id"]][m] for r in rows] for m in ("provision_hit5", "mrr")}
        out["experiments"][name] = {
            "title": EXPERIMENTS[name][0],
            "topic_list": found["list"],
            "weights": found["weights"] or "fixed",
            "configuration": hashlib.sha256(
                json.dumps(found["configuration"], sort_keys=True).encode()
            ).hexdigest()[:16],
            **means(rows),
            "wrong_area_in_first_five": round(statistics.fmean(
                sum(jurisdiction.exclusion(named[r["id"]], laws[k.split(":")[0]]) is not None
                    for k in r["ranked"][:5]) / 5
                for r in rows if r["id"] in named), 4),
            "search_ms": {"median": evaluation.percentile([r["ms"] for r in rows], 0.5),
                          "p95": evaluation.percentile([r["ms"] for r in rows], 0.95)},
            "mrr_95": interval([r["mrr"] for r in rows]),
            "provision_hit5_95": interval([r["provision_hit5"] for r in rows]),
            "against_A_unseen": {
                m: {"change": round(statistics.fmean(v), 4), "interval_95": interval(v),
                    "better": sum(x > 0 for x in v), "worse": sum(x < 0 for x in v)}
                for m, v in change.items()
            },
            "by_language": {
                g: means([r for r in rows if r["language"] == g])
                for g in sorted({r["language"] for r in rows})
            },
            "by_domain": {
                g: means([r for r in rows if r["domain"] == g])
                for g in sorted({r["domain"] for r in rows})
            },
        }  # fmt: skip
    write(RESULTS / "experiments.json", out)
    for name, m in out["experiments"].items():
        print(f"{name:<22}", " ".join(f"{m[k]:.3f}" for k in SHOWN), m["mrr_95"])


# Audit


def audit(args):
    retriever = open_all(False)
    index = retriever.bm25
    counts = dict(zip(index.words, numpy.diff(index.starts).tolist(), strict=True))
    from sqlalchemy import text

    with retriever.engine.connect() as connection:

        def in_laws(word):
            return any(counts.get(s, 0) >= 5 for s in lexical.stems(connection, word))

        def together(concept):
            words = concept.law.split()
            return any(
                connection.execute(
                    text(
                        "SELECT EXISTS(SELECT 1 FROM corpus_chunks WHERE chunking=:c "
                        "AND lexemes @@ phraseto_tsquery('english', :p))"
                    ),
                    {"c": retriever.run["chunking"], "p": " ".join(words[n : n + 4])},
                ).scalar_one()
                for n in range(max(1, len(words) - 3))
            )

        found = terminology.audit(
            [query.simplify(q["question"]) for q in development(False)], in_laws, together
        )
    rows = found["patterns"]
    found["summary"] = {
        "patterns": len(rows),
        "by_class": dict(Counter(r["class"] for r in rows).most_common()),
        "fit_no_development_question": sum(r["development_questions"] == 0 for r in rows),
        "fit_exactly_one": sum(r["possibly_overfitted"] for r in rows),
        "kept_in_cleaned_list": sum(r["kept_in_cleaned_list"] for r in rows),
        "concepts_with_a_phrase_from_a_law": sum(
            r["words_stand_together_in_a_law"] for r in found["concepts"]
        ),
        "concepts": len(found["concepts"]),
    }
    write(terminology.AUDIT, found)
    print(json.dumps(found["summary"], indent=1))


# Diagnosis


LOSSES = {
    "FOUND": "In the first five results",
    "SIXTH_TO_TENTH": "In the first ten results, but not in the first five",
    "SOURCE_MISSING": "The corpus does not hold the provision",
    "NOT_ELIGIBLE": "Held, but a weak scan or another reason keeps it out of search",
    "AREA_EXCLUDED": "Removed by the area rules",
    "NO_CHANNEL": "No channel had it among its first fifty provisions",
    "RERANKER": "In the first five before the reranker and below ten after it",
    "RIGHT_LAW": "A channel had it, and another provision of the same law was placed higher",
    "FUSION": "A channel had it, and joining placed it below ten",
}


def stages(retriever, found, wanted, evidence) -> dict:
    """The best place of each legal point in every stage of one search."""
    channels: dict[str, dict[str, int]] = defaultdict(dict)
    for item in found.candidates:
        for name, place in item.ranks.items():
            channels[name][item.key] = place
    if found.facts.get("signals"):  # The new search keeps every score, so no list is cut.
        channels = {}
        for name in CHANNELS:
            score = found.facts["signals"].get(name)
            if score is None:
                continue
            floor = 0.0 if name.startswith("lex") else general.LOWEST
            order = numpy.argsort(-numpy.where(retriever.open, score, -1e9), kind="stable")[:100]
            channels[name] = {
                retriever.keys[k]: n for n, k in enumerate(order, 1) if score[k] > floor
            }
    final = {c.key: c.rank for c in found.candidates}
    fused = {c.key: c.fused_rank for c in found.candidates}

    def best(places, group):
        return min((p for k, p in places.items() if evaluation.matches(k, group)), default=None)

    rows = []
    for group in evidence:
        held = [k for k in retriever.keys if evaluation.matches(k, group)]
        eligible = [k for k in held if retriever.open[retriever.place[k]]]
        laws = {k.split(":")[0] for k in group}
        out = {x.instrument for x in found.facts.get("excluded", [])}
        places = {name: best(p, group) for name, p in channels.items()}
        union = min((p for p in places.values() if p), default=None)
        last, before = best(final, group), best(fused, group)
        if last and last <= 5:
            loss = "FOUND"
        elif last and last <= 10:
            loss = "SIXTH_TO_TENTH"
        elif not held:
            loss = "SOURCE_MISSING"
        elif not eligible:
            loss = "NOT_ELIGIBLE"
        elif laws <= out:
            loss = "AREA_EXCLUDED"
        elif not union or union > 50:
            loss = "NO_CHANNEL"
        elif before and before <= 5:
            loss = "RERANKER"
        elif any(k.split(":")[0] in laws for k in list(final)[:5]):
            loss = "RIGHT_LAW"
        else:
            loss = "FUSION"
        rows.append({"expected": group, "channels": places, "union": union, "fused": before,
                     "final": last, "outcome": loss})  # fmt: skip
    return rows


def diagnose(args):
    questions = development()
    retriever, lists = open_all(), Lists(development(False))
    builder = ResearchBuilder(retriever)
    fold = folds(questions)
    fitted = read(WEIGHTS_FILE)["variants"]["chosen"]["folds"]
    plan = {"2A-as-unseen": ("unseen", _two_a()),
            "2B-as-unseen": ("unseen", _new(rerank=True))}  # fmt: skip
    out = {"outcomes": LOSSES, "systems": {}}
    for name, (state, base) in plan.items():
        rows = []
        for q, k in zip(questions, fold, strict=True):
            config = base.with_weights(fitted[k]) if isinstance(base, GeneralConfig) else base
            with lists.state(state, q):
                found = retriever.search(q["question"], config)
            wanted = q["evidence_groups"]
            points = stages(retriever, found, sum(wanted, []), wanted)
            package = builder.package(found)
            shown, added = evaluation.package_keys(package)
            for point in points:
                point["in_package"] = any(evaluation.matches(x, point["expected"]) for x in shown)
                point["added_by_references"] = not point["in_package"] and any(
                    evaluation.matches(x, point["expected"]) for x in added
                )
            rows.append({"id": q["id"], "language": q["language"], "domain": q["domain"],
                         "points": points})  # fmt: skip
        points = [p for r in rows for p in r["points"]]
        union = [p["union"] for p in points]
        names = sorted({c for p in points for c in p["channels"]})
        missed = [p for p in points if not p["in_package"]]
        out["systems"][name] = {
            "legal_points": len(points),
            "outcomes": dict(Counter(p["outcome"] for p in points).most_common()),
            "candidate_recall": {
                str(n): round(sum(bool(u and u <= n) for u in union) / len(points), 4)
                for n in (10, 20, 50, 100)
            },
            "candidate_recall_by_channel": {
                c: {str(n): round(sum(bool(p["channels"].get(c) and p["channels"][c] <= n)
                                      for p in points) / len(points), 4) for n in (10, 50)}
                for c in names
            },
            "perfect_ranking_of_the_union_at_50": round(
                sum(bool(u and u <= 50) for u in union) / len(points), 4
            ),
            "in_final_package": round(1 - len(missed) / len(points), 4),
            "missed_by_search": len(missed),
            "recovered_by_references": sum(p["added_by_references"] for p in missed),
            "by_language": {
                g: dict(Counter(p["outcome"] for r in rows if r["language"] == g
                                for p in r["points"]).most_common())
                for g in sorted({r["language"] for r in rows})
            },
            "questions": rows,
        }  # fmt: skip
        found = out["systems"][name]
        print(name, json.dumps({k: v for k, v in found.items() if k != "questions"}), flush=True)
    write(RESULTS / "diagnosis.json", out)


# Evidence check


def logistic(x, y, l2=0.05, steps=600, rate=0.1):
    w, b = numpy.zeros(x.shape[1]), 0.0
    for _ in range(steps):
        p = 1 / (1 + numpy.exp(-(x @ w + b)))
        w -= rate * (x.T @ (p - y) / len(y) + l2 * w)
        b -= rate * float((p - y).mean())
    return w, b


def cut_for(scores, right, precision) -> float:
    """The lowest limit whose accepted examples reach the wanted share of right ones."""
    order = numpy.argsort(-scores)
    share = numpy.cumsum(right[order]) / numpy.arange(1, len(order) + 1)
    good = numpy.flatnonzero(share >= precision)
    return float(scores[order[good[-1]]]) if len(good) else 1.0


def make_check(x, y, precision) -> dict:
    mean, spread = x.mean(0), x.std(0) + 1e-9
    w, b = logistic((x - mean) / spread, y)
    check = {
        "mean": dict(zip(FEATURES, map(float, mean), strict=True)),
        "spread": dict(zip(FEATURES, map(float, spread), strict=True)),
        "weights": dict(zip(FEATURES, map(float, w), strict=True)), "bias": float(b),
    }  # fmt: skip
    scores = numpy.array([
        strength(dict(zip(FEATURES, row, strict=True)), check) for row in x.tolist()
    ])  # fmt: skip
    right = scores[y > 0]
    check["likely"] = cut_for(scores, y, precision)
    check["possible"] = float(min(check["likely"], numpy.quantile(right, 0.1)))
    return check


def outcome(rows, status) -> dict:
    """How well one status separates questions with the right provision in the first five."""
    said = [r for r in rows if status(r)]
    good, bad = [r for r in rows if r["right"]], [r for r in rows if r["unsupported"]]
    wrong = sum(not r["right"] for r in said)
    return {
        "questions": len(rows),
        "called_relevant": len(said),
        "of_these_right": len(said) - wrong,
        "positive_predictive_value": round(1 - wrong / len(said), 4) if said else None,
        "false_relevance_share": round(wrong / len(said), 4) if said else None,
        "false_relevance_95": interval([not r["right"] for r in said]) if said else None,
        "unsupported_questions": len(bad),
        "unsupported_called_relevant": sum(bool(status(r)) for r in bad),
        "right_evidence_held_back": round(1 - sum(bool(status(r)) for r in good) / len(good), 4)
        if good
        else None,
        "coverage": round(len(said) / len(rows), 4),
    }


def challenge(name) -> list[dict]:
    return read(DATA / "challenge" / f"{name}.json")["questions"]


def observe(retriever, lists, args_questions, fold, builder):
    """Both systems on every question: features, the old status, and whether the top is right."""
    fitted = read(WEIGHTS_FILE)["variants"]["chosen"]
    new, old = _new(rerank=True, fused_limit=20), _two_a(fused_limit=20)
    rows = []
    for q in args_questions:
        evidence = q.get("evidence_groups") or []
        config = new.with_weights(
            fitted["folds"][fold[q["id"]]] if q["id"] in fold else fitted["all"]
        )
        with lists.state("unseen" if q["id"] in lists.words else "full", q):
            found = retriever.search(q["question"], config)
            before = builder.package(retriever.search(q["question"], old))
        keys = [c.key for c in found.candidates]
        status = before.coverage_status.status
        shown = [p.citation_key for p in sorted(
            [*before.primary_provisions, *before.judicial_material],
            key=lambda p: p.retrieval.rank or 999)]  # fmt: skip
        wanted = sum(evidence, [])
        first = judge(found, {"likely": 2, "possible": -1, "bias": 0, "weights": {}})
        rows.append({
            "id": q["id"], "language": q.get("language", ""), "domain": q.get("domain", ""),
            "unsupported": not evidence,
            "features": features(found),
            "right": any(evaluation.matches(k, wanted) for k in keys[:5]),
            "right_before": any(evaluation.matches(k, wanted) for k in shown[:5]),
            "status_before": status.value,
            "relevant_before": status in SUFFICIENT,
            "rule": first[0].value,
        })  # fmt: skip
    retriever.reranker.save()
    return rows


def calibrate(args):
    everything, labelled = development(False), development()
    fold = dict(zip([q["id"] for q in labelled], folds(labelled), strict=True))
    unsupported = challenge("unsupported")
    kept = PRIVATE / "observations.json"
    if not kept.exists() or args.again:
        retriever, lists = open_all(), Lists(everything)
        write(kept, observe(
            retriever, lists, [*everything, *unsupported], fold, ResearchBuilder(retriever)
        ))  # fmt: skip
    rows = read(kept)
    number = {q["id"]: n for n, q in enumerate(unsupported)}
    dev = [r for r in rows if r["id"] not in number]
    mine = [r for r in rows if number.get(r["id"], 1) % 2 == 0]  # Odd numbered, for fitting.
    test = [r for r in rows if number.get(r["id"], 0) % 2 == 1]
    ruled = {"OUTSIDE_COLLECTION", "NAMED_BY_THE_QUESTION"}
    # Questions without labels are spread over the folds in their order.
    place = {r["id"]: fold.get(r["id"], n % FOLDS) for n, r in enumerate(rows)}

    def matrix(part):
        part = [r for r in part if r["rule"] not in ruled]
        x = numpy.array([[r["features"][f] for f in FEATURES] for r in part])
        return x, numpy.array([float(r["right"]) for r in part])

    curve = {}
    for precision in (0.8, 0.85, 0.9, 0.95):
        for k in range(FOLDS):
            check = make_check(
                *matrix([r for r in [*dev, *mine] if place[r["id"]] != k]), precision
            )
            for r in [*dev, *mine]:
                if place[r["id"]] == k:
                    r["value"] = strength(r["features"], check)
                    r["likely"] = r["rule"] not in ruled and r["value"] >= check["likely"]
                    r["possible"] = r["rule"] not in ruled and r["value"] >= check["possible"]
        whole = make_check(*matrix([*dev, *mine]), precision)
        for r in test:
            r["likely"] = r["rule"] not in ruled and (
                strength(r["features"], whole) >= whole["likely"]
            )
        curve[str(precision)] = {
            "development_other_folds": outcome(dev, lambda r: r["likely"]),
            "with_hard_negatives": outcome([*dev, *mine], lambda r: r["likely"]),
            "by_language": {
                g: outcome([r for r in dev if r["language"] == g], lambda r: r["likely"])
                for g in ("en", "roman-ur", "ur")
            },
            "unsupported_test_half": {
                "questions": len(test), "called_likely": sum(r["likely"] for r in test)},
            "right_but_called_insufficient": round(
                sum(r["right"] and not r["possible"] and r["rule"] not in ruled for r in dev)
                / sum(r["right"] for r in dev), 4),
            "check": whole,
        }  # fmt: skip
    old = [{**r, "right": r["right_before"]} for r in rows]
    result = {
        "method": "A right result has an expected provision in the first five. Logistic rule on "
                  "six features of the results, fitted without the fold it is tested on.",
        "phase_2a_status": {
            "development": outcome([r for r in old if r["id"] not in number],
                                   lambda r: r["relevant_before"]),
            "unsupported": {
                "questions": len(unsupported),
                "called_relevant": sum(r["relevant_before"] for r in rows if r["id"] in number)},
            "unsupported_test_half": {
                "questions": len(test), "called_relevant": sum(r["relevant_before"] for r in test)},
        },
        "phase_2b": curve,
    }  # fmt: skip
    chosen = args.precision
    check = {
        "fitted_on": "development questions as unseen, and half of the unsupported questions",
        "wanted_precision_while_fitting": float(chosen), **curve[chosen].pop("check"),
    }  # fmt: skip
    for entry in curve.values():
        entry.pop("check", None)
    result["chosen"] = chosen
    write(CHECK, check)
    write(RESULTS / "sufficiency.json", result)
    print(json.dumps(result, indent=1))


# Challenge sets, speed, freezing and the sets that may be read once


def multilingual(args):
    """The same questions in five ways of searching. Synthetic, and never called validated."""
    questions = challenge("multilingual")
    retriever = open_all()
    fitted = read(WEIGHTS_FILE)["variants"]
    ways = {
        "original words only": _new(topic_list="none", general_words=False).with_weights(
            fitted["neither"]["all"]),
        "general dictionary": _new(topic_list="none").with_weights(fitted["no-list"]["all"]),
        "dictionary and cleaned list": _new(topic_list="cleaned").with_weights(
            fitted["all"]["all"]),
        "the same, list counts more": _new(topic_list="cleaned").with_weights(
            fitted["chosen"]["all"]),
        "complete, with reranker": _new(topic_list="cleaned", rerank=True).with_weights(
            fitted["chosen"]["all"]),
        "Phase 2A": _two_a(),
    }  # fmt: skip
    out = {"origin": "SYNTHETIC_AI", "questions": len(questions), "ways": {},
           "language_model_plan": "NOT RUN. See the report."}  # fmt: skip
    for name, config in ways.items():
        rows = []
        for q in questions:
            ranked = [c.key for c in retriever.search(q["question"], config).candidates]
            rows.append(
                {
                    "form": q["form"],
                    "id": q["id"],
                    **evaluation.ranking_metrics(ranked[:20], q["evidence_groups"], []),
                }
            )
        out["ways"][name] = {
            form: {
                "n": len(part),
                **{m: round(statistics.fmean(r[m] for r in part), 4)
                   for m in ("instrument_hit5", "provision_hit5", "recall10", "mrr")},
            }
            for form in ("all", *dict.fromkeys(q["form"] for q in questions))
            if (part := [r for r in rows if form in ("all", r["form"])])
        }  # fmt: skip
        print(name, json.dumps(out["ways"][name]), flush=True)
    retriever.reranker.save()
    write(RESULTS / "multilingual.json", out)


def areas(args):
    """Questions that name an authority: how often a law made for another area comes up."""
    questions, retriever = challenge("areas"), open_all()
    laws = retriever.catalogue.instruments
    weights = read(WEIGHTS_FILE)["variants"]["chosen"]["all"]
    new = _new(topic_list="cleaned", rerank=True).with_weights(weights)
    ways = {"2A": _two_a(), "2B without area rules": replace(new, jurisdiction=False), "2B": new}
    out = {
        "origin": "SYNTHETIC_AI",
        "questions": len(questions),
        "ways": {},
        "note": "The recorded area of each law decides what counts as another area. The area "
        "rules of 2B use the same record, so zero there is expected by design. The "
        "useful numbers are those of 2A and the share with a law of the area.",
    }
    for name, config in ways.items():
        rows = []
        for q in questions:
            area = jurisdiction.resolve(q["question"])
            top = [
                laws[c.key.split(":")[0]]
                if c.key.split(":")[0] in laws
                else laws[retriever.catalogue.units[c.unit].instrument]
                for c in retriever.search(q["question"], config).candidates[:5]
            ]
            rows.append(
                {
                    "wrong": sum(jurisdiction.exclusion(area, x) is not None for x in top),
                    "first": top[0]["territory"] in q["laws_of_the_area"],
                    "five": any(x["territory"] in q["laws_of_the_area"] for x in top),
                    "status": area.status.value,
                    "id": q["id"],
                }
            )
        out["ways"][name] = {
            "results_from_another_area": round(sum(r["wrong"] for r in rows) / 5 / len(rows), 4),
            "questions_with_a_wrong_area": sum(r["wrong"] > 0 for r in rows),
            "law_of_the_area_first": sum(r["first"] for r in rows),
            "law_of_the_area_in_five": sum(r["five"] for r in rows),
            "area_recognised": sum(r["status"] == "USER_DECLARED" for r in rows),
            "missed": [r["id"] for r in rows if not r["five"]],
        }
        print(name, out["ways"][name], flush=True)
    retriever.reranker.save()
    write(RESULTS / "areas.json", out)


def final_config() -> GeneralConfig:
    if not FROZEN.exists():
        raise SystemExit("Freeze the settings first")
    return general.recommended()


def freeze(args):
    if FROZEN.exists():
        raise SystemExit("The Phase 2B settings are already frozen")
    weights = read(WEIGHTS_FILE)["variants"][args.weights]["all"]
    config = GeneralConfig(**json.loads(args.settings)).with_weights(weights)
    retriever = open_all(False)
    write(FROZEN, {
        "frozen_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "chosen_on": "development questions only",
        "configuration_id": config.identity[:16],
        "configuration": asdict(config),
        "dataset": retriever.run["dataset"], "chunking": retriever.run["chunk_config"],
        "embedding_model": retriever.run["model"], "embedding_profile": retriever.run["profile"],
        "representation": "2a", "evidence_check_sha256": hashlib.sha256(
            CHECK.read_bytes()).hexdigest(),
    })  # fmt: skip
    print("Frozen", config.identity[:16])


def both(retriever, questions) -> dict:
    """Totals for the two frozen systems. No question, id or provision is kept or printed."""
    builder, out = ResearchBuilder(retriever), {}
    for name, config in (("2A", _two_a(fused_limit=20)), ("2B", final_config())):
        rows, checks = [], []
        for q in questions:
            found = retriever.search(q["question"], config)
            package = builder.package(found)
            row = evaluation.judge(q, [c.key for c in found.candidates], package)
            if name == "2B":
                said = assess(found, package).evidence_assessment
                relevant = said in LIKELY
            else:
                relevant = package.coverage_status.status in SUFFICIENT
            right = bool(row.get("provision_hit5"))
            checks.append({"right": right, "unsupported": not q["evidence_groups"],
                           "relevant": relevant})  # fmt: skip
            rows.append(row)
        labelled = [r for r in rows if "mrr" in r]
        out[name] = {
            "configuration_id": config.identity[:16],
            "natural": evaluation.average(rows),
            "mrr_95": interval([r["mrr"] for r in labelled]),
            "provision_hit5_95": interval([r["provision_hit5"] for r in labelled]),
            "evidence": outcome(checks, lambda r: r["relevant"]),
            "citations": sum(r["citations"] for r in rows),
            "citations_valid": sum(r["citations_valid"] for r in rows),
            "by_language": evaluation.summarise(rows)["by"]["language"],
        }
    return out


def diagnostic(args):
    """The old held-out questions. They were read once in Phase 2A, so they are not fresh."""
    target = RESULTS / "diagnostic.json"
    if target.exists():
        raise SystemExit("The diagnostic set was already used for this phase")
    config = final_config()
    bank = ROOT / "data/karachi/legal_corpus/coverage/question_bank.json"
    questions = [evaluation.bank_question(q) for q in read(bank)["questions"] if q["held_out"]]
    out = {
        "partition": "diagnostic, not fresh",
        "questions": len(questions),
        "labels_sha256": evaluation.labels_sha256(questions),
        "configuration_id": config.identity[:16],
        "systems": both(open_all(), questions),
    }
    write(target, out)
    print(json.dumps(out, indent=1))


def blind(args):
    """Run a set frozen by question_set.py, once for each configuration."""
    from app.domains.karachi_property.retrieval import questions as collected

    record = DATA / "frozen_sets" / f"{args.name}.json"
    if not record.exists():
        raise SystemExit("No frozen set has this name. See question_set.py freeze.")
    rows = [
        collected.Question.model_validate(r)
        for r in collected.from_jsonl(
            (ROOT / "data/raw/questions/frozen" / f"{args.name}.jsonl").read_text("utf-8")
        )
    ]
    if collected.fingerprint(rows) != read(record)["sha256"]:
        raise SystemExit("The set was changed after it was frozen. It cannot be used.")
    target = RESULTS / f"blind-{args.name}-{final_config().identity[:16]}.json"
    if target.exists():
        raise SystemExit("This set was already used for these settings")
    questions = [collected.for_evaluation(r) for r in rows]
    out = {"partition": "blind", "set": read(record), "systems": both(open_all(), questions)}
    write(target, out)
    print(json.dumps(out["systems"], indent=1))


def regressions(args):
    """Exact lookups, quotations and speed of the frozen system on the development questions."""
    retriever = open_all()
    model = retriever.reranker.model
    retriever.reranker = model  # Speed needs the real model.
    builder, config = ResearchBuilder(retriever), final_config()
    every = read(DATA / "development_set.json")["questions"]
    exact = [q for q in every if q["type"] == "exact"]
    natural = [q for q in every if q["type"] != "exact"][:: args.step]
    builder.research("transfer of plot", config)
    times, rows = defaultdict(list), []
    for q in [*exact, *natural]:
        started = time.perf_counter()
        found = retriever.search(q["question"], config)
        package = builder.package(found)
        assess(found, package)
        if q["type"] != "exact":
            times["total_ms"].append((time.perf_counter() - started) * 1000)
            for name, value in package.timing.items():
                if name != "total_ms":
                    times[name].append(value)
        rows.append(evaluation.judge(q, [c.key for c in found.candidates], package))
    out = {
        "exact_hit1": statistics.fmean(r["provision_hit1"] for r in rows if r["type"] == "exact"),
        "exact_questions": len(exact),
        "citations_checked": sum(r["citations"] for r in rows),
        "citations_valid": sum(r["citations_valid"] for r in rows),
        "speed_questions": len(natural),
        "speed_note": "Another program used the processor during this run, so times are too high.",
        "latency_ms": {k: {"median": evaluation.percentile(v, 0.5),
                           "p95": evaluation.percentile(v, 0.95)} for k, v in times.items()},
        "memory": memory(),
        "vector_file_mb": round(sum(
            f.stat().st_size for f in general.CACHE.glob("*.npz")) / 1e6, 1),
    }  # fmt: skip
    write(RESULTS / "regressions.json", out)
    print(json.dumps(out, indent=1))


def demonstrate(args):
    """Ten questions that Phase 2A missed, taken by a fixed rule and not by their results."""
    missed = [r["id"] for r in read(PRIVATE / "runs" / "A.json")["rows"] if not r["provision_hit5"]]
    step = len(missed) / 10
    picked = [sorted(missed)[int(n * step)] for n in range(10)]
    questions = {q["id"]: q for q in development()}
    retriever, config = open_all(), final_config()
    builder, out = ResearchBuilder(retriever), []
    for q in (questions[i] for i in picked):
        old = builder.package(retriever.search(q["question"], _two_a()))
        found = retriever.search(q["question"], config)
        new, said = builder.research(q["question"], config)
        wanted = sum(q["evidence_groups"], [])
        entry = {"id": q["id"], "question": q["question"], "expected": q["evidence_groups"]}
        for name, package in (("phase_2a", old), ("phase_2b", new)):
            first = sorted([*package.primary_provisions, *package.judicial_material],
                           key=lambda p: p.retrieval.rank or 999)[:5]  # fmt: skip
            entry[name] = {
                "status": package.coverage_status.status.value,
                "first_five": [{
                    "label": p.label, "key": p.citation_key,
                    "expected": evaluation.matches(p.citation_key, wanted),
                    "area": retriever.catalogue.instruments[
                        p.citation_key.split(":")[0]]["territory"],
                    "why": p.retrieval.why,
                } for p in first],
            }  # fmt: skip
        entry["assessment"] = said.model_dump(mode="json")
        entry["places"] = {
            c.key: {"before_reranker": c.fused_rank, "after": c.rank, "added_up_from": {
                k: round(v, 2) for k, v in sorted(
                    c.adjustments.items(), key=lambda x: -abs(x[1]))[:4]}}
            for c in found.candidates[:20] if evaluation.matches(c.key, wanted)
        }  # fmt: skip
        out.append(entry)
    write(RESULTS / "demonstrations.json", {
        "rule": "Development questions that Phase 2A missed in its first five results, sorted by "
                "id, every tenth part of the list", "missed_by_2a": len(missed),
        "configuration_id": config.identity[:16], "questions": out})  # fmt: skip
    for e in out:
        print(e["id"], [x["expected"] for x in e["phase_2a"]["first_five"]],
              [x["expected"] for x in e["phase_2b"]["first_five"]],
              e["assessment"]["evidence_assessment"])  # fmt: skip


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    commands = parser.add_subparsers(dest="command", required=True)
    for name, action in COMMANDS.items():
        part = commands.add_parser(name)
        part.set_defaults(action=action)
        if name == "run":
            part.add_argument("names", nargs="+", choices=list(EXPERIMENTS))
        if name == "calibrate":
            part.add_argument("--precision", default="0.85", help="0.8, 0.85, 0.9 or 0.95")
            part.add_argument("--again", action="store_true", help="search again first")
        if name == "freeze":
            part.add_argument("--settings", default="{}")
            part.add_argument("--weights", default="chosen")
        if name == "regressions":
            part.add_argument("--step", type=int, default=3, help="time every nth question")
        if name == "blind":
            part.add_argument("name")
    args = parser.parse_args()
    args.action(args)
    print(memory())


COMMANDS = {
    "audit": audit, "fit": fit, "run": run, "table": table, "diagnose": diagnose,
    "calibrate": calibrate, "list-weight": list_weight,
    "multilingual": multilingual, "areas": areas, "freeze": freeze,
    "regressions": regressions, "diagnostic": diagnostic, "blind": blind,
    "demonstrate": demonstrate,
}  # fmt: skip

if __name__ == "__main__":
    main()
