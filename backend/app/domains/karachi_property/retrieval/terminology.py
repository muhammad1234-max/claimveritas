"""An audit of the hand-written topic list, and the choices of how much of it to use.

A pattern that fits one development question and nothing else may have been written for that
question. The audit marks such patterns by rule, not by taste, and the cleaned list leaves out
the long ones. `unseen` shows the list as a new question would meet it, which gives an honest
estimate from development questions alone.
"""

import json
import re
from collections.abc import Callable, Iterable
from dataclasses import replace
from functools import lru_cache
from pathlib import Path

from .glossary import CONCEPTS, Concept
from .vocabulary import ENGLISH, GRAMMAR, ROMAN

ROOT = Path(__file__).resolve().parents[5]
AUDIT = ROOT / "data" / "karachi" / "retrieval" / "terminology_audit.json"
CHOICES = ("none", "cleaned", "full")
URDU = re.compile(r"[\u0600-\u06ff]")
GAP = re.compile(r"\.(?:\*|\{)|\(\?[=!]")  # Two words with anything between them.
ABBREVIATION = re.compile(r"^\\b[a-z]{2,4}\\b$")
CLASSES = {
    "URDU": "Urdu script",
    "ROMAN_URDU": "Urdu in Latin letters",
    "ABBREVIATION": "Short form of a body, tax or document",
    "EVERYDAY_TERM": "One everyday word or fixed phrase",
    "LEGAL_TERM": "One word or fixed phrase that the laws use themselves",
    "WORD_PATTERN": "Words with a gap between them, matched by several questions or by none",
    "BENCHMARK_SPECIFIC": "Words with a gap that fit exactly one development question",
}


def alternatives(pattern: str) -> list[str]:
    """The top-level alternatives of one pattern of the list."""
    body = pattern.removeprefix("(?:").removesuffix(")")
    found, depth, start, in_set, n = [], 0, 0, False, 0
    while n < len(body):
        c = body[n]
        if c == "\\":
            n += 2
            continue
        if in_set:
            in_set = c != "]"
        elif c == "[":
            in_set = True
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
        elif c == "|" and depth == 0:
            found.append(body[start:n])
            start = n + 1
        n += 1
    return [*found, body[start:]]


def _plain(pattern: str) -> list[str]:
    return re.findall(r"[a-z]{3,}", re.sub(r"\\[a-z]", " ", pattern))


def classify(pattern: str, matched: int, in_laws: Callable[[str], bool]) -> str:
    if URDU.search(pattern):
        return "URDU"
    if ABBREVIATION.match(pattern):
        return "ABBREVIATION"
    if GAP.search(pattern):
        return "BENCHMARK_SPECIFIC" if matched == 1 else "WORD_PATTERN"
    words = _plain(pattern)
    if any((w in ROMAN or w in GRAMMAR) and w not in ENGLISH and not in_laws(w) for w in words):
        return "ROMAN_URDU"
    return "LEGAL_TERM" if words and all(in_laws(w) for w in words) else "EVERYDAY_TERM"


def audit(questions: Iterable[str], in_laws: Callable[[str], bool], phrase_in_laws) -> dict:
    """Every pattern with its class and the number of development questions that it fits."""
    questions = list(questions)
    rows = []
    for concept in CONCEPTS:
        for pattern in alternatives(concept.said.pattern):
            said = re.compile(pattern, re.I)
            matched = sum(bool(said.search(q)) for q in questions)
            kind = classify(pattern, matched, in_laws)
            rows.append(
                {
                    "concept": concept.name,
                    "pattern": pattern,
                    "class": kind,
                    "development_questions": matched,
                    "possibly_overfitted": matched == 1,
                    "kept_in_cleaned_list": kind != "BENCHMARK_SPECIFIC",
                }
            )
    laws = [
        {"concept": c.name, "law_words": c.law, "words_stand_together_in_a_law": phrase_in_laws(c)}
        for c in CONCEPTS
    ]
    return {"classes": CLASSES, "patterns": rows, "concepts": laws}


def _keep(concept: Concept, patterns: list[str]) -> Concept | None:
    if not patterns:
        return None
    return replace(concept, said=re.compile(rf"(?:{'|'.join(patterns)})", re.I))


@lru_cache(maxsize=1)
def cleaned() -> tuple[Concept, ...]:
    """The list without the patterns that the audit marks as written for one question."""
    dropped = {
        (r["concept"], r["pattern"])
        for r in json.loads(AUDIT.read_text(encoding="utf-8"))["patterns"]
        if not r["kept_in_cleaned_list"]
    }
    kept = (
        _keep(c, [p for p in alternatives(c.said.pattern) if (c.name, p) not in dropped])
        for c in CONCEPTS
    )
    return tuple(c for c in kept if c)


def concepts(choice: str) -> tuple[Concept, ...] | None:
    """None stands for the whole list."""
    if choice == "none":
        return ()
    return cleaned() if choice == "cleaned" else None


def unseen(text: str, others: list[str]) -> tuple[Concept, ...]:
    """The list as if `text` had never been read: only patterns that also fit another question.

    `others` holds the questions that share no expected provision with this one.
    """
    kept = []
    for concept in CONCEPTS:
        if not concept.said.search(text):
            kept.append(concept)
            continue
        patterns = [
            p
            for p in alternatives(concept.said.pattern)
            if not (said := re.compile(p, re.I)).search(text) or any(map(said.search, others))
        ]
        if found := _keep(concept, patterns):
            kept.append(found)
    return tuple(kept)
