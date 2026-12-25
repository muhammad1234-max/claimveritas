"""Strict records shared by the importer, the repository and the evaluator."""

from datetime import date
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

VerificationStatus = Literal[
    "VERIFIED_TRANSCRIPTION",
    "REFERENCE_ONLY",
    "SOURCE_CONFLICT",
    "INCOMPLETE_SOURCE",
    "REQUIRES_REVIEW",
]
Classification = Literal[
    "residential_house",
    "commercial",
    "flat_site",
    "amenity",
    "industrial",
    "residential_cum_commercial",
]
SpecialArea = Literal["old_city", "clifton_high_density", "other_high_density", "katchi_abadi"]
OldCityZone = Literal["A", "B", "C", "D", "E"]
Evaluation = Literal[
    "DETERMINISTIC",
    "NEEDS_USER_INPUT",
    "NEEDS_OFFICIAL_RECORD",
    "LEGAL_INTERPRETATION",
    "REFERENCE_ONLY",
]
ProposedUse = Literal[
    "residential",
    "flats",
    "commercial",
    "industrial",
    "petrol_or_cng",
    "primary_school",
    "secondary_school",
    "college",
    "university",
    "clinic",
    "hospital",
    "other",
]
Investigation = Literal["building_limits", "height", "change_of_use", "road"]
LookupStatus = Literal["COVERED", "OUTSIDE_JURISDICTION", "OUTSIDE_COVERAGE", "CONTACT_ONLY"]

Text = Annotated[str, Field(min_length=1)]
Quote = Annotated[str, Field(min_length=1, max_length=300)]
Sha256 = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
Https = Annotated[str, Field(pattern=r"^https://[^\s]+$")]
Positive = Annotated[Decimal, Field(gt=0)]


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Authority(Record):
    id: Text
    name: Text
    short_name: Text
    jurisdiction: Text
    selection_label: str | None
    lookup_status: LookupStatus
    notice: str | None
    contact: str | None
    website: Https | None
    basis_rule_id: str | None


class Instrument(Record):
    id: Text
    domain: Text
    authority_id: Text
    jurisdiction: Text
    title: Text
    short_title: Text
    instrument_date: date | None


class InstrumentVersion(Record):
    id: Text
    instrument_id: Text
    label: Text
    published_on: date | None
    effective_date: date | None
    latest_amendment_seen: str | None
    amendment_status: Text
    status_note: Text


class Document(Record):
    id: Text
    instrument_version_id: Text
    authority_id: Text
    title: Text
    source_url: Https
    parent_url: Https | None
    sha256: Sha256
    byte_size: Annotated[int, Field(gt=0)]
    page_count: Annotated[int, Field(gt=0)]
    media_type: Text
    file_last_modified: date | None
    date_checked: date
    reuse_note: Text


class Page(Record):
    document_id: Text
    pdf_page: Annotated[int, Field(gt=0)]
    printed_page: Text
    verified_on: date
    verification_method: Text


class Notice(Record):
    id: Text
    kind: Literal["PRESS_REPORT", "OFFICIAL_NOTICE"]
    operative: bool
    event_date: date | None
    investigations: tuple[Investigation, ...]
    headline: Text
    body: Text
    url: Https
    publisher: Text
    date_checked: date

    @model_validator(mode="after")
    def press_is_never_operative(self):
        if self.kind == "PRESS_REPORT" and self.operative:
            raise ValueError("a press report cannot be an operative rule")
        return self


class NumberCheck(Record):
    """Compare one answer with printed numbers. `minimum` and `maximum` include the number
    itself. `above` and `below` do not."""

    input: Literal["plot_area_sq_yd", "rear_street_width_ft", "side_street_width_ft"]
    minimum: Positive | None = None
    above: Positive | None = None
    maximum: Positive | None = None
    below: Positive | None = None

    @model_validator(mode="after")
    def has_a_bound(self):
        if not any((self.minimum, self.above, self.maximum, self.below)):
            raise ValueError("a number check needs a printed number")
        return self


class ChoiceCheck(Record):
    """Compare one declared answer with the values the clause names."""

    input: Literal["special_area", "rear_boundary"]
    values: Annotated[tuple[Text, ...], Field(min_length=1)]


