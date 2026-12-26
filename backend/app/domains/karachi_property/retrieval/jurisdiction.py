"""Which authority's rules may apply, how that is known, and which laws it rules out.

The words of the user are the only evidence here, so four things are kept apart: an authority that
the user names, one that an outside record established, one that a place name merely suggests, and
nothing at all. A neighbourhood never decides. Nothing assumes that a property is under SBCA.

A law is removed only when its recorded area, or the extent written in its own text, does not
cover the declared area. Every other difference can only lower a rank.
"""

import re
from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum


class Status(StrEnum):
    DECLARED = "USER_DECLARED"
    ESTABLISHED = "ESTABLISHED_BY_RECORD"
    INFERRED = "INFERRED_CANDIDATE"
    MULTIPLE = "MULTIPLE_CANDIDATES"
    UNKNOWN = "UNKNOWN"


# Codes of the corpus for areas with an authority of their own, and one code for SBCA's area.
SBCA = "SBCA_AREA"
CANTONMENT = {"CANTONMENTS", "CLIFTON_CANTONMENT"}
SPECIAL = CANTONMENT | {
    "DHA_KARACHI", "DHA_CITY", "PORT_LAND", "RAILWAY_LAND", "FEDERAL_LAND", "MDA_AREA",
    "LDA_AREA", "KDA_AREA",
}  # fmt: skip
NAMES = {
    SBCA: "Sindh Building Control Authority",
    "CANTONMENTS": "a cantonment board",
    "CLIFTON_CANTONMENT": "Cantonment Board Clifton",
    "DHA_KARACHI": "DHA Karachi",
    "DHA_CITY": "DHA City Karachi",
    "KDA_AREA": "Karachi Development Authority",
    "MDA_AREA": "Malir Development Authority",
    "LDA_AREA": "Lyari Development Authority",
    "RAILWAY_LAND": "Pakistan Railways",
    "PORT_LAND": "the port authority",
    "FEDERAL_LAND": "the Federal Government",
    "COOPERATIVE_SOCIETY": "a cooperative housing society",
}
# Names of authorities. The user has to name the authority or its scheme, not only a district.
DECLARED = tuple(
    (re.compile(pattern, re.I), codes)
    for pattern, codes in (
        (r"\bsbca\b|\bkbca\b|building control authority|بلڈنگ کنٹرول", (SBCA,)),
        (r"\bdha city\b", ("DHA_CITY",)),
        (r"\bdha\b(?! city)|\bdefen[cs]e (?:housing )?authority\b|ڈی ایچ اے", ("DHA_KARACHI",)),
        (
            r"\bcantonment board clifton\b|\bclifton cantonment\b|\bcbc\b",
            ("CLIFTON_CANTONMENT", "CANTONMENTS"),
        ),
        (
            r"(?<!clifton )\bcantonments?\b(?! board clifton)|\bcantt\b|\bchh?a+[wv]ni\b"
            r"|کنٹونمنٹ|چھاؤنی",
            ("CANTONMENTS",),
        ),
        (r"\bkda\b|karachi development authority|کے ڈی اے", ("KDA_AREA",)),
        (r"\bmda\b|malir development", ("MDA_AREA",)),
        (r"\blda\b|lyari development", ("LDA_AREA",)),
        (r"\brailways?\b|ریلوے", ("RAILWAY_LAND",)),
        (r"\bkpt\b|\bport (?:trust|qasim|land)\b", ("PORT_LAND",)),
        (r"\bfederal (?:government|govt)\b", ("FEDERAL_LAND",)),
    )
)
SOCIETY = re.compile(r"\bco-?operative\b|\bhousing society\b|\bsociety\b|سوسائٹی", re.I)
# Places named in the Phase 1B jurisdiction notes. They hold land of more than one authority.
SUGGESTED = tuple(
    (re.compile(pattern, re.I), place, codes)
    for pattern, place, codes in (
        (
            r"\bclifton\b(?! cantonment)|کلفٹن",
            "Clifton",
            ("CLIFTON_CANTONMENT", "DHA_KARACHI", "KDA_AREA", SBCA),
        ),
        (
            r"\bdefen[cs]e\b(?! (?:housing |officers? )?authority| officers?)|ڈیفنس",
            "Defence",
            ("DHA_KARACHI", "CLIFTON_CANTONMENT"),
        ),
        (r"\bmalir\b(?! development)|ملیر", "Malir", ("CANTONMENTS", "MDA_AREA", SBCA)),
        (r"\bfaisal\b(?!abad)", "Faisal", ("CANTONMENTS", SBCA)),
        (r"\bkorangi creek\b", "Korangi Creek", ("CANTONMENTS", "DHA_KARACHI")),
        (r"\bmanora\b", "Manora", ("CANTONMENTS", "PORT_LAND")),
    )
)
# Laws whose own words or recorded area leave out a place. The basis is shown with the result.
NOT_IN_CANTONMENTS = {
    "condominium-2014": (
        "condominium-2014:s1",
        "Section 1(3) extends the Act to Sindh except to the cantonment areas.",
    )
}
OUTSIDE = {"KARACHI_EXCEPT_CANTONMENTS": CANTONMENT}
# Laws whose text points away from a place without saying so directly. They stay, lower down.
DOUBTFUL_IN_CANTONMENTS = {
    "srpo-1979": (
        "srpo-1979:s2",
        "The Ordinance covers areas under a town, municipal or metropolitan body, and section 14 "
        "of the Sindh Local Government Act keeps cantonment areas out of those bodies.",
    )
}
# Subjects for which the corpus can hold a separate law for each authority.
SENSITIVE = {"A": "building", "B": "land use", "C": "rent", "L": "property tax"}
QUESTIONS = {
    "authority": "Which authority controls the property: SBCA, a cantonment board, DHA, KDA, MDA, "
    "LDA or another body?",
    "cantonment": "Is the property inside a cantonment?",
    "land use": "Which land use is written in the property documents?",
}


