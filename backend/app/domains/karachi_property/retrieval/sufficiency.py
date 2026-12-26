"""What a search result supports, in separate statements that are never mixed into one status.

Finding candidates, judging them, knowing the area, knowing the version and having checked words
are five different things. Phase 2A called evidence relevant when two kinds of search agreed.
Here a small rule, fitted on labelled development questions and on questions that the collection
cannot answer, decides whether candidates are likely relevant, only possible, or too weak. It
gives no percentage, because the examples are too few to promise one. Nothing here allows an
answer to be written.
"""

import json
import math
import re
from enum import StrEnum
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict

from . import jurisdiction
from .coverage import CoverageStatus
from .evidence import EvidencePackage, PackageBuilder

ROOT = Path(__file__).resolve().parents[5]
CHECK = ROOT / "data" / "karachi" / "retrieval" / "evidence_check.json"
MATRIX = ROOT / "data" / "karachi" / "legal_corpus" / "coverage" / "clarification_matrix.json"
FEATURES = ("model_best", "model_first", "lead", "meaning", "agreement", "topic")
CATEGORY = {
    "A": "BUILD", "B": "ZONE", "C": "RENT", "D": "SALE", "E": "TITLE", "F": "INHERIT",
    "G": "DISPUTE", "H": "BUILDER", "I": "CONSUMER", "J": "COOP", "K": "SPECIAL", "L": "TAX",
}  # fmt: skip
# Facts of the matrix that can be recognised when the question already gives them.
GIVEN = (
    (re.compile(r"\barea\b|lessor", re.I), None),  # Decided by the jurisdiction result.
    (re.compile(r"plot size", re.I), re.compile(r"\d+\s*(?:sq|squar|yard|gaz|marla|گز)", re.I)),
    (re.compile(r"\bdates?\b|year", re.I), re.compile(r"\b(?:19|20)\d\d\b")),
    (re.compile(r"paid", re.I), re.compile(r"\b\d[\d,]{3,}\b|\b\d+ ?(?:lakh|lac|crore|%)", re.I)),
    (re.compile(r"agreement|deed|written", re.I),
     re.compile(r"agreement|deed|contract|registr|muahida|معاہد|رجسٹر", re.I)),
    (re.compile(r"approved plan", re.I), re.compile(r"\bplan\b|naqsh|naksh|نقش", re.I)),
)  # fmt: skip


class RetrievalStatus(StrEnum):
    EXACT_PROVISION_FOUND = "EXACT_PROVISION_FOUND"
    CANDIDATES_FOUND = "CANDIDATES_FOUND"
    NOTHING_FOUND = "NOTHING_FOUND"


class Evidence(StrEnum):
    NAMED_BY_THE_QUESTION = "NAMED_BY_THE_QUESTION"
    LIKELY_RELEVANT = "LIKELY_RELEVANT"
    POSSIBLY_RELEVANT = "POSSIBLY_RELEVANT"
    INSUFFICIENT = "INSUFFICIENT"
    OUTSIDE_COLLECTION = "OUTSIDE_COLLECTION"


class Version(StrEnum):
    NOT_CONFIRMED = "CURRENT_VERSION_NOT_CONFIRMED"
    CHANGES_MISSING = "CHANGES_KNOWN_TO_BE_MISSING"
    HISTORICAL = "HISTORICAL_LAW"
    DATE_ASKED = "PAST_DATE_ASKED_AND_NOT_CONFIRMED"
    UNKNOWN = "NO_PROVISION"


class Quotation(StrEnum):
    VERIFIED = "WORDS_MATCH_THE_STORED_SOURCE"
    PARTLY = "SOME_RESULTS_ARE_UNCHECKED_SCANS"
    UNCHECKED = "ONLY_UNCHECKED_SCANS"
    NONE = "NO_WORDS_MAY_BE_QUOTED"


