"""Public request and response contract for the Karachi zoning lookup."""

from datetime import date
from decimal import Decimal
from enum import StrEnum
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.domains.karachi_property.zoning.conditions import ConditionStatus
from app.domains.karachi_property.zoning.records import (
    Classification,
    Evaluation,
    Investigation,
    OldCityZone,
    ProposedUse,
    VerificationStatus,
)

AuthorityChoice = Literal["sbca", "cantonment", "dha", "site", "other_agency", "unknown"]
SpecialArea = Literal[
    "none",
    "old_city",
    "clifton_high_density",
    "other_high_density",
    "katchi_abadi",
    "unknown",
]
RearBoundary = Literal["public_street_or_open_space", "another_plot", "unknown"]
ResidentialCategory = Literal["G", "H", "neither", "unknown"]
AreaUnit = Literal["sq_yd", "sq_ft", "sq_m"]
WidthUnit = Literal["ft", "m"]
StreetWidth = Annotated[Decimal, Field(gt=0, le=2000, max_digits=8, decimal_places=3)]


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Outcome(StrEnum):
    RULE_FOUND = "RULE_FOUND"
    MULTIPLE_RULES_FOUND = "MULTIPLE_RULES_FOUND"
    MORE_INFORMATION_REQUIRED = "MORE_INFORMATION_REQUIRED"
    NO_MATCHING_RULE = "NO_MATCHING_RULE"
    SOURCE_GAP = "SOURCE_GAP"
    SOURCE_CONFLICT = "SOURCE_CONFLICT"
    OUTSIDE_JURISDICTION = "OUTSIDE_JURISDICTION"
    OUTSIDE_COVERAGE = "OUTSIDE_COVERAGE"


class Flag(StrEnum):
    AS_PRINTED = "AS_PRINTED"
    CURRENT_STATUS_UNCONFIRMED = "CURRENT_STATUS_UNCONFIRMED"
    AMENDMENT_INFORMATION_MISSING = "AMENDMENT_INFORMATION_MISSING"
    AUTHORITY_CONFIRMATION_REQUIRED = "AUTHORITY_CONFIRMATION_REQUIRED"
    USER_DECLARED_CLASSIFICATION = "USER_DECLARED_CLASSIFICATION"
    MANUAL_REVIEW_REQUIRED = "MANUAL_REVIEW_REQUIRED"


