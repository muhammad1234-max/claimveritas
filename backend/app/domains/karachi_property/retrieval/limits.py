"""Kinds of question that a collection of laws cannot settle, and what would be needed.

Each rule describes a kind of request. No rule names a test question. The search still runs, and
these rules only change what the result says about its own reach.
"""

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Limit:
    name: str
    asked: re.Pattern
    status: str
    missing: str
    hard: bool = True  # Hard: the law cannot answer it. Soft: the law helps, with a warning.


def _limit(name, asked, status, missing, hard=True):
    return Limit(name, re.compile(asked, re.I | re.S), status, missing, hard)


LIMITS = (
    _limit(
        "RECORD_OF_ONE_PROPERTY",
        r"\b(?:is|are|was)\b.{0,40}\b(?:this|my|our|the|plot|house|society|project|scheme)\b.{0,50}"
        r"\b(?:genuine|illegal or|approved(?! plan)|on the .{0,20}list|clear title|real owner"
        r"|legal or"
        r"|legit|blacklist\w*)\b(?!.*\bdemolish)"
        r"|\breal owner of\b|\bcheck online\b|\b(?:has a|have a|clear) clear title|\bclear title\b"
        r"|\bis (?:my|this|our) (?:property|plot|house|building) (?:commercial|residential"
        r"|approved)",
        "OUTSIDE_CORPUS_COVERAGE",
        "The official record of the property, project or society named. Laws do not hold it.",
    ),
    _limit(
        "PREDICTION",
        r"\bwill (?:i|we|the (?:judge|court)|my)\b.{0,40}\b(?:win|lose|decide|favou?r|succeed)\b"
        r"|\bchances? of (?:winning|success)|\bcase jeet",
        "OUTSIDE_CORPUS_COVERAGE",
        "Nobody can read the result of a case from the law. A lawyer has to look at the facts.",
    ),
    _limit(
        "MARKET_PRICE",
        r"\bbe worth\b|\bhow much\b.{0,40}\bworth\b|\bworth (?:now|today|next)\b"
        r"|\bmarket (?:price|value|rate)\b|\b(?:price|worth|rate) of (?:a|my|the"
        r"|this)\b(?!.*\bincrease)"
        r"|\bhow much is (?:my|a|the) (?:plot|house|flat)|\bkitne ka (?:hai|milega)",
        "OUTSIDE_CORPUS_COVERAGE",
        "Market prices. The collection holds laws and official documents only.",
    ),
    _limit(
        "ENFORCEMENT_HISTORY",
        r"\b(?:fined|penali[sz]ed|convicted|prosecuted)\b.{0,40}\bany\b"
        r"|\bhas .{0,60}\b(?:fined|penali[sz]ed|taken action against)\b",
        "OUTSIDE_CORPUS_COVERAGE",
        "Decisions of the regulator in real cases. They are not in the collection.",
    ),
    _limit(
        "DOCUMENT_NOT_HELD",
        r"strategic development plan|\bksdp\b|president'?s order.{0,60}(?:dha|defen[cs]e)"
        r"|(?:dha|defen[cs]e).{0,60}president'?s order|land use map",
        "OUTSIDE_CORPUS_COVERAGE",
        "The document asked for is on the project's list of sources that could not be obtained.",
    ),
    _limit(
        "CHANGE_NOT_HELD",
        r"\b(?:2025|2026)\b.{0,60}\b(?:commercial use|change|amendment|notification)\b"
        r"|\b(?:change|amendment|notification)\b.{0,60}\b(?:of|in|from) (?:\w+ )?(?:2025|2026)\b",
        "OUTSIDE_CORPUS_COVERAGE",
        "Building rule changes of 2025 and 2026 that official sites did not supply.",
    ),
    _limit(
        "REAL_ESTATE_REGULATOR",
        r"real estate (?:regulator|regulatory)|\brera\b",
        "OUTSIDE_CORPUS_COVERAGE",
        "No Sindh law on a real estate regulator is in the collection. One Act for Islamabad is.",
    ),
    _limit(
        "EXACT_INHERITANCE_SHARE",
        r"(?:exact|how much|what|kitna).{0,30}(?:share|hissa).{0,60}"
        r"(?:daughter|son|widow|wife|sister|beti|behn|each)"
        r"|(?:divide|taqseem|تقسیم).{0,60}(?:sons? and daughters?|bet[ao]n?|heirs|بیٹ)"
        r"|(?:بیٹ|بہن).{0,60}(?:تقسیم|کتنا حصہ)",
        "PARTIAL_EVIDENCE_FOUND",
        "Shares under Muslim personal law. No statute sets them out, so an expert must confirm "
        "them.",
        hard=False,
    ),
    _limit(
        "CURRENT_RATE",
        r"\b(?:how much|rate|amount|kitna|kitni|percentage)\b.{0,50}\b(?:stamp|duty|tax|cvt|fee"
        r"|registration)\b"
        r"|\b(?:stamp duty|registration fee|property tax)\b.{0,40}\b(?:this year|now|current"
        r"|rate|202\d)",
        "SOURCE_VERSION_UNCERTAIN",
        "The rate in force this year. Finance Acts change it, and part of those pages is unread.",
        hard=False,
    ),
)


def limits_for(query: str) -> list[Limit]:
    return [item for item in LIMITS if item.asked.search(query)]