class Assessment(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    retrieval_status: RetrievalStatus
    evidence_assessment: Evidence
    jurisdiction_status: jurisdiction.Status
    jurisdiction_matters: bool
    version_status: Version
    quotation_status: Quotation
    answer_generation_allowed: Literal[False] = False
    missing_facts: list[str]
    warnings: list[str]
    reason_codes: list[str]


LIKELY = {Evidence.NAMED_BY_THE_QUESTION, Evidence.LIKELY_RELEVANT}


def features(result) -> dict[str, float]:
    """Numbers about the first results. None of them reads a label."""
    top = result.candidates[:5]
    if not top:
        return dict.fromkeys(FEATURES, 0.0)
    model = [c.rerank_score for c in top if c.rerank_score is not None]
    best = top[0]
    near = {name.split("_")[0] for name, place in best.ranks.items() if place <= 10}
    own = {name for name, place in best.ranks.items() if place <= 10 and "_" not in name}
    ten = sorted((c.score for c in result.candidates[:10]), reverse=True)
    raw = [c.scores["semantic"] for c in result.candidates[:20] if "semantic" in c.scores]
    return {
        "model_best": max(model, default=0.0),
        "model_first": model[0] if model else 0.0,
        "lead": best.score - sum(ten) / len(ten),
        "meaning": max(raw, default=0.0),
        "agreement": float(len(near) + len(own)),
        "topic": float(bool(result.analysis.domains or result.analysis.instruments)),
    }


def strength(values: dict[str, float], check: dict) -> float:
    """A number that only orders results. It is not a probability of being right."""
    total = check["bias"]
    for name, weight in check["weights"].items():
        total += weight * (values[name] - check["mean"][name]) / check["spread"][name]
    return 1 / (1 + math.exp(-max(-30.0, min(30.0, total))))


@lru_cache(maxsize=1)
def fitted() -> dict | None:
    return json.loads(CHECK.read_text(encoding="utf-8")) if CHECK.exists() else None


@lru_cache(maxsize=1)
def _required() -> dict[str, list[str]]:
    rows = json.loads(MATRIX.read_text(encoding="utf-8"))["categories"]
    return {row["category"]: row["required"] for row in rows}


def missing_facts(question: str, letters: list[str], area) -> list[str]:
    """Facts that the Phase 1B matrix wants for the subject and the question does not give."""
    found = []
    for letter in letters[:2]:
        for fact in _required().get(CATEGORY.get(letter, ""), []):
            for about, given in GIVEN:
                if about.search(fact):
                    known = area.known if given is None else bool(given.search(question))
                    if known:
                        break
            else:
                found.append(fact)
    return list(dict.fromkeys(found))


def judge(result, check: dict | None = None) -> tuple[Evidence, list[str]]:
    """The evidence assessment and its reason codes. The first rule that fits decides."""
    analysis, check = result.analysis, check or fitted()
    if not result.candidates:
        return Evidence.INSUFFICIENT, ["NOTHING_FOUND"]
    if any(c.exact for c in result.candidates):
        return Evidence.NAMED_BY_THE_QUESTION, ["PROVISION_NAMED_AND_FOUND"]
    hard = [x.name for x in analysis.limits if x.hard]
    if hard:
        return Evidence.OUTSIDE_COLLECTION, [f"ASKS_FOR_{name}" for name in hard]
    if analysis.elsewhere and not analysis.instruments:
        return Evidence.OUTSIDE_COLLECTION, ["PLACE_OUTSIDE_KARACHI"]
    codes = [x.name for x in analysis.limits]
    if analysis.identifiers and not analysis.instruments:
        return Evidence.POSSIBLY_RELEVANT, [*codes, "NUMBER_WITHOUT_LAW"]
    if analysis.identifiers:
        return Evidence.POSSIBLY_RELEVANT, [*codes, "NUMBER_NOT_FOUND_IN_LAW"]
    if check is None:
        return Evidence.POSSIBLY_RELEVANT, [*codes, "EVIDENCE_CHECK_NOT_FITTED"]
    if all(c.rerank_score is None for c in result.candidates[:5]):
        return Evidence.POSSIBLY_RELEVANT, [*codes, "RERANKER_DID_NOT_RUN"]
    value = strength(features(result), check)
    if value >= check["likely"]:
        if any(c == "EXACT_INHERITANCE_SHARE" for c in codes):
            return Evidence.POSSIBLY_RELEVANT, [*codes, "LAW_HELPS_ONLY_IN_PART"]
        return Evidence.LIKELY_RELEVANT, [*codes, "STRONG_MATCH"]
    if value >= check["possible"]:
        return Evidence.POSSIBLY_RELEVANT, [*codes, "MATCH_NOT_STRONG_ENOUGH"]
    return Evidence.INSUFFICIENT, [*codes, "WEAK_MATCH"]


def assess(result, package: EvidencePackage, check: dict | None = None) -> Assessment:
    evidence, codes = judge(result, check)
    analysis, warnings = result.analysis, []
    area = result.facts["area"] if result.facts else jurisdiction.resolve(analysis.query)
    provisions = [*package.primary_provisions, *package.judicial_material]
    top = sorted(provisions, key=lambda p: p.retrieval.rank or 999)[:5]
    letters = sorted(analysis.domains, key=lambda x: (-analysis.domains[x], x))
    if not letters and top and evidence != Evidence.OUTSIDE_COLLECTION:
        letters = list(top[0].domains[:1])
    asked = jurisdiction.questions(area, set(letters))
    missing = []
    if evidence != Evidence.OUTSIDE_COLLECTION:
        missing = [*asked, *missing_facts(analysis.query, letters, area)]
        if "NUMBER_WITHOUT_LAW" in codes:
            missing.insert(0, "The name of the law that the number belongs to")
        if asked:
            codes.append("AUTHORITY_DECIDES_WHICH_LAW")
        if analysis.vague:
            codes.append("QUESTION_IS_VAGUE")
    if any(p.amendment.applicability == "HISTORICAL" for p in top[:1]):
        version = Version.HISTORICAL
    elif analysis.historical_year:
        version = Version.DATE_ASKED
    elif any(p.amendment.chain_complete is False for p in top):
        version = Version.CHANGES_MISSING
    else:
        version = Version.NOT_CONFIRMED if top else Version.UNKNOWN
    sure = [p for p in top if p.eligibility["quotable"] and p.citation.valid]
    shown = [p for p in top if p.segments]
    if not shown:
        quotation = Quotation.NONE
    elif len(sure) == len(top):
        quotation = Quotation.VERIFIED
    else:
        quotation = Quotation.PARTLY if sure else Quotation.UNCHECKED
    if evidence == Evidence.POSSIBLY_RELEVANT:
        warnings.append("These are candidates to read. The search is not sure that they fit.")
    if evidence == Evidence.OUTSIDE_COLLECTION:
        warnings.append("Laws cannot settle this question, or it lies outside the collection.")
    if evidence == Evidence.INSUFFICIENT:
        warnings.append("The matches are weak. Do not treat them as the law on this question.")
    if top and top[0].copies_differ:
        codes.append("COPIES_DIFFER")
    warnings += package.coverage_status.warnings
    return Assessment(
        retrieval_status=RetrievalStatus.NOTHING_FOUND
        if not result.candidates
        else RetrievalStatus.EXACT_PROVISION_FOUND
        if any(c.exact for c in result.candidates)
        else RetrievalStatus.CANDIDATES_FOUND,
        evidence_assessment=evidence,
        jurisdiction_status=area.status,
        jurisdiction_matters=bool(asked),
        version_status=version,
        quotation_status=quotation,
        missing_facts=list(dict.fromkeys(missing)),
        warnings=list(dict.fromkeys(warnings)),
        reason_codes=list(dict.fromkeys(codes)),
    )


# The older status field must never say more than the new assessment.
OLDER_NAMES = {
    Evidence.POSSIBLY_RELEVANT: CoverageStatus.PARTIAL_EVIDENCE_FOUND,
    Evidence.INSUFFICIENT: CoverageStatus.INSUFFICIENT_EVIDENCE,
    Evidence.OUTSIDE_COLLECTION: CoverageStatus.OUTSIDE_CORPUS_COVERAGE,
}


class ResearchBuilder(PackageBuilder):
    """The evidence package of Phase 2A together with the separate statements of Phase 2B."""

    def research(self, query: str, config=None, **known) -> tuple[EvidencePackage, Assessment]:
        result = self.retriever.search(query, config, **known)
        package = self.package(result)
        return self.join(result, package, assess(result, package))

    @staticmethod
    def join(result, package, found: Assessment) -> tuple[EvidencePackage, Assessment]:
        """Bring the older status field in line with the assessment."""
        if result.facts and found.evidence_assessment in OLDER_NAMES:
            status = OLDER_NAMES[found.evidence_assessment]
            coverage = package.coverage_status.model_copy(
                update={"status": status, "reasons": found.warnings[:1]}
            )
            package = package.model_copy(update={"coverage_status": coverage})
        return package, found