@dataclass(frozen=True)
class Exclusion:
    instrument: str
    basis: str
    source: str


@dataclass(frozen=True)
class Jurisdiction:
    status: Status
    areas: tuple[str, ...] = ()  # Declared or established areas. Never guesses.
    candidates: tuple[str, ...] = ()  # Areas that a place name only suggests.
    places: tuple[str, ...] = ()
    society: bool = False
    basis: tuple[str, ...] = ()

    @property
    def known(self) -> bool:
        return self.status in {Status.DECLARED, Status.ESTABLISHED}

    def as_dict(self) -> dict:
        return {
            "status": self.status.value,
            "areas": list(self.areas),
            "authorities": [NAMES[a] for a in self.areas],
            "candidates": list(self.candidates),
            "places": list(self.places),
            "cooperative_society": self.society,
            "basis": list(self.basis),
        }


def resolve(question: str, established: tuple[str, ...] = ()) -> Jurisdiction:
    """Read the question. `established` holds area codes that a checked record confirmed."""
    society = bool(SOCIETY.search(question))
    unknown = set(established) - SPECIAL - {SBCA}
    if unknown:
        raise ValueError(f"Unknown area codes: {', '.join(sorted(unknown))}")
    if established:
        return Jurisdiction(
            Status.ESTABLISHED, tuple(established), society=society, basis=("checked record",)
        )
    declared, words = [], []
    for pattern, codes in DECLARED:
        if match := pattern.search(question):
            words.append(match[0].strip())
            declared.append(codes)
    areas = tuple(dict.fromkeys(code for codes in declared for code in codes))
    places = [(place, codes) for pattern, place, codes in SUGGESTED if pattern.search(question)]
    candidates = tuple(dict.fromkeys(code for _, codes in places for code in codes))
    names = tuple(place for place, _ in places)
    if areas:
        # "Clifton Cantonment" is one authority. "SBCA or the cantonment board" are two.
        one = len(declared) == 1 or set(areas) <= CANTONMENT
        status = Status.DECLARED if one else Status.MULTIPLE
        return Jurisdiction(status, areas, candidates, names, society, tuple(words))
    if candidates:
        status = Status.INFERRED if len(candidates) == 1 else Status.MULTIPLE
        return Jurisdiction(status, (), candidates, names, society, names)
    return Jurisdiction(Status.UNKNOWN, society=society)


def exclusion(found: Jurisdiction, instrument: Mapping) -> Exclusion | None:
    """The reason to leave a law out, or None. Only for one known area."""
    if not found.known:
        return None
    areas = set(found.areas)
    if areas <= CANTONMENT and instrument["id"] in NOT_IN_CANTONMENTS:
        source, basis = NOT_IN_CANTONMENTS[instrument["id"]]
        return Exclusion(instrument["id"], basis, source)
    if areas <= OUTSIDE.get(instrument["territory"], set()):
        return Exclusion(
            instrument["id"],
            "The recorded area of this law is Karachi without the cantonments.",
            "source registry",
        )
    territory = instrument["territory"]
    if territory in SPECIAL and not areas & _overlapping(territory):
        return Exclusion(
            instrument["id"],
            f"The recorded area of this law is only {NAMES[territory]}.",
            "source registry",
        )
    return None


def _overlapping(territory: str) -> set[str]:
    """Areas where a special law can still matter. DHA land lies partly in a cantonment, and SBCA
    also acts on land of the development authorities."""
    if territory in CANTONMENT | {"DHA_KARACHI"}:
        # A user who names only SBCA says who acted, not where the land is.
        return CANTONMENT | {"DHA_KARACHI", SBCA, "FEDERAL_LAND"}
    if territory == "FEDERAL_LAND":
        return CANTONMENT | {"RAILWAY_LAND", "PORT_LAND", "FEDERAL_LAND", SBCA}
    return {territory, SBCA, "FEDERAL_LAND"}


def factor(found: Jurisdiction, instrument: Mapping, own_subjects: frozenset[str]) -> float:
    """How much the area moves a law up or down. `own_subjects` are the subjects for which the
    declared area has a law of its own."""
    territory = instrument["territory"]
    if found.areas:
        if territory in found.areas:
            return 1.4
        if territory in SPECIAL:
            return 0.5
        if found.status == Status.MULTIPLE:
            return 1.0
        if set(found.areas) & CANTONMENT and instrument["id"] in DOUBTFUL_IN_CANTONMENTS:
            return 0.6
        # A law made for the place comes before the general law on the same subject.
        if set(instrument["domains"]) & own_subjects & set(SENSITIVE):
            return 0.75
        return 1.0
    if territory in found.candidates:
        return 1.0
    return 0.6 if territory in SPECIAL else 1.0


def own_subjects(found: Jurisdiction, instruments) -> frozenset[str]:
    special = set(found.areas) & SPECIAL
    return frozenset(
        letter
        for row in instruments
        if row["territory"] in special and row["role"] in {"PRINCIPAL", "SUBORDINATE"}
        for letter in row["domains"]
    )


def questions(found: Jurisdiction, subjects: set[str]) -> list[str]:
    """What to ask when the authority matters for the subject and is not known."""
    if found.known or not subjects & set(SENSITIVE):
        return []
    if found.status == Status.MULTIPLE and found.areas:
        return [QUESTIONS["authority"]]
    asked = [QUESTIONS["authority"]]
    if subjects & {"C", "L"} or set(found.candidates) & CANTONMENT:
        asked.append(QUESTIONS["cantonment"])
    if "B" in subjects:
        asked.append(QUESTIONS["land use"])
    return asked
