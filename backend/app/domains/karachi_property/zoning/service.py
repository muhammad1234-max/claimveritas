"""Zoning service: load the active snapshot once per version, then evaluate in memory."""

from app.domains.karachi_property.schemas import (
    Choice,
    Coverage,
    DatasetTotals,
    DocumentSummary,
    Example,
    InstrumentSummary,
    JurisdictionSummary,
    LookupRequest,
    LookupResponse,
    OpenQuestion,
    OptionsResponse,
    RoadChoice,
    RuleView,
    SearchRecord,
    SourceResponse,
    SourcesResponse,
)
from app.domains.karachi_property.zoning.citations import page_url, rule_view
from app.domains.karachi_property.zoning.evaluator import evaluate
from app.domains.karachi_property.zoning.records import Dataset
from app.domains.karachi_property.zoning.repository import (
    ZoningDataUnavailable,
    active_version,
    load_active_dataset,
)
from app.domains.karachi_property.zoning.validation import validate_records

INVESTIGATIONS = (
    ("building_limits", "What the printed rules let you build", "Ratio, floors and open space."),
    ("height", "Height limit for a house", "House plots only."),
    ("change_of_use", "Change what a plot is used for", "For example, a house plot to a shop."),
    ("road", "Check if a road is on the printed list", "Roads declared for change of land use."),
)
CLASSIFICATIONS = {
    "residential_house": "House or bungalow plot",
    "commercial": "Commercial plot",
    "flat_site": "Flat site",
    "amenity": "Amenity plot (park, school)",
    "industrial": "Industrial plot",
    "residential_cum_commercial": "Residential-cum-commercial plot",
}
CATEGORIES = {"G": "Category G", "H": "Category H", "neither": "Neither G nor H"}
USES = {
    "commercial": "Shops or offices",
    "flats": "Flats",
    "residential": "Houses",
    "primary_school": "Primary school",
    "secondary_school": "Secondary school",
    "college": "College",
    "university": "University",
    "clinic": "Clinic",
    "hospital": "Hospital",
    "industrial": "Industrial",
    "petrol_or_cng": "Petrol pump or CNG station",
    "other": "Something else",
}
OLD_CITY = (
    "Lyari, Lea, Keamari, KPT area, Queens, parts of Jamshed Quarters, Garden East and West, Bath "
    "Island, Civil Lines, Frere Town, parts of Cantonment Quarters, Serai, Railway, Saddar, "
    "Preedy, Artillery Maidan, Ghulam Hussain Kasim, Old Town, Bunder, Market, Napier, Tahil Ram, "
    "Wadhomal Oddahram, Ranchore Lines, Ramsawami, Lawrence Road, Harchand Rai Vishandas, "
    "Soldier Bazar, Arambagh and Scheme 35 Jacob Lines."
)
SPECIAL_AREAS = {
    "old_city": ("An Old City quarter", OLD_CITY),
    "clifton_high_density": (
        "Clifton High Density Zone",
        "The coastal strip of Blocks 1 to 4, Clifton.",
    ),
    "other_high_density": (
        "Another High Density Zone",
        "A zone declared under regulation 25-16. The tool has no figures for it.",
    ),
    "katchi_abadi": ("A Katchi Abadi", "A settlement notified as a Katchi Abadi."),
}
REAR = {
    "public_street_or_open_space": "A public street, lane or open space",
    "another_plot": "Another plot",
}
UNKNOWN = Choice(value="unknown", label="I don't know")
_SBCA = {"authority": "sbca", "special_area": "none"}
EXAMPLES = (
    (
        "commercial-200",
        "Floors on a 200 sq yd commercial plot",
        _SBCA
        | {"investigation": "building_limits", "classification": "commercial", "plot_area": "200"},
    ),
    (
        "house-250",
        "Limits on a 250 sq yd house plot",
        _SBCA
        | {
            "investigation": "building_limits",
            "classification": "residential_house",
            "plot_area": "250",
        },
    ),
    (
        "house-height-240",
        "Height of a house on 240 sq yd",
        _SBCA
        | {"investigation": "height", "classification": "residential_house", "plot_area": "240"},
    ),
    (
        "old-city-shop",
        "A shop plot in the Old City, zone C",
        {
            "investigation": "building_limits",
            "authority": "sbca",
            "special_area": "old_city",
            "old_city_zone": "C",
            "classification": "commercial",
            "plot_area": "200",
            "road_width": "30",
        },
    ),
    (
        "industrial-800",
        "An industrial plot where the units disagree",
        _SBCA
        | {"investigation": "building_limits", "classification": "industrial", "plot_area": "800"},
    ),
    (
        "amenity-shops",
        "Shops on an amenity plot",
        {
            "investigation": "change_of_use",
            "authority": "sbca",
            "classification": "amenity",
            "proposed_use": "commercial",
        },
    ),
    (
        "tariq-road",
        "Is Tariq Road on the list?",
        {"investigation": "road", "authority": "sbca", "road_name": "Tariq Road"},
    ),
    (
        "dha-commercial",
        "A commercial plot in DHA",
        {
            "investigation": "building_limits",
            "authority": "dha",
            "classification": "commercial",
            "plot_area": "200",
        },
    ),
)


