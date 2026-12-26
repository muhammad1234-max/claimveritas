"""Phase 2B: collected questions are checked, grouped, split and frozen without leaks."""

import json
from collections import defaultdict

import pytest

from app.domains.karachi_property.legal_corpus.sources import CorpusError
from app.domains.karachi_property.retrieval import questions as q

SHARES = {q.Part.BLIND: 0.7, q.Part.CALIBRATION: 0.3}


def row(n, **changes):
    base = {
        "id": f"P-{n:03}", "scenario": f"case {n}", "question": f"Unique question number{n}x here",
        "language": "en", "domain": "tenancy", "evidence_groups": [["srpo-1979:s15"]],
        "coverage": "SUPPORTED", "origin": "PERSON", "contributor": "P001",
    }  # fmt: skip
    return base | changes


def made(*rows):
    good, problems = q.validate(list(rows))
    assert not problems
    return good


@pytest.mark.parametrize(
    ("changes", "problem"),
    [
        ({"question": "My CNIC is 42101-1234567-1, who owns it?"}, "CNIC"),
        ({"question": "Call me on 0300-1234567 about the flat"}, "phone"),
        ({"question": "Who owns house number 12 here?"}, "address"),
        ({"language": "fr"}, "language"),
        ({"evidence_groups": [["section 15"]]}, "not a provision"),
        ({"evidence_groups": []}, "at least one provision"),
        ({"reviewer_status": "REVIEWED"}, "time of the review"),
        ({"contributor": "Ali Khan"}, "contributor"),
        ({"notes": "extra"}, "notes"),
    ],
)
def test_bad_rows_are_named_without_their_text(changes, problem):
    _good, problems = q.validate([row(1, **changes)])
    assert len(problems) >= 1 and problem in " ".join(problems)
    assert "4210" not in " ".join(problems) and "0300" not in " ".join(problems)


def test_unknown_provisions_and_repeated_ids_are_reported():
    _good, problems = q.validate([row(1), row(1)], lambda key: False)
    assert any("used twice" in p for p in problems)
    assert any("not in the corpus" in p for p in problems)


def test_csv_and_jsonl_keep_every_field():
    rows = made(
        row(1, evidence_groups=[["a:s1", "a:s2"], ["b:s3"]], material_facts=["one", "two"]),
        row(2, question="مالک مکان نے گھر خالی کروا لیا", language="ur"),
    )
    assert made(*q.from_csv(q.to_csv(rows))) == rows
    assert made(*q.from_jsonl(q.to_jsonl(rows))) == rows


def test_one_situation_never_reaches_two_parts():
    rows = made(*(row(n, scenario=f"case {n // 3}") for n in range(90)),
                row(200, scenario="other words", source_question="P-004"))  # fmt: skip
    done = q.assign(rows, SHARES, "seed")
    parts = defaultdict(set)
    for r in done:
        parts[r.scenario].add(r.part)
    assert all(len(p) == 1 for p in parts.values())
    assert parts["other words"] == parts["case 1"]
    assert {r.part for r in done} == {q.Part.BLIND, q.Part.CALIBRATION}
    assert q.assign(rows, SHARES, "seed") == done and not q.check_parts(done)


@pytest.mark.parametrize("origin", ["SYNTHETIC_AI", "OWNER"])
def test_questions_from_inside_the_project_are_never_blind(origin):
    done = q.assign(made(*(row(n, origin=origin) for n in range(40))), SHARES, "seed")
    assert q.Part.BLIND not in {r.part for r in done}
    forced = [done[0].model_copy(update={"part": q.Part.BLIND})]
    assert "independent" in q.check_parts(forced)[0]


def test_near_copies_are_shown_by_id():
    rows = made(
        row(1, question="My landlord wants the shop back before the lease ends"),
        row(2, question="The landlord wants my shop back before the lease ends"),
        row(3, question="Stamp paper for a gift"),
    )
    found = q.near_copies(rows, [("D-1", "stamp paper for the gift")])
    assert [(x["first"], x["second"]) for x in found] == [("P-001", "P-002"), ("P-003", "D-1")]


def test_the_fingerprint_changes_with_any_label():
    rows = made(row(1), row(2))
    changed = [rows[0], rows[1].model_copy(update={"evidence_groups": [["srpo-1979:s9"]]})]
    assert q.fingerprint(rows) == q.fingerprint(rows[::-1]) != q.fingerprint(changed)


@pytest.fixture
def workflow(tmp_path, monkeypatch):
    import sys

    root = q.__file__.split("backend")[0]
    monkeypatch.syspath_prepend(f"{root}scripts")
    sys.modules.pop("question_set", None)
    import question_set

    for name, place in (("STORE", "store.jsonl"), ("FROZEN", "frozen"), ("PUBLIC", "public")):
        monkeypatch.setattr(question_set, name, tmp_path / place)

    def command(*words):
        monkeypatch.setattr(sys, "argv", ["question_set.py", *map(str, words)])
        return question_set.main()

    return command, question_set, tmp_path


def test_the_whole_path_from_a_file_to_a_frozen_set(workflow, capsys):
    command, module, folder = workflow
    file = folder / "filled.jsonl"
    rows = [row(n, reviewer_status="REVIEWED", reviewed_at="2026-01-05T10:00:00Z",
                question=f"Private words {n}") for n in range(30)]  # fmt: skip
    file.write_text("\n".join(map(json.dumps, rows)), encoding="utf-8")
    assert command("import", "--no-corpus", file) == 0
    assert command("import", "--no-corpus", file) == 2  # The same ids again.
    assert command("split", "--seed", "word") == 0
    assert command("freeze", "first") == 0
    assert command("freeze", "first") == 2 and command("split", "--seed", "luck") == 2
    public = (folder / "public" / "first.json").read_text(encoding="utf-8")
    assert "Private words" not in public + capsys.readouterr().out
    frozen = module.read(folder / "frozen" / "first.jsonl")
    assert json.loads(public)["sha256"] == q.fingerprint(made(*frozen))


def test_unreviewed_blind_questions_cannot_be_frozen(workflow):
    command, _module, folder = workflow
    file = folder / "filled.jsonl"
    file.write_text("\n".join(json.dumps(row(n)) for n in range(20)), encoding="utf-8")
    assert command("import", "--no-corpus", file) == 0
    assert command("split", "--seed", "word") == 0
    assert command("freeze", "early") == 2


def test_the_shares_must_be_complete():
    with pytest.raises(CorpusError):
        q.assign([], {q.Part.BLIND: 0.5}, "seed")