class SourceNote(Record):
    """A printed condition or exception, with its own page.

    `checks` holds the part that can be compared exactly. All of them must hold. A note with no
    checks is shown but never evaluated.
    """

    regulation: Text
    text: Text
    pdf_page: Annotated[int, Field(gt=0)]
    printed_page: Text
    document_id: Text | None = None  # the rule's own document when empty
    evaluation: Evaluation = "REFERENCE_ONLY"
    checks: tuple[NumberCheck | ChoiceCheck, ...] = ()

    @model_validator(mode="after")
    def checks_match_the_class(self):
        if self.evaluation in ("DETERMINISTIC", "NEEDS_USER_INPUT") and not self.checks:
            raise ValueError("an evaluable note needs at least one check")
        if self.evaluation in ("LEGAL_INTERPRETATION", "REFERENCE_ONLY") and self.checks:
            raise ValueError("this note cannot be evaluated, so it cannot have checks")
        return self


class Setback(Record):
    feet: Positive
    metres_printed: str | None
    note: str | None


class Conflict(Record):
    """Values the source prints as equal, or as one rule, that cannot both hold."""

    field: Text
    values: Annotated[tuple[Text, ...], Field(min_length=2)]
    explanation: Text
    affects_min_sq_yd: Positive | None
    affects_min_inclusive: bool | None
    affects_max_sq_yd: Positive | None
    affects_max_inclusive: bool | None
    other_rule_id: str | None

    def affects(self, area: Decimal) -> bool:
        return in_range(
            area,
            self.affects_min_sq_yd,
            self.affects_min_inclusive,
            self.affects_max_sq_yd,
            self.affects_max_inclusive,
        )


class Rule(Record):
    id: Text
    instrument_version_id: Text
    authority_id: Text
    jurisdiction: Text
    regulation: Text
    chapter: Text
    category: Literal[
        "bulk_standard",
        "zone_ratio",
        "source_gap",
        "education_health_standard",
        "height",
        "change_of_use",
        "road_list",
        "jurisdiction",
        "special_area",
        "definition",
    ]
    title: Text
    plot_classification: Classification | None
    residential_category: Literal["G", "H"] | None
    proposed_uses: tuple[ProposedUse, ...]
    min_area_sq_yd: Positive | None
    max_area_sq_yd: Positive | None
    min_inclusive: bool | None
    max_inclusive: bool | None
    printed_area: str | None
    printed_area_metric: str | None
    original_area_unit: Literal["sq_yd", "acre"] | None
    floors_printed: str | None
    upper_floors: Annotated[int, Field(ge=0)] | None
    basement_printed: bool | None
    max_storeys: Annotated[int, Field(gt=0)] | None
    far_printed: str | None
    far_value: Positive | None
    footprint_printed: str | None
    height_ft: Positive | None
    height_printed: str | None
    front_setback: Setback | None
    side_setback: Setback | None
    rear_setback: Setback | None
    arcade: Setback | None
    min_road_width_ft: Positive | None
    table_row: bool
    excluded_areas: tuple[Text, ...]
    source_text: Quote
    plain_explanation: Text
    conditions: tuple[SourceNote, ...]
    exceptions: tuple[SourceNote, ...]
    known_conflicts: tuple[Conflict, ...]
    document_id: Text
    pdf_page: Annotated[int, Field(gt=0)]
    printed_page: Text
    verification_status: VerificationStatus
    deterministic: bool
    applicability_status: Text
    effective_date: date | None
    amendment_note: str | None
    date_checked: date
    quality_flags: tuple[Text, ...]
    phase0_row: int | None
    special_area: SpecialArea | None = None
    old_city_zone: OldCityZone | None = None
    superseded_by: Text | None = None  # the instrument version that replaced this text
    superseded_on: date | None = None

    @model_validator(mode="after")
    def check_consistency(self):
        if (self.superseded_by is None) != (self.superseded_on is None):
            raise ValueError("a superseded rule needs both the replacement and its date")
        if self.old_city_zone and self.special_area != "old_city":
            raise ValueError("a zone belongs to the Old City only")
        low, high = self.min_area_sq_yd, self.max_area_sq_yd
        if (low is None) != (self.min_inclusive is None) or (high is None) != (
            self.max_inclusive is None
        ):
            raise ValueError("each area bound needs its own inclusivity, and only then")
        if low is not None and high is not None and low > high:
            raise ValueError("minimum area is above maximum area")
        if (self.far_printed is None) != (self.far_value is None):
            raise ValueError("a printed ratio needs its decimal value")
        if self.far_printed and Decimal(self.far_printed.split(":")[-1]) != self.far_value:
            raise ValueError("the decimal ratio differs from the printed ratio")
        if self.verification_status == "SOURCE_CONFLICT" and not self.known_conflicts:
            raise ValueError("a conflicting rule must list the conflicting values")
        if self.deterministic and self.verification_status not in (
            "VERIFIED_TRANSCRIPTION",
            "SOURCE_CONFLICT",
        ):
            raise ValueError("only verified transcriptions can be evaluated")
        return self

    def covers(self, area: Decimal) -> bool:
        return in_range(
            area, self.min_area_sq_yd, self.min_inclusive, self.max_area_sq_yd, self.max_inclusive
        )