class LookupRequest(Contract):
    """Everything except the question itself may be left unknown."""

    investigation: Investigation
    authority: AuthorityChoice = "unknown"
    area_name: Annotated[str, Field(strict=True, max_length=80)] | None = None
    special_area: SpecialArea = "unknown"
    old_city_zone: OldCityZone | Literal["unknown"] = "unknown"
    classification: Classification | Literal["unknown"] = "unknown"
    residential_category: ResidentialCategory = "unknown"
    proposed_use: ProposedUse | Literal["unknown"] = "unknown"
    plot_area: (
        Annotated[Decimal, Field(gt=0, le=10_000_000, max_digits=12, decimal_places=4)] | None
    ) = None
    plot_area_unit: AreaUnit = "sq_yd"
    road_name: Annotated[str, Field(strict=True, max_length=120)] | None = None
    road_id: (
        Annotated[
            str,
            Field(
                pattern=r"^(none|[a-z0-9.-]{1,80})$",
                description="A listed road picked by the user, or “none” if no listed road fits.",
            ),
        ]
        | None
    ) = None
    road_width: StreetWidth | None = None
    road_width_unit: WidthUnit = "ft"
    rear_boundary: RearBoundary = "unknown"
    rear_street_width: StreetWidth | None = Field(None, description="In `road_width_unit`.")
    side_street_width: StreetWidth | None = Field(
        None, description="For a corner plot. In `road_width_unit`."
    )

    @field_validator("area_name", "road_name")
    @classmethod
    def clean(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if any(ord(char) < 32 or ord(char) == 127 for char in value):
            raise ValueError("Remove control characters.")
        return value.strip() or None


class NormalizedInputs(Contract):
    plot_area_sq_yd: Decimal | None = None
    plot_area_rounded: bool = False
    road_width_ft: Decimal | None = None
    road_width_rounded: bool = False
    rear_street_width_ft: Decimal | None = None
    side_street_width_ft: Decimal | None = None
    road_id: str | None = None
    road_name: str | None = None


class Citation(Contract):
    source_id: str
    rule_id: str
    authority: str
    instrument: str
    regulation: str
    printed_page: str
    pdf_page: int
    document_version: str
    file_last_modified: date | None
    date_checked: date
    page_url: str
    document_url: str
    document_bytes: int
    listing_url: str | None
    document_sha256: str


class PageNote(Contract):
    regulation: str
    text: str
    printed_page: str
    pdf_page: int
    page_url: str
    source_id: str
    evaluation: Evaluation
    status: ConditionStatus
    missing: list[str] = Field(description="Answers that would settle the condition.")


class PrintedValue(Contract):
    """One value from the source. `value` is empty when the source prints none."""

    key: str
    label: str
    printed: str
    value: Decimal | None = None
    unit: str | None = None
    note: str | None = None


class ConflictView(Contract):
    field: str
    values: list[str]
    explanation: str


class RuleView(Contract):
    id: str
    role: Literal["APPLIES", "CONDITIONAL", "ALTERNATIVE", "CONFLICTING", "RELATED"]
    regulation: str
    title: str
    source_text: str
    plain_explanation: str
    values: list[PrintedValue]
    not_printed: list[str]
    conditions: list[PageNote]
    exceptions: list[PageNote]
    conflicts: list[ConflictView]
    verification_status: VerificationStatus
    applicability_status: str
    amendment_note: str | None
    replaced_by: str | None = Field(description="The later notification, if the text is old.")
    citation: Citation


class RoadView(Contract):
    id: str
    number: int
    printed_name: str
    printed_limits: str | None
    floors_note: str | None
    note: str | None
    match: Literal["EXACT", "CHOSEN", "CANDIDATE"]
    verification_status: VerificationStatus
    amendment_note: str | None
    citation: Citation


class CalculationStep(Contract):
    kind: Literal["CONVERSION", "RANGE_CHECK", "ROAD_WIDTH_CHECK"]
    description: str
    result: str


class MissingInput(Contract):
    field: str
    question: str


class NoticeView(Contract):
    kind: Literal["PRESS_REPORT", "OFFICIAL_NOTICE"]
    operative: bool
    event_date: date | None
    headline: str
    body: str
    publisher: str
    url: str
    date_checked: date


class ContactView(Contract):
    name: str
    contact: str | None
    website: str | None


class LookupResponse(Contract):
    outcome: Outcome
    headline: str
    explanation: list[str]
    flags: list[Flag]
    original_inputs: LookupRequest
    normalized_inputs: NormalizedInputs
    matching_rules: list[RuleView]
    roads: list[RoadView]
    calculation_steps: list[CalculationStep]
    missing_information: list[MissingInput]
    optional_information: list[MissingInput] = Field(
        description="Answers that would settle a printed condition. The result stands without them."
    )
    source_limitations: list[str]
    confirm_with_authority: list[str]
    unresolved_notices: list[NoticeView]
    contacts: list[ContactView]
    next_action: str
    date_checked: date
    document_version: str
    dataset_version: str


class Choice(Contract):
    value: str
    label: str
    help: str | None = None


class RoadChoice(Contract):
    id: str
    name: str


class Example(Contract):
    id: str
    label: str
    request: LookupRequest


class Coverage(Contract):
    rules: int
    roads: int
    regulations: list[str]
    summary: str


class OptionsResponse(Contract):
    investigations: list[Choice]
    authorities: list[Choice]
    special_areas: list[Choice]
    old_city_zones: list[Choice]
    rear_boundaries: list[Choice]
    classifications: list[Choice]
    residential_categories: list[Choice]
    proposed_uses: list[Choice]
    area_units: list[Choice]
    width_units: list[Choice]
    roads: list[RoadChoice]
    examples: list[Example]
    coverage: Coverage
    dataset_version: str
    document_version: str
    date_checked: date


class SourceResponse(Contract):
    id: str
    title: str
    authority: str
    instrument: str
    document_version: str
    status_note: str
    amendment_status: str
    latest_amendment_seen: str | None
    effective_date: date | None
    file_last_modified: date | None
    date_checked: date
    source_url: str
    listing_url: str | None
    sha256: str
    byte_size: int
    page_count: int
    verified_pages: list[int]
    reuse_note: str


class DatasetTotals(Contract):
    """Every number is counted from the active dataset."""

    rules_in_use: int
    rules_replaced: int
    declared_roads: int
    source_documents: int
    recorded_gaps: int
    unresolved_conflicts: int
    records_needing_review: int
    documents_not_found: int


class DocumentSummary(Contract):
    source_id: str
    title: str
    label: str
    reference: str | None
    published_on: date | None
    date_checked: date
    rules_in_use: int
    status_note: str
    source_url: str
    listing_url: str | None
    byte_size: int
    page_count: int
    sha256: str


class InstrumentSummary(Contract):
    title: str
    authority: str
    jurisdiction: str
    documents: list[DocumentSummary]


class SearchRecord(Contract):
    """A document that was looked for, including the ones that were not found."""

    title: str
    authority: str
    reference: str | None
    legal_status: str
    outcome: str
    publication_date: date | None
    date_accessed: date
    geographic_scope: str
    uncertainty: str
    url: str | None


class OpenQuestion(Contract):
    id: str
    type: str
    explanation: str
    printed_values: list[str]
    regulation: str | None
    printed_page: str | None
    page_url: str | None
    next_step: str


class JurisdictionSummary(Contract):
    name: str
    covered: bool
    note: str | None
    website: str | None


class SourcesResponse(Contract):
    dataset_version: str
    date_checked: date
    totals: DatasetTotals
    instruments: list[InstrumentSummary]
    open_questions: list[OpenQuestion]
    searches: list[SearchRecord]
    jurisdictions: list[JurisdictionSummary]
    covered_areas: list[str]


class DomainSource(Contract):
    title: str
    version: str
    url: str


class DomainView(Contract):
    identifier: str
    display_name: str
    jurisdiction: str
    description: str
    source_types: list[str]
    capabilities: list[str]
    sources: list[DomainSource]


class DomainsResponse(Contract):
    domains: list[DomainView]
