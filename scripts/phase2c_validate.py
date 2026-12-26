"""Bring the two delivered files into the expected form, and check them without showing them.

    phase2c_validate.py convert --questions Q.csv --key K.csv    keep the originals, write JSONL
    phase2c_validate.py structure                                field names, types, masked shapes
    phase2c_validate.py check                                    all checks and the overlap

Nothing here prints a question, an answer or a legal reference.
"""

import argparse
import json
import re
import shutil
import sys
from collections import Counter
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY / "backend"))

from phase2c import input_validation, integrity  # noqa: E402
from phase2c.integrity import IntegrityError  # noqa: E402
from phase2c.workspace import WORKSPACE, current_run, snapshot_of, use_snapshot  # noqa: E402

BLIND = WORKSPACE / "blind" / "Karachi_Blind_150.jsonl"
KEY = WORKSPACE / "private" / "ClaimVeritas_Phase2C_Key_150.jsonl"
ORIGINALS = WORKSPACE / "private" / "originals"
EXPECTED = {"questions": 150, "groups": [80, 48, 12, 10]}


def sealed_protocol() -> dict:
    run = current_run()
    seal = integrity.read_json(run / "protocol_seal.json")
    integrity.check_file(run / "evaluation_protocol.json", seal["sha256"])
    return integrity.read_json(run / "evaluation_protocol.json")


def convert(args) -> int:
    sealed_protocol()  # The protocol must be closed before a benchmark file is opened.
    ORIGINALS.mkdir(parents=True, exist_ok=True)
    record = {"converted_at": integrity.now(), "originals": {}}
    kept = {}
    for name, source in (("questions", args.questions), ("key", args.key)):
        before = integrity.sha256_file(source)
        target = ORIGINALS / source.name
        shutil.copyfile(source, target)
        integrity.check_file(target, before)
        integrity.read_only(target)
        kept[name] = input_validation.read_csv(target.read_bytes())
        record["originals"][name] = {"file": source.name, "sha256": before,
                                     "bytes": source.stat().st_size}  # fmt: skip
        integrity.check_file(source, before)
    record["blind_sha256"] = integrity.write_lines(
        BLIND, input_validation.blind_only(kept["questions"]), seal=True
    )
    record["key_sha256"] = integrity.write_lines(KEY, kept["key"], seal=True)
    record["left_out_of_blind"] = sorted(set(kept["questions"][0]) - {"id", "question"})
    integrity.write_json(current_run() / "conversion.json", record, seal=True)
    print(json.dumps(record, indent=1))
    return 0


def mask(value: str) -> str:
    """The shape of a text: letters and digits are replaced, signs stay."""
    value = re.sub(r"[A-Z]", "A", re.sub(r"[^\W\d_A-Z]", "a", value))
    value = re.sub(r"a{2,}", "a+", re.sub(r"\d", "9", value))
    return re.sub(r"A{2,}", "A+", value)


def structure(args) -> int:
    rows = integrity.read_lines(KEY)
    print(json.dumps(input_validation.structure(rows), indent=1))
    for name in args.masked or []:
        shapes = Counter(mask(r[name])[:300] for r in rows)
        print(name, len(shapes), "shapes")
        for shape, n in shapes.most_common(8):
            print(f"  {n}x {shape}")
    for name in args.values or []:
        if name not in {"language", "topic", "expected_action", "lane", "source_status",
                        "lawyer_reviewed", "scorable_as_gold"}:  # fmt: skip
            raise IntegrityError("Only fields with a few fixed values may be listed")
        print(name, dict(Counter(r[name] for r in rows)))
    return 0


def older_questions(snapshot: Path) -> list[tuple[str, str, str]]:
    found = []
    data = snapshot / "data" / "karachi"
    bank = integrity.read_json(data / "legal_corpus/coverage/question_bank.json")["questions"]
    for q in bank:
        found.append(("bank_held_out" if q.get("held_out") else "bank", q["id"], q["question"]))
    for name in ("development_set", "challenge/multilingual", "challenge/unsupported",
                 "challenge/areas"):  # fmt: skip
        rows = integrity.read_json(data / "retrieval" / f"{name}.json")["questions"]
        found += [(name, q["id"], q["question"]) for q in rows]
    return found


def check(args) -> int:
    run, protocol = current_run(), sealed_protocol()
    blind, key = integrity.read_lines(BLIND), integrity.read_lines(KEY)
    out = input_validation.validate(blind, key, expected=EXPECTED["questions"],
                                    lane_field=args.lane)  # fmt: skip
    out["group_sizes_as_expected"] = sorted(out["groups"].values(), reverse=True) == sorted(
        EXPECTED["groups"], reverse=True
    )
    out["languages_as_expected"] = set(out["languages"].values()) == {50}
    out["fields"] = input_validation.structure(key)
    out["files"] = {"blind": {"sha256": integrity.sha256_file(BLIND)},
                    "key": {"sha256": integrity.sha256_file(KEY)}}  # fmt: skip
    out["checked_at"] = integrity.now()
    integrity.write_json(run / "dataset_validation.json", out, seal=True)

    snapshot = snapshot_of(integrity.read_json(run / "freeze_manifest.json"))
    use_snapshot(snapshot)
    from app.domains.karachi_property.retrieval import models

    old = older_questions(snapshot)
    embed = models.LocalEmbedder(models.spec(models.DEFAULT_EMBEDDER), threads=4).queries
    vectors = (embed([q["question"] for q in blind]), embed([t for _, _, t in old]))
    exact = input_validation.exact_copies(blind, old)
    near = input_validation.near_copies(blind, old, vectors, share=0.6, closeness=0.92)
    inside = input_validation.exact_copies(
        blind, [("blind", q["id"], q["question"]) for q in blind]
    )
    overlap = {
        "rule": protocol["overlap"],
        "older_questions": dict(Counter(s for s, _, _ in old)),
        "exact": exact,
        "near": near,
        "repeated_inside_the_benchmark": [x for x in inside if x["id"] != x["other"]],
        "flagged": sorted({x["id"] for x in (*exact, *near)}),
        "flagged_by_words": sorted({x["id"] for x in near if x["by_words"]}),
    }
    integrity.write_json(run / "overlap_analysis.json", overlap, seal=True)
    print(json.dumps({k: v for k, v in out.items() if k != "fields"}, indent=1))
    print(json.dumps({
        "exact": len(exact), "near_pairs": len(near), "flagged_questions": len(overlap["flagged"]),
        "flagged_by_words": len(overlap["flagged_by_words"]),
        "near_by_source": dict(Counter(x["source"] for x in near)),
        "repeated_inside": len(overlap["repeated_inside_the_benchmark"]),
    }, indent=1))  # fmt: skip
    return 1 if out["problems"] else 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    commands = parser.add_subparsers(required=True)
    part = commands.add_parser("convert")
    part.add_argument("--questions", type=Path, required=True)
    part.add_argument("--key", type=Path, required=True)
    part.set_defaults(go=convert)
    part = commands.add_parser("structure")
    part.add_argument("--masked", nargs="*")
    part.add_argument("--values", nargs="*")
    part.set_defaults(go=structure)
    part = commands.add_parser("check")
    part.add_argument("--lane", default="lane")
    part.set_defaults(go=check)
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    return args.go(args)


if __name__ == "__main__":
    sys.exit(main())
