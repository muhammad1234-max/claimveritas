"""Does another wording around the text help meaning search? Tested on a sample before any reindex.

The sample holds every expected provision of the development questions, the hard distractors that
word and meaning search return for them, and provisions with printed tables. Each wording is
ranked over the same sample with the same model, so only the wording differs. Nothing in the
index is changed.

python scripts/representation_experiment.py --chunks 1600
"""

import argparse
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "backend"), str(ROOT / "scripts")]

import numpy  # noqa: E402
from app.domains.karachi_property.retrieval import evaluation, representation  # noqa: E402
from app.domains.karachi_property.retrieval.search import open_retriever  # noqa: E402
from legal_index import local_engine  # noqa: E402
from sqlalchemy import text  # noqa: E402

OUT = ROOT / "data/karachi/retrieval/results/phase-2b/representation.json"
QUESTIONS = ROOT / "data/karachi/retrieval/development_set.json"
PERIODS = ROOT / "data/karachi/legal_corpus/tables/limitation_periods.json"
ROWS = text("""
SELECT c.id,c.context_prefix,c.search_text,c.start_offset,p.citation_key,p.kind,p.number,p.heading,
 p.path,p.id AS unit,p.start_offset AS unit_start,p.raw_text,i.title,i.year,q.heading AS parent
FROM corpus_chunks c JOIN corpus_provisions p ON p.id=c.unit_id AND p.revision=c.revision
 JOIN corpus_dataset_documents d ON d.revision=p.revision AND d.dataset=:d
 JOIN corpus_instruments i ON i.id=d.instrument_id AND i.dataset=:d
 LEFT JOIN corpus_provisions q ON q.id=p.parent_id AND q.revision=p.revision
WHERE c.id = ANY(:ids) ORDER BY c.id""")


def load_facts(connection, dataset, ids):
    """The corpus facts of each chunk, for the new wording."""
    titles = dict(connection.execute(
        text("SELECT id,title FROM corpus_instruments WHERE dataset=:d"), {"d": dataset}
    ).all())  # fmt: skip
    changes = defaultdict(list)
    for source, law, number in connection.execute(
        text("SELECT amending_provision,target_instrument,target_number FROM corpus_amendments "
             "WHERE dataset=:d ORDER BY id"), {"d": dataset}
    ):  # fmt: skip
        words = f"{titles.get(law, law)}, provision {number}" if number else titles.get(law, law)
        if words not in changes[source]:
            changes[source].append(words)
    table = json.loads(PERIODS.read_text(encoding="utf-8"))
    at = {name: n for n, name in enumerate(table["columns"])}
    periods = {row[at["provision_id"]]: row[at["period"]] for row in table["periods"]}
    found = {}
    for r in connection.execute(ROWS, {"d": dataset, "ids": ids}).mappings():
        later = r["start_offset"] > r["unit_start"] + 40
        found[r["id"]] = (r, representation.Facts(
            title=r["title"], year=r["year"], kind=r["kind"], number=r["number"],
            heading=r["heading"] or "", path=tuple(r["path"]), parent_heading=r["parent"] or "",
            amends=tuple(changes.get(r["unit"], ())), period=periods.get(r["unit"]),
            opening=" ".join(r["raw_text"].split())[:160] if later else "",
        ))  # fmt: skip
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--chunks", type=int, default=1600)
    args = parser.parse_args()
    engine = local_engine()
    retriever = open_retriever(engine)
    catalogue = retriever.catalogue
    bank = json.loads(QUESTIONS.read_text(encoding="utf-8"))["questions"]
    questions = [q for q in bank if q["evidence_groups"] and q["type"] != "exact"]
    vectors = retriever.embedder.queries([q["question"] for q in questions])
    keys = [catalogue.units[u].key for u in catalogue.chunk_unit]
    by_key = defaultdict(list)
    for chunk, key, allowed in zip(catalogue.chunk_ids, keys, catalogue.allowed, strict=True):
        if allowed:
            by_key[key].append(int(chunk))
    wanted = [p for q in questions for g in q["evidence_groups"] for p in g]
    labelled = [c for k, v in by_key.items() if evaluation.matches(k, wanted) for c in v[:4]]
    hard = []
    from app.domains.karachi_property.retrieval.search import RetrievalConfig

    config = RetrievalConfig()
    with engine.connect() as connection:
        lists = [
            (retriever._lexical(connection, q["question"].lower(), config, 12),
             retriever._semantic(connection, q["question"], config, 12)) for q in questions
        ]  # fmt: skip
        for rank in range(12):
            hard += [int(x[rank][0]) for pair in lists for x in pair if rank < len(x)]
        tables = [
            r.id for r in connection.execute(text(
                "SELECT min(c.id) AS id FROM corpus_chunks c JOIN corpus_provisions p "
                "ON p.id=c.unit_id AND p.revision=c.revision WHERE c.chunking=:c AND p.candidate "
                "AND p.raw_text ~ 'Table [0-9]+ ?:' GROUP BY p.id"),
                {"c": retriever.run["chunking"]})
        ]  # fmt: skip

        order = list(dict.fromkeys([*labelled, *tables, *hard]))[: args.chunks]
        sample = sorted(order)
        facts = load_facts(connection, retriever.run["dataset"], sample)
    sample = [c for c in sample if c in facts]
    texts = {
        "2a": [f"{facts[c][0]['context_prefix']}\n{facts[c][0]['search_text']}" for c in sample],
        "text-only": [facts[c][0]["search_text"] for c in sample],
        "2b-labelled": [
            representation.embedding_input(facts[c][1], facts[c][0]["search_text"]) for c in sample
        ],
    }
    where = defaultdict(list)
    for n, chunk in enumerate(sample):
        where[facts[chunk][0]["citation_key"]].append(n)
    result = {
        "sample": {"chunks": len(sample), "labelled": len(labelled), "tables": len(tables)},
        "questions": len(questions),
        "embedding_profile": retriever.run["profile"],
        "note": "Ranks are within the sample, so they are higher than in a full search.",
        "wordings": {},
    }
    per_question = {}
    for name, inputs in texts.items():
        started = time.perf_counter()
        lengths = numpy.argsort([len(x) for x in inputs], kind="stable")
        matrix = numpy.zeros((len(inputs), retriever.embedder.dimensions), numpy.float32)
        for at in range(0, len(inputs), 64):
            part = lengths[at : at + 64]
            matrix[part] = retriever.embedder.passages([inputs[i] for i in part])
        rows = []
        for q, vector in zip(questions, vectors, strict=True):
            score = matrix @ vector
            best = sorted(((max(score[w]), k) for k, w in where.items()), reverse=True)[:20]
            rows.append(evaluation.ranking_metrics([k for _, k in best], q["evidence_groups"], []))
        per_question[name] = [r["mrr"] for r in rows]
        result["wordings"][name] = {
            m: round(float(numpy.mean([r[m] for r in rows])), 4)
            for m in ("instrument_hit5", "provision_hit1", "provision_hit5", "recall10", "mrr")
        } | {"seconds": round(time.perf_counter() - started, 1)}
        print(name, result["wordings"][name], flush=True)
    rng = numpy.random.default_rng(7)
    for name in texts:
        gap = numpy.array(per_question[name]) - numpy.array(per_question["2a"])
        draws = gap[rng.integers(0, len(gap), (4000, len(gap)))].mean(1)
        result["wordings"][name]["mrr_change_95"] = [
            round(float(x), 4) for x in numpy.percentile(draws, [2.5, 97.5])
        ]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
