"""Typed records for the legal corpus.

Five separate questions are kept apart: who published the copy, how its text was read, which
version of the law it is, whether that law applies today, and what an AI may do with it.
"""

from datetime import date
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, model_validator


class AuthorityClass(StrEnum):
    OFFICIAL_GAZETTE = "OFFICIAL_GAZETTE"
    OFFICIAL_LEGISLATION_PORTAL = "OFFICIAL_LEGISLATION_PORTAL"
    OFFICIAL_REGULATOR = "OFFICIAL_REGULATOR"
    COURT_DECISION = "COURT_DECISION"
    OFFICIAL_GUIDANCE = "OFFICIAL_GUIDANCE"
    INSTITUTIONAL_REPRODUCTION = "INSTITUTIONAL_REPRODUCTION"
    SECONDARY = "SECONDARY"


class TextStatus(StrEnum):
    NATIVE_TEXT = "NATIVE_TEXT"
    OCR_UNVERIFIED = "OCR_UNVERIFIED"
    MANUALLY_TRANSCRIBED = "MANUALLY_TRANSCRIBED"
    VISUALLY_VERIFIED = "VISUALLY_VERIFIED"
    PARTIALLY_VERIFIED = "PARTIALLY_VERIFIED"
    REQUIRES_REVIEW = "REQUIRES_REVIEW"
    UNREADABLE = "UNREADABLE"


class VersionStatus(StrEnum):
    ORIGINAL_ENACTMENT = "ORIGINAL_ENACTMENT"
    OFFICIAL_CONSOLIDATED = "OFFICIAL_CONSOLIDATED"
    AMENDING_INSTRUMENT = "AMENDING_INSTRUMENT"
    HISTORICAL = "HISTORICAL"
    SUPERSEDED = "SUPERSEDED"
    REPEALED = "REPEALED"
    DRAFT = "DRAFT"
    COURT_DECISION = "COURT_DECISION"
    UNCERTAIN = "UNCERTAIN"


class Applicability(StrEnum):
    CONFIRMED = "CONFIRMED"
    HISTORICAL = "HISTORICAL"
    CURRENT_UNCONFIRMED = "CURRENT_UNCONFIRMED"
    AMENDMENT_CHAIN_INCOMPLETE = "AMENDMENT_CHAIN_INCOMPLETE"
    JURISDICTION_UNCLEAR = "JURISDICTION_UNCLEAR"
    REQUIRES_LEGAL_REVIEW = "REQUIRES_LEGAL_REVIEW"


class AiUse(StrEnum):
    EXACT_QUOTATION = "EXACT_QUOTATION"
    QUALIFIED_RETRIEVAL = "QUALIFIED_RETRIEVAL"
    HISTORICAL_ONLY = "HISTORICAL_ONLY"
    REFERENCE_ONLY = "REFERENCE_ONLY"
    QUARANTINED = "QUARANTINED"
    EXCLUDED = "EXCLUDED"


class Relation(StrEnum):
    AMENDS = "AMENDS"
    SUBSTITUTES = "SUBSTITUTES"
    INSERTS = "INSERTS"
    OMITS = "OMITS"
    REPEALS = "REPEALS"
    PARTIALLY_REPEALS = "PARTIALLY_REPEALS"
    SUPERSEDES = "SUPERSEDES"
    COMMENCES = "COMMENCES"
    EXTENDS = "EXTENDS"
    EXEMPTS = "EXEMPTS"
    CLARIFIES = "CLARIFIES"
    CORRECTS = "CORRECTS"
    IMPLEMENTS = "IMPLEMENTS"
    REFERENCES = "REFERENCES"
    DEFINES = "DEFINES"
    SUBJECT_TO = "SUBJECT_TO"
    EXCEPTION_TO = "EXCEPTION_TO"
    OVERRIDES = "OVERRIDES"
    QUALIFIES = "QUALIFIES"
    INTERPRETS = "INTERPRETS"
    REQUIRES_PROCEDURE = "REQUIRES_PROCEDURE"
    CONTAINS = "CONTAINS"


