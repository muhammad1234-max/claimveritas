"""Collect questions from people, check them, split them and freeze the blind part.

    question_set.py templates                         write the CSV and JSONL templates
    question_set.py validate FILE                     check a filled file
    question_set.py import FILE                       add checked questions to the private store
    question_set.py copies [--meaning]                pairs that may be the same question
    question_set.py join ID ID                        two questions describe one situation
    question_set.py status                            counts of each part, language and origin
    question_set.py split --seed WORD                 give each situation one part
    question_set.py freeze NAME                       freeze the blind part and its fingerprint

Questions of real people are private. They stay in data/raw/questions, which Git ignores. Only
fingerprints and counts are written elsewhere. To run a frozen set, see
`retrieval_experiments.py blind`.
"""

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "backend"), str(ROOT / "scripts")]

from app.core.database import DatabaseConfigError  # noqa: E402
from app.domains.karachi_property.legal_corpus.sources import CorpusError  # noqa: E402
from app.domains.karachi_property.retrieval import questions as q  # noqa: E402

PRIVATE = ROOT / "data" / "raw" / "questions"
STORE = PRIVATE / "collected.jsonl"
FROZEN = PRIVATE / "frozen"
TEMPLATES = ROOT / "data" / "karachi" / "retrieval" / "question_templates"
PUBLIC = ROOT / "data" / "karachi" / "retrieval" / "frozen_sets"
KNOWN = (
    ROOT / "data/karachi/retrieval/development_set.json",
    ROOT / "data/karachi/legal_corpus/coverage/question_bank.json",
)
SHARES = {q.Part.BLIND: 0.7, q.Part.CALIBRATION: 0.3}
EXAMPLES = [
    {
        "id": "EX-001",
        "scenario": "example tenancy repairs",
        "question": "EXAMPLE ONLY, delete this row: the roof of my rented flat leaks, who pays?",
        "language": "en",
        "domain": "tenancy",
        "material_facts": ["the flat is rented", "the roof leaks"],
        "missing_facts": ["whether the flat is in a cantonment"],
        "instruments": ["srpo-1979"],
        "evidence_groups": [["srpo-1979:s12"]],
        "coverage": "SUPPORTED",
        "sources": [],
        "origin": "SYNTHETIC_AI",
        "contributor": "P000",
    }
]


def read(path: Path) -> list[dict]:
    words = path.read_text(encoding="utf-8")
    return q.from_csv(words) if path.suffix.lower() == ".csv" else q.from_jsonl(words)


def store() -> list[q.Question]:
    if not STORE.exists():
        return []
    return [q.Question.model_validate(r) for r in q.from_jsonl(STORE.read_text(encoding="utf-8"))]


def save(rows: list[q.Question]) -> None:
    STORE.parent.mkdir(parents=True, exist_ok=True)
    partial = STORE.with_suffix(".tmp")
    partial.write_text(q.to_jsonl(rows), encoding="utf-8")
    partial.replace(STORE)


def corpus_check():
    """Whether a key such as srpo-1979:s15 names a stored provision."""
    import fnmatch

    from legal_index import local_engine
    from sqlalchemy import text

    with local_engine().connect() as connection:
        if connection.scalar(text("SELECT to_regclass('corpus_provisions')")) is None:
            raise CorpusError(
                "This database holds no laws. Set LOCAL_DATABASE_URL to the database of the "
                "corpus, or use --no-corpus to check everything except the provisions."
            )
        keys = set(
            connection.execute(text("SELECT DISTINCT citation_key FROM corpus_provisions"))
            .scalars()
        )  # fmt: skip
    return lambda key: key in keys or ("*" in key and bool(fnmatch.filter(keys, key)))


def templates(args) -> int:
    TEMPLATES.mkdir(parents=True, exist_ok=True)
    rows = [q.Question.model_validate(r) for r in EXAMPLES]
    (TEMPLATES / "questions.csv").write_text(q.to_csv(rows), encoding="utf-8-sig", newline="")
    (TEMPLATES / "questions.jsonl").write_text(q.to_jsonl(rows), encoding="utf-8", newline="\n")
    schema = json.dumps(q.Question.model_json_schema(), indent=1)
    (TEMPLATES / "question.schema.json").write_text(schema + "\n", encoding="utf-8", newline="\n")
    print("Written to", TEMPLATES)
    return 0


def _checked(args):
    known = None if args.no_corpus else corpus_check()
    rows, problems = q.validate(read(Path(args.file)), known)
    kept = [r for r in rows if not r.id.startswith("EX-")]
    print(f"{len(kept)} questions read, {len(problems)} problems")
    print("\n".join(f"  {p}" for p in problems))
    return kept, problems


def validate(args) -> int:
    return 1 if _checked(args)[1] else 0