class Road(Record):
    id: Text
    rule_id: Text
    road_number: Annotated[int, Field(gt=0)]
    printed_name: Text
    printed_limits: str | None
    spelling_variants: tuple[Text, ...]
    ambiguous_names: tuple[Text, ...]
    floors_note: str | None
    note: str | None
    document_id: Text
    pdf_page: Annotated[int, Field(gt=0)]
    printed_page: Text
    verification_status: VerificationStatus
    amendment_note: str | None
    date_checked: date
    quality_flags: tuple[Text, ...]
    phase0_row: int | None


class Acquisition(Record):
    """What happened when a document was looked for, including the ones not found."""

    id: Text
    title: Text
    authority: Text
    reference: str | None
    legal_status: Literal[
        "PUBLISHED_AMENDMENT",
        "CONSOLIDATED_COPY",
        "DRAFT",
        "HISTORICAL",
        "PUBLIC_MAP",
        "PRESS_ONLY",
        "UNKNOWN",
    ]
    outcome: Literal["OBTAINED", "PARTIAL", "UNAVAILABLE"]
    document_id: str | None
    source_url: Https | None
    publication_date: date | None
    date_accessed: date
    sha256: Sha256 | None
    geographic_scope: Text
    uncertainty: Text

    @model_validator(mode="after")
    def obtained_means_fingerprinted(self):
        if (self.outcome == "UNAVAILABLE") != (self.sha256 is None):
            raise ValueError("a document has a fingerprint exactly when a copy was obtained")
        return self


class Dataset(Record):
    """One immutable dataset version, however it was loaded."""

    version: Text
    date_checked: date
    authorities: tuple[Authority, ...]
    instruments: tuple[Instrument, ...]
    instrument_versions: tuple[InstrumentVersion, ...]
    documents: tuple[Document, ...]
    pages: tuple[Page, ...]
    rules: tuple[Rule, ...]
    roads: tuple[Road, ...]
    notices: tuple[Notice, ...]
    acquisitions: tuple[Acquisition, ...]

    @property
    def live_rules(self) -> tuple[Rule, ...]:
        """Rules whose text has not been replaced by a later notification in this dataset."""
        return tuple(rule for rule in self.rules if rule.superseded_by is None)

    def instrument_version(self, version_id: str) -> InstrumentVersion | None:
        return next((item for item in self.instrument_versions if item.id == version_id), None)

    def rule(self, rule_id: str) -> Rule | None:
        return next((rule for rule in self.rules if rule.id == rule_id), None)

    def authority(self, authority_id: str) -> Authority | None:
        return next((item for item in self.authorities if item.id == authority_id), None)

    def document(self, document_id: str) -> Document | None:
        return next((item for item in self.documents if item.id == document_id), None)


def in_range(
    area: Decimal,
    low: Decimal | None,
    low_inclusive: bool | None,
    high: Decimal | None,
    high_inclusive: bool | None,
) -> bool:
    if low is not None and (area < low or (area == low and not low_inclusive)):
        return False
    return high is None or area < high or (area == high and bool(high_inclusive))
