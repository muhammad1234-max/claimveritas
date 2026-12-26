"""Questions from people: their format, their checks, and the freeze before a blind test.

A question keeps where it came from and which real situation it describes. All wordings of one
situation stay in one part, so a paraphrase can never move from development into a blind test.
"""

import csv
import hashlib
import io
import json
import re
from collections import Counter, defaultdict
from collections.abc import Callable, Iterable
from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from ..legal_corpus.sources import CorpusError
from .planner import DOMAINS


class Part(StrEnum):
    DEVELOPMENT = "development"  # May be read and used for every choice.
    DIAGNOSTIC = "diagnostic"  # Seen before. Shows regressions, proves nothing new.
    CALIBRATION = "calibration"  # Only for thresholds of the evidence status.
    BLIND = "blind"  # Nobody who changes the search may read it. Used once.


class Origin(StrEnum):
    PERSON = "PERSON"  # A person outside the project wrote or said it.
    PUBLIC_REWORDED = "PUBLIC_REWORDED"  # From a public place, in new words.
    OWNER = "OWNER"
    SYNTHETIC_AI = "SYNTHETIC_AI"


INDEPENDENT = {Origin.PERSON, Origin.PUBLIC_REWORDED}
LANGUAGES = ("en", "roman-ur", "ur", "mixed")
JURISDICTIONS = (
    "UNKNOWN", "SBCA_AREA", "CANTONMENTS", "CLIFTON_CANTONMENT", "DHA_KARACHI", "DHA_CITY",
    "KDA_AREA", "MDA_AREA", "LDA_AREA", "RAILWAY_LAND", "PORT_LAND", "FEDERAL_LAND",
    "NOT_KARACHI",
)  # fmt: skip
COVERAGE = ("SUPPORTED", "PARTLY_SUPPORTED", "NOT_IN_CORPUS", "NEEDS_CLARIFICATION", "UNLABELLED")
REVIEW = ("DRAFT", "REVIEWED", "REVIEWED_BY_LAWYER", "REJECTED")
KEY = re.compile(r"[a-z0-9][a-z0-9-]*:[A-Za-z0-9_.*-]+")
PRIVATE = {
    "a CNIC number": re.compile(r"\b\d{5}[- ]?\d{7}[- ]?\d\b"),
    "a phone number": re.compile(r"(?:\+?92|\b0)[- ]?3\d{2}[- ]?\d{3}[- ]?\d{4}\b"),
    "an e-mail address": re.compile(r"[\w.+-]+@[\w-]+\.\w+"),
    "an exact address": re.compile(
        r"\b(?:house|flat|plot|shop|makan|ghar|bungalow)\s*(?:no\.?|number|#|num)\s*[A-Z]?-?\d+"
        r"|\b(?:plot|flat|house|shop)\s+[A-Z]{1,3}-\d+",
        re.I,
    ),
    "a name with a title": re.compile(r"\b(?:Mr|Mrs|Ms|Dr|Haji|Sheikh|Syed)\.? [A-Z][a-z]+"),
}