def _choices(items: dict[str, str]) -> list[Choice]:
    return [Choice(value=value, label=label) for value, label in items.items()] + [UNKNOWN]


class ZoningService:
    def __init__(self, engine):
        self.engine = engine
        self._dataset: Dataset | None = None
        self._overview: SourcesResponse | None = None

    def dataset(self) -> Dataset:
        """Snapshots are immutable, so only a new active version needs a reload."""
        with self.engine.connect() as connection:
            active = active_version(connection)
            if active is None:
                raise ZoningDataUnavailable
            cached = self._dataset
            if cached is None or cached.version != active.version:
                cached = self._dataset = load_active_dataset(connection)
        return cached

    def lookup(self, request: LookupRequest) -> LookupResponse:
        return evaluate(request, self.dataset())

    def rule(self, rule_id: str) -> RuleView | None:
        dataset = self.dataset()
        rule = dataset.rule(rule_id)
        return rule and rule_view(dataset, rule, "RELATED")

    def source(self, source_id: str) -> SourceResponse | None:
        dataset = self.dataset()
        document = dataset.document(source_id)
        if document is None:
            return None
        version = dataset.instrument_version(document.instrument_version_id)
        instrument = next(i for i in dataset.instruments if i.id == version.instrument_id)
        return SourceResponse(
            id=document.id,
            title=document.title,
            authority=dataset.authority(document.authority_id).name,
            instrument=instrument.title,
            document_version=version.label,
            status_note=version.status_note,
            amendment_status=version.amendment_status,
            latest_amendment_seen=version.latest_amendment_seen,
            effective_date=version.effective_date,
            file_last_modified=document.file_last_modified,
            date_checked=document.date_checked,
            source_url=document.source_url,
            listing_url=document.parent_url,
            sha256=document.sha256,
            byte_size=document.byte_size,
            page_count=document.page_count,
            verified_pages=[p.pdf_page for p in dataset.pages if p.document_id == document.id],
            reuse_note=document.reuse_note,
        )

    def options(self) -> OptionsResponse:
        dataset = self.dataset()
        live = dataset.live_rules
        present = {rule.plot_classification for rule in live if rule.table_row}
        areas = {rule.special_area for rule in live}
        return OptionsResponse(
            investigations=[Choice(value=v, label=label, help=h) for v, label, h in INVESTIGATIONS],
            authorities=[
                Choice(value=item.id, label=item.selection_label)
                for item in sorted(
                    dataset.authorities, key=lambda item: item.lookup_status != "COVERED"
                )
                if item.selection_label
            ]
            + [UNKNOWN],
            special_areas=[
                Choice(value="none", label="No"),
                *(
                    Choice(value=value, label=label, help=text)
                    for value, (label, text) in SPECIAL_AREAS.items()
                    if value in areas
                ),
                UNKNOWN,
            ],
            old_city_zones=[
                Choice(
                    value=rule.old_city_zone,
                    label=f"Zone {rule.old_city_zone}",
                    help=rule.plain_explanation,
                )
                for rule in sorted(live, key=lambda rule: rule.old_city_zone or "")
                if rule.old_city_zone and rule.category == "special_area"
            ]
            + [UNKNOWN],
            rear_boundaries=_choices(REAR),
            classifications=_choices({k: v for k, v in CLASSIFICATIONS.items() if k in present}),
            residential_categories=_choices(CATEGORIES),
            proposed_uses=_choices(USES),
            area_units=[
                Choice(value="sq_yd", label="sq yd"),
                Choice(value="sq_ft", label="sq ft"),
                Choice(value="sq_m", label="sq m"),
            ],
            width_units=[Choice(value="ft", label="ft"), Choice(value="m", label="m")],
            roads=[RoadChoice(id=road.id, name=road.printed_name) for road in dataset.roads],
            examples=[
                Example(id=i, label=label, request=LookupRequest(**request))
                for i, label, request in EXAMPLES
            ],
            coverage=Coverage(
                rules=len(live),
                roads=len(dataset.roads),
                regulations=sorted({rule.regulation for rule in live}),
                summary="House, commercial, flat, amenity and industrial plot tables, the Old "
                "City zones and tables, the Clifton High Density Zone, Katchi Abadi limits, house "
                "heights, change of use clauses, and the printed list of declared roads.",
            ),
            dataset_version=dataset.version,
            document_version="; ".join(v.label for v in dataset.instrument_versions),
            date_checked=dataset.date_checked,
        )

    def sources(self) -> SourcesResponse:
        dataset = self.dataset()
        if self._overview is None or self._overview.dataset_version != dataset.version:
            self._overview = _overview(dataset)
        return self._overview