class Resolution(StrEnum):
    RESOLVED = "RESOLVED"
    INSTRUMENT_ONLY = "INSTRUMENT_ONLY"
    UNRESOLVED = "UNRESOLVED"


DOMAINS = {
    "A": "Building control and construction",
    "B": "Zoning, land use and commercialization",
    "C": "Tenancy, rent and eviction",
    "D": "Purchase, sale and transfer",
    "E": "Ownership, title and land records",
    "F": "Inheritance, succession and gifts",
    "G": "Property disputes and illegal possession",
    "H": "Builders, developers and apartment buyers",
    "I": "Consumer protection and misrepresentation",
    "J": "Cooperative housing societies",
    "K": "Cantonments, DHA and special authorities",
    "L": "Property taxes, fees and duties",
    "M": "Mortgages, financing and security",
    "N": "Land categories, acquisition, heritage and environment",
}

TERRITORIES = {
    "PAKISTAN": "Federal law. Its extent section and any Sindh change must be checked",
    "SINDH": "Throughout Sindh, subject to exclusions in the text",
    "KARACHI": "Karachi",
    "KARACHI_EXCEPT_CANTONMENTS": "Karachi, except cantonment areas",
    "CANTONMENTS": "Cantonment areas only",
    "CLIFTON_CANTONMENT": "Clifton Cantonment only",
    "DHA_KARACHI": "DHA Karachi only",
    "DHA_CITY": "DHA City Karachi only",
    "KDA_AREA": "Land under the Karachi Development Authority",
    "MDA_AREA": "Land under the Malir Development Authority",
    "LDA_AREA": "Land under the Lyari Development Authority",
    "PORT_LAND": "Port land",
    "RAILWAY_LAND": "Railway land",
    "FEDERAL_LAND": "Federal Government land",
    "NOT_KARACHI": "Does not apply in Karachi. Kept to prevent mistakes",
    "UNCLEAR": "Territory not established",
}


class Record(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class Instrument(Record):
    id: str = Field(pattern=r"^[a-z0-9-]+$")
    title: str = Field(min_length=3)
    year: int | None = Field(default=None, ge=1800, le=2100)
    number: str | None = None
    type: str
    role: str
    territory: str
    domains: tuple[str, ...] = Field(min_length=1)
    authority: str
    priority: int = Field(ge=0, le=2)
    amends: str | None = None
    version_status: VersionStatus
    applicability: Applicability
    ai_use: AiUse
    note: str | None = None
    decision_date: date | None = None
    published_date: date | None = None

    @model_validator(mode="after")
    def known_values(self):
        if set(self.domains) - DOMAINS.keys():
            raise ValueError("unknown legal domain")
        if self.territory not in TERRITORIES:
            raise ValueError("unknown territory")
        return self


class Source(Record):
    id: str = Field(pattern=r"^[a-z0-9-]+$")
    instrument_id: str
    url: str
    publisher: str
    authority_class: AuthorityClass
    note: str | None = None


class Provision(Record):
    """One numbered unit. Offsets index the page text joined with a form feed."""

    id: str
    instrument_id: str
    document_id: str
    document_sha256: str
    kind: str
    number: str
    parent_id: str | None
    path: tuple[str, ...]
    heading: str | None
    start: int = Field(ge=0)
    end: int
    pdf_page: int = Field(ge=1)
    end_page: int
    printed_page: str | None
    text_sha256: str
    language: str
    text_status: TextStatus
    flags: tuple[str, ...] = ()

    @model_validator(mode="after")
    def ordered(self):
        if self.end <= self.start or self.end_page < self.pdf_page:
            raise ValueError("a provision must end after it starts")
        return self


class Edge(Record):
    """A link found in the words of a source. `basis` says whether the text states it."""

    id: str
    relation: Relation
    source_id: str
    source_instrument: str
    target_instrument: str | None
    target_provision: str | None
    target_label: str
    resolution: Resolution
    basis: str
    text: str
    start: int
    end: int
    pdf_page: int
    verification: str


class Citation(Record):
    provision_id: str
    document_id: str
    document_sha256: str
    start: int
    end: int
    pdf_page: int
    quote_sha256: str
    text_status: TextStatus