class Question(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    id: str = Field(pattern=r"^[A-Z]{1,4}-?\d{3,5}$")
    scenario: str = Field(min_length=1, max_length=60, description="One name for one situation")
    source_question: str | None = Field(None, description="The id it was reworded from")
    question: str = Field(min_length=3, max_length=1000)
    language: str
    domain: str
    jurisdiction: list[str] = ["UNKNOWN"]
    material_facts: list[str] = []
    missing_facts: list[str] = []
    instruments: list[str] = []
    evidence_groups: list[list[str]] = []  # One group for each legal point. Any member settles it.
    supporting: list[str] = []
    exceptions: list[str] = []
    amendments: list[str] = []
    coverage: str = "UNLABELLED"
    sources: list[str] = []  # Address and page, such as https://...pdf#page=12
    origin: Origin
    contributor: str = Field(pattern=r"^[A-Za-z]+\d{1,4}$", description="A code, never a name")
    reviewer_status: str = "DRAFT"
    reviewed_at: datetime | None = None
    part: Part | None = None

    @field_validator("language")
    @classmethod
    def known_language(cls, value):
        return _one_of(value, LANGUAGES)

    @field_validator("domain")
    @classmethod
    def known_domain(cls, value):
        return _one_of(value, (*DOMAINS, "outside_the_corpus"))

    @field_validator("coverage")
    @classmethod
    def known_coverage(cls, value):
        return _one_of(value, COVERAGE)

    @field_validator("reviewer_status")
    @classmethod
    def known_review(cls, value):
        return _one_of(value, REVIEW)

    @field_validator("jurisdiction")
    @classmethod
    def known_areas(cls, value):
        return [_one_of(x, JURISDICTIONS) for x in value]

    @field_validator("evidence_groups", "supporting", "exceptions", "amendments")
    @classmethod
    def written_as_keys(cls, value):
        for item in value:
            for key in item if isinstance(item, list) else [item]:
                if not KEY.fullmatch(key):
                    raise ValueError(f"{key!r} is not a provision such as srpo-1979:s15")
        return value

    @field_validator("sources")
    @classmethod
    def web_addresses(cls, value):
        if bad := [x for x in value if not re.match(r"https?://\S+$", x)]:
            raise ValueError(f"{bad[0]!r} is not a web address")
        return value

    @model_validator(mode="after")
    def complete(self):
        if self.coverage in {"SUPPORTED", "PARTLY_SUPPORTED"} and not self.evidence_groups:
            raise ValueError("A supported question needs at least one provision")
        if self.coverage in {"NOT_IN_CORPUS", "NEEDS_CLARIFICATION"} and self.evidence_groups:
            raise ValueError("A question without support cannot name provisions as its answer")
        if self.reviewer_status.startswith("REVIEWED") and not self.reviewed_at:
            raise ValueError("A reviewed question needs the time of the review")
        return self

    def private_data(self) -> list[str]:
        texts = " \n ".join([self.question, self.scenario, *self.material_facts])
        return [name for name, pattern in PRIVATE.items() if pattern.search(texts)]


def _one_of(value: str, allowed) -> str:
    if value not in allowed:
        raise ValueError(f"{value!r} must be one of {', '.join(allowed)}")
    return value


# Files. In CSV a list is written with "|" between its items and ";" between evidence groups.

LISTS = {
    name for name, item in Question.model_fields.items()
    if str(item.annotation).startswith("list") and name != "evidence_groups"
}  # fmt: skip
COLUMNS = list(Question.model_fields)


def from_csv(text: str) -> list[dict]:
    reader = csv.DictReader(io.StringIO(text.lstrip("\ufeff")))
    if missing := {"id", "question", "language", "domain", "origin"} - set(reader.fieldnames or ()):
        raise CorpusError(f"The file has no column {', '.join(sorted(missing))}")
    rows = []
    for raw in reader:
        row = {}
        for name, value in raw.items():
            value = (value or "").strip()
            if not value:
                continue
            if name == "evidence_groups":
                row[name] = [_split(g) for g in value.split(";") if g.strip()]
            else:
                row[name] = _split(value) if name in LISTS else value
        if row:
            rows.append(row)
    return rows


def to_csv(rows: Iterable[Question]) -> str:
    out = io.StringIO(newline="")
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(COLUMNS)
    for row in rows:
        data = row.model_dump(mode="json")
        writer.writerow(
            [
                "; ".join(" | ".join(g) for g in data[c]) if c == "evidence_groups"
                else " | ".join(data[c]) if c in LISTS else data[c] if data[c] is not None else ""
                for c in COLUMNS
            ]
        )  # fmt: skip
    return out.getvalue()


def _split(value: str) -> list[str]:
    return [x.strip() for x in value.split("|") if x.strip()]


def from_jsonl(text: str) -> list[dict]:
    return [json.loads(line) for line in text.lstrip("\ufeff").splitlines() if line.strip()]


def to_jsonl(rows: Iterable[Question]) -> str:
    return "".join(json.dumps(r.model_dump(mode="json"), ensure_ascii=False) + "\n" for r in rows)


def validate(rows: list[dict], known_key: Callable[[str], bool] | None = None):
    """Checked questions and a list of problems. A problem names the row and never the text."""
    good, problems, seen = [], [], set()
    for n, raw in enumerate(rows, 1):
        name = raw.get("id") or f"row {n}"
        raw = {"scenario": name, "contributor": "P0", **raw}
        try:
            row = Question.model_validate(raw)
        except ValueError as error:
            details = getattr(error, "errors", lambda: [])()
            problems += [
                f"{name}: {'.'.join(map(str, d['loc'])) or 'row'}: {d['msg']}" for d in details
            ] or [f"{name}: {type(error).__name__}"]
            continue
        problems += [f"{name}: the text holds {x}. Take it out." for x in row.private_data()]
        if row.id in seen:
            problems.append(f"{name}: this id is used twice")
        seen.add(row.id)
        if known_key:
            keys = {*sum(row.evidence_groups, []), *row.supporting, *row.exceptions}
            problems += [f"{name}: {k} is not in the corpus" for k in sorted(keys)
                         if not known_key(k)]  # fmt: skip
        good.append(row)
    return good, problems


# Near copies


def words(text: str) -> frozenset[str]:
    return frozenset(re.findall(r"[^\W_]{3,}", text.casefold()))


def near_copies(
    rows: list[Question], others: list[tuple[str, str]], embed=None,
    *, share: float = 0.6, closeness: float = 0.92,
) -> list[dict]:  # fmt: skip
    """Pairs for a person to look at: many equal words, or a close meaning."""
    own = [(r.id, r.question, r.scenario) for r in rows]
    every = own + [(i, q, "") for i, q in others]
    vectors = embed([q for _, q, _ in every]) if embed else None
    found = []
    for a, (first, text, scenario) in enumerate(own):
        for b in range(a + 1, len(every)):
            second, other, group = every[b]
            if group and group == scenario:
                continue  # Already known to be one situation.
            x, y = words(text), words(other)
            same = len(x & y) / max(1, len(x | y))
            close = float(vectors[a] @ vectors[b]) if vectors is not None else 0.0
            if same >= share or close >= closeness:
                found.append(
                    {"first": first, "second": second, "equal_words": round(same, 3),
                     "closeness": round(close, 3) if embed else None}
                )  # fmt: skip
    return sorted(found, key=lambda x: (-(x["closeness"] or 0), -x["equal_words"], x["first"]))


# Parts


def scenarios(rows: list[Question]) -> dict[str, str]:
    """The group of every question: one scenario name, or a chain of rewordings."""
    parent = {}

    def root(x):
        while parent.setdefault(x, x) != x:
            x = parent[x]
        return x

    for r in rows:
        parent[root(f"q:{r.id}")] = root(f"s:{r.scenario}")
        if r.source_question:
            parent[root(f"q:{r.source_question}")] = root(f"q:{r.id}")
    return {r.id: root(f"q:{r.id}") for r in rows}


def assign(rows: list[Question], shares: dict[Part, float], seed: str) -> list[Question]:
    """Give every group one part. A SHA-256 decides, so the choice cannot be steered."""
    if abs(sum(shares.values()) - 1) > 1e-9:
        raise CorpusError("The shares must add up to 1")
    groups = scenarios(rows)
    origin = defaultdict(set)
    for r in rows:
        origin[groups[r.id]].add(r.origin)
    done = []
    for r in rows:
        point = int(hashlib.sha256(f"{seed}:{groups[r.id]}".encode()).hexdigest()[:12], 16) / 16**12
        part = Part.DEVELOPMENT
        for name, share in shares.items():
            part = name
            if point < share:
                break
            point -= share
        if part == Part.BLIND and not origin[groups[r.id]] <= INDEPENDENT:
            part = Part.DEVELOPMENT  # An AI or the owner wrote it, so it is not independent.
        done.append(r.model_copy(update={"part": part}))
    return done


def check_parts(rows: list[Question]) -> list[str]:
    """One group in two parts, or a blind question that is not independent, stops a freeze."""
    groups, parts = scenarios(rows), defaultdict(set)
    for r in rows:
        parts[groups[r.id]].add(r.part)
    problems = [
        f"{r.id}: its situation is in more than one part"
        for r in rows
        if len(parts[groups[r.id]]) > 1
    ]
    problems += [
        f"{r.id}: a blind question must come from an independent person"
        for r in rows if r.part == Part.BLIND and r.origin not in INDEPENDENT
    ]  # fmt: skip
    return problems


def fingerprint(rows: list[Question]) -> str:
    data = [r.model_dump(mode="json") for r in sorted(rows, key=lambda r: r.id)]
    return hashlib.sha256(
        json.dumps(data, sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()


ACCEPTED = {
    "SUPPORTED": ("RELEVANT_EVIDENCE_FOUND", "PARTIAL_EVIDENCE_FOUND", "SOURCE_VERSION_UNCERTAIN",
                  "CONFLICTING_SOURCES"),
    "PARTLY_SUPPORTED": ("PARTIAL_EVIDENCE_FOUND", "SOURCE_VERSION_UNCERTAIN",
                         "INSUFFICIENT_EVIDENCE"),
    "NOT_IN_CORPUS": ("OUTSIDE_CORPUS_COVERAGE", "INSUFFICIENT_EVIDENCE"),
    "NEEDS_CLARIFICATION": ("CLARIFICATION_NEEDED", "JURISDICTION_UNCLEAR"),
    "UNLABELLED": (),
}  # fmt: skip


def for_evaluation(row: Question) -> dict:
    """The form that the benchmark reads."""
    return {
        "id": row.id, "language": row.language, "domain": row.domain, "type": "natural",
        "question": row.question, "evidence_groups": row.evidence_groups,
        "supporting": [*row.supporting, *row.exceptions],
        "accepted_coverage": list(ACCEPTED[row.coverage]),
        "jurisdiction": row.jurisdiction, "coverage": row.coverage,
    }  # fmt: skip


def summary(rows: list[Question]) -> dict:
    return {
        "questions": len(rows),
        "scenarios": len(set(scenarios(rows).values())),
        **{
            name: dict(Counter(str(getattr(r, name)) for r in rows).most_common())
            for name in ("part", "origin", "language", "domain", "coverage", "reviewer_status")
        },
    }