def import_(args) -> int:
    rows, problems = _checked(args)
    if problems:
        print("Nothing was imported.")
        return 1
    old = store()
    ids = {r.id for r in old}
    if again := [r.id for r in rows if r.id in ids]:
        raise CorpusError(f"Already stored: {', '.join(again[:10])}. Nothing was imported.")
    if any(r.part for r in rows):
        raise CorpusError("Leave the part empty. The split command chooses it.")
    save([*old, *rows])
    print(f"Imported {len(rows)}. The store holds {len(old) + len(rows)}.")
    return 0


def copies(args) -> int:
    """Compares with each other and with every older question. Prints ids, never the text."""
    others = []
    for path in KNOWN:
        others += [
            (x["id"], x["question"]) for x in json.loads(path.read_text("utf-8"))["questions"]
        ]
    embed = None
    if args.meaning:
        from app.domains.karachi_property.retrieval import models

        embed = models.LocalEmbedder(models.spec(models.DEFAULT_EMBEDDER)).queries
    pairs = q.near_copies(store(), list(dict(others).items()), embed)
    print(json.dumps(pairs, indent=1))
    print(f"{len(pairs)} pairs. Read both texts, then use `join` for one situation.")
    return 0


def join(args) -> int:
    rows = store()
    byid = {r.id: r for r in rows}
    if missing := [i for i in args.ids if i not in byid]:
        raise CorpusError(f"Not in the store: {', '.join(missing)}")
    name = byid[args.ids[0]].scenario
    save([r.model_copy(update={"scenario": name}) if r.id in args.ids else r for r in rows])
    print(f"{len(args.ids)} questions now share one situation.")
    return 0


def status(args) -> int:
    print(json.dumps(q.summary(store()), indent=1))
    return 0


def split(args) -> int:
    rows = store()
    if FROZEN.exists() and any(FROZEN.iterdir()) and not args.again:
        raise CorpusError("A set is already frozen. New questions need a new store.")
    done = q.assign(rows, SHARES, args.seed)
    if problems := q.check_parts(done):
        raise CorpusError("; ".join(problems[:5]))
    save(done)
    return status(args)


def freeze(args) -> int:
    """Copy the blind part into a file that no command changes, and publish its fingerprint."""
    if not args.name.replace("-", "").isalnum():
        raise CorpusError("Use letters, digits and hyphens for the name")
    target = FROZEN / f"{args.name}.jsonl"
    if target.exists():
        raise CorpusError("This name is already frozen")
    every = store()
    if problems := q.check_parts(every):
        raise CorpusError("; ".join(problems[:5]))
    rows = [r for r in every if r.part == q.Part.BLIND and r.reviewer_status != "REJECTED"]
    if not rows:
        raise CorpusError("There are no blind questions to freeze")
    if drafts := [r.id for r in rows if r.coverage == "UNLABELLED" or r.reviewer_status == "DRAFT"]:
        raise CorpusError(f"{len(drafts)} blind questions have no reviewed labels yet")
    FROZEN.mkdir(parents=True, exist_ok=True)
    target.write_text(q.to_jsonl(rows), encoding="utf-8", newline="\n")
    PUBLIC.mkdir(parents=True, exist_ok=True)
    record = {
        "name": args.name,
        "frozen_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "sha256": q.fingerprint(rows),
        "summary": q.summary(rows),
        "lawyer_reviewed": sum(r.reviewer_status == "REVIEWED_BY_LAWYER" for r in rows),
    }
    (PUBLIC / f"{args.name}.json").write_text(
        json.dumps(record, indent=1) + "\n", encoding="utf-8", newline="\n"
    )
    print(json.dumps(record, indent=1))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    commands = parser.add_subparsers(required=True)
    for name, run in (("validate", validate), ("import", import_)):
        command = commands.add_parser(name)
        command.add_argument("file")
        command.add_argument("--no-corpus", action="store_true", help="skip the provision check")
        command.set_defaults(run=run)
    commands.add_parser("templates").set_defaults(run=templates)
    command = commands.add_parser("copies", help=copies.__doc__)
    command.add_argument("--meaning", action="store_true", help="also compare with the model")
    command.set_defaults(run=copies)
    command = commands.add_parser("join")
    command.add_argument("ids", nargs="+")
    command.set_defaults(run=join)
    commands.add_parser("status").set_defaults(run=status)
    command = commands.add_parser("split")
    command.add_argument("--seed", required=True)
    command.add_argument("--again", action="store_true")
    command.set_defaults(run=split)
    command = commands.add_parser("freeze", help=freeze.__doc__)
    command.add_argument("name")
    command.set_defaults(run=freeze)
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        return args.run(args)
    except (CorpusError, DatabaseConfigError) as error:
        print(f"{type(error).__name__}: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