def _overview(dataset: Dataset) -> SourcesResponse:
    live = dataset.live_rules
    # A warning about the source itself is a question only the authority can answer.
    questions = [
        finding
        for finding in validate_records(dataset)
        if finding.severity == "WARNING" and finding.origin == "SOURCE"
    ]
    in_question = {rule_id for finding in questions for rule_id in finding.rule_ids}

    def document_summary(version, document) -> DocumentSummary:
        return DocumentSummary(
            source_id=document.id,
            title=document.title,
            label=version.label,
            reference=version.latest_amendment_seen if version.published_on else None,
            published_on=version.published_on,
            date_checked=document.date_checked,
            rules_in_use=sum(rule.document_id == document.id for rule in live),
            status_note=version.status_note,
            source_url=document.source_url,
            listing_url=document.parent_url,
            byte_size=document.byte_size,
            page_count=document.page_count,
            sha256=document.sha256,
        )

    def question(finding) -> OpenQuestion:
        source = finding.sources[0] if finding.sources else None
        return OpenQuestion(
            id=finding.id,
            type=finding.type,
            explanation=finding.explanation,
            printed_values=finding.original_values,
            regulation=source and source.regulation,
            printed_page=source and source.printed_page,
            page_url=source and page_url(dataset.document(source.document_id), source.pdf_page),
            next_step=finding.recommended_action,
        )

    return SourcesResponse(
        dataset_version=dataset.version,
        date_checked=dataset.date_checked,
        totals=DatasetTotals(
            rules_in_use=len(live),
            rules_replaced=len(dataset.rules) - len(live),
            declared_roads=len(dataset.roads),
            source_documents=len(dataset.documents),
            recorded_gaps=sum(rule.category == "source_gap" for rule in live),
            unresolved_conflicts=len(questions),
            records_needing_review=len(in_question)
            + sum(road.verification_status == "REQUIRES_REVIEW" for road in dataset.roads),
            documents_not_found=sum(a.outcome == "UNAVAILABLE" for a in dataset.acquisitions),
        ),
        instruments=[
            InstrumentSummary(
                title=instrument.title,
                authority=dataset.authority(instrument.authority_id).name,
                jurisdiction=instrument.jurisdiction,
                documents=[
                    document_summary(version, document)
                    for version in dataset.instrument_versions
                    if version.instrument_id == instrument.id
                    for document in dataset.documents
                    if document.instrument_version_id == version.id
                ],
            )
            for instrument in dataset.instruments
        ],
        open_questions=[question(finding) for finding in questions],
        searches=[
            SearchRecord(
                **item.model_dump(exclude={"id", "document_id", "sha256", "source_url"}),
                url=item.source_url,
            )
            for item in dataset.acquisitions
        ],
        jurisdictions=[
            JurisdictionSummary(
                name=item.name,
                covered=item.lookup_status == "COVERED",
                note=item.notice,
                website=item.website,
            )
            for item in dataset.authorities
            if item.selection_label
        ],
        covered_areas=[
            label
            for value, (label, _help) in SPECIAL_AREAS.items()
            if any(rule.special_area == value and rule.deterministic for rule in live)
        ],
    )
