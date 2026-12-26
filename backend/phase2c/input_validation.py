"""Check the benchmark files. Problems name an id and a rule, and never repeat a question."""

import csv
import io
import re
from collections import Counter

from .integrity import IntegrityError, sha256_text
from .schemas import ACTIONS, LANGUAGES, RUN_FIELDS

ARABIC = re.compile(r"[\u0600-\u06ff]")
BROKEN = re.compile("\ufffd|[\u00c3\u00d8\u00d9][\u0080-\u00bf]")
SPACE = re.compile(r"\s+")


def read_csv(data: bytes) -> list[dict]:
    text = data.decode("utf-8-sig")  # Raises on a byte that is not UTF-8.
    rows = list(csv.DictReader(io.StringIO(text, newline=""), strict=True))
    if any(None in r or None in r.values() for r in rows):
        raise IntegrityError("A row has more or fewer fields than the header")
    return rows


def structure(rows: list[dict]) -> dict:
    """Field names, types and how often they are filled. No content."""
    fields: dict[str, dict] = {}
    for row in rows:
        for name, value in row.items():
            found = fields.setdefault(name, {"types": Counter(), "filled": 0, "longest": 0})
            found["types"][type(value).__name__] += 1
            found["filled"] += value not in (None, "", [], {})
            found["longest"] = max(found["longest"], len(str(value)))
    return {
        k: {"types": dict(v["types"]), "filled": v["filled"], "longest": v["longest"]}
        for k, v in fields.items()
    }


def blind_only(rows: list[dict]) -> list[dict]:
    """What the runner may see. Everything else in the questions file is left behind."""
    return [{"id": r["id"], "question": r["question"]} for r in rows]


def validate(blind: list[dict], key: list[dict], *, expected: int, groups: dict | None = None,
             lane_field: str = "lane") -> dict:  # fmt: skip
    problems = []
    for name, rows in (("blind", blind), ("key", key)):
        ids = [r.get("id") for r in rows]
        problems += [f"{name}: id {i} is used twice" for i, n in Counter(ids).items() if n > 1]
        problems += [f"{name}: a row has no id" for i in ids if not i]
        if len(rows) != expected:
            problems.append(f"{name}: {len(rows)} rows and not {expected}")
        for r in rows:
            question = r.get("question")
            if not isinstance(question, str) or not question.strip():
                problems.append(f"{name}: {r.get('id')} has no question")
            elif BROKEN.search(question):
                problems.append(f"{name}: {r['id']} has damaged characters")
    extra = {f for r in blind for f in r} - RUN_FIELDS
    if extra:
        problems.append(f"blind: other fields {sorted(extra)}")
    left, right = ({r.get("id"): r.get("question") for r in x} for x in (blind, key))
    problems += [f"{i}: only in one file" for i in sorted(left.keys() ^ right.keys(), key=str)]
    problems += [f"{i}: the question differs" for i in left.keys() & right.keys()
                 if left[i] != right[i]]  # fmt: skip
    for r in key:
        if r.get("expected_action") not in ACTIONS:
            problems.append(f"{r.get('id')}: unknown expected action")
        language = r.get("language")
        if language not in LANGUAGES:
            problems.append(f"{r.get('id')}: unknown language")
        elif (language == "Urdu") != bool(ARABIC.search(r.get("question") or "")):
            problems.append(f"{r.get('id')}: the script does not fit the language")
    lanes = dict(Counter(r.get(lane_field) for r in key))
    if groups is not None and lanes != groups:
        problems.append("The evaluation groups are not the expected ones")
    return {
        "questions": len(blind),
        "problems": sorted(problems),
        "languages": dict(Counter(r.get("language") for r in key)),
        "actions": dict(Counter(r.get("expected_action") for r in key)),
        "groups": lanes,
        "topics": dict(Counter(r.get("topic") for r in key)),
        "question_text_sha256": sha256_text("\n".join(f"{i}\t{left[i]}" for i in sorted(left))),
    }


def plain(text: str) -> str:
    return SPACE.sub(" ", re.sub(r"[^\w\s]", " ", text.casefold())).strip()


def exact_copies(questions: list[dict], others: list[tuple[str, str, str]]) -> list[dict]:
    """Equal after case, spaces and punctuation are taken out."""
    known: dict[str, list] = {}
    for source, name, text in others:
        known.setdefault(plain(text), []).append((source, name))
    return [
        {"id": q["id"], "source": source, "other": name}
        for q in questions
        for source, name in known.get(plain(q["question"]), [])
    ]


def near_copies(questions, others, vectors=None, *, share: float, closeness: float) -> list[dict]:
    """The rule of the Phase 2B question tool: many equal words, or a close meaning.

    `vectors` is a pair of arrays with one normalised row for each question and each older one.
    """
    words = [frozenset(re.findall(r"[^\W_]{3,}", x.casefold()))
             for x in [q["question"] for q in questions] + [t for _, _, t in others]]  # fmt: skip
    close = vectors[0] @ vectors[1].T if vectors is not None else None
    found = []
    for a, q in enumerate(questions):
        for b, (source, name, _) in enumerate(others):
            x, y = words[a], words[len(questions) + b]
            same = len(x & y) / max(1, len(x | y))
            meaning = float(close[a, b]) if close is not None else 0.0
            if same >= share or meaning >= closeness:
                found.append({"id": q["id"], "source": source, "other": name,
                              "equal_words": round(same, 3), "closeness": round(meaning, 3),
                              "by_words": same >= share})  # fmt: skip
    return found
