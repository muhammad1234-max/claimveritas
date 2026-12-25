"""Turn stored rules into cited views. Every view carries its own page reference."""

from decimal import Decimal

from app.domains.karachi_property.schemas import (
    Citation,
    ConflictView,
    PageNote,
    PrintedValue,
    RoadView,
    RuleView,
)
from app.domains.karachi_property.zoning.conditions import Answers, evaluate_note
from app.domains.karachi_property.zoning.measure import plain
from app.domains.karachi_property.zoning.records import Dataset, Document, Road, Rule


def page_url(document: Document, pdf_page: int) -> str:
    return f"{document.source_url}#page={pdf_page}"


def cite(dataset: Dataset, record: Rule | Road) -> Citation:
    document = dataset.document(record.document_id)
    version = dataset.instrument_version(document.instrument_version_id)
    instrument = next(i for i in dataset.instruments if i.id == version.instrument_id)
    rule = record if isinstance(record, Rule) else dataset.rule(record.rule_id)
    return Citation(
        source_id=document.id,
        rule_id=rule.id,
        authority=dataset.authority(document.authority_id).name,
        instrument=instrument.title,
        regulation=rule.regulation,
        printed_page=record.printed_page,
        pdf_page=record.pdf_page,
        document_version=version.label,
        file_last_modified=document.file_last_modified,
        date_checked=record.date_checked,
        page_url=page_url(document, record.pdf_page),
        document_url=document.source_url,
        document_bytes=document.byte_size,
        listing_url=document.parent_url,
        document_sha256=document.sha256,
    )


def floors_in_words(rule: Rule) -> str:
    upper = rule.upper_floors
    words = f"ground floor plus {upper} upper floor{'' if upper == 1 else 's'}"
    return f"basement, {words}" if rule.basement_printed else words


def _values(rule: Rule) -> list[PrintedValue]:
    values = []

    def add(key, label, printed, value=None, unit=None, note=None):
        if printed is not None:
            values.append(
                PrintedValue(
                    key=key,
                    label=label,
                    printed=printed,
                    value=None if value is None else Decimal(plain(Decimal(value))),
                    unit=unit,
                    note=note,
                )
            )

    if rule.printed_area:
        metric = f" ({rule.printed_area_metric})" if rule.printed_area_metric else ""
        unit = " sq yd" if rule.table_row and rule.original_area_unit == "sq_yd" else ""
        add("plot_area", "Printed plot size", f"{rule.printed_area}{unit}{metric}")
    if rule.floors_printed:
        add(
            "floors",
            "Maximum floors",
            rule.floors_printed,
            note=f"Read as {floors_in_words(rule)}.",
        )
    add(
        "far",
        "Floor area ratio",
        rule.far_printed,
        rule.far_value,
        "times the plot area",
    )
    add("footprint", "Footprint", rule.footprint_printed)
    add("height", "Maximum height", rule.height_printed, rule.height_ft, "ft")
    if rule.max_storeys:
        add("storeys", "Maximum storeys", str(rule.max_storeys), rule.max_storeys, "storeys")
    for key, label, setback in (
        ("arcade", "Minimum arcade", rule.arcade),
        ("front_setback", "Front open space", rule.front_setback),
        ("side_setback", "Side open space", rule.side_setback),
        ("rear_setback", "Rear open space", rule.rear_setback),
    ):
        if setback:
            metres = f" ({setback.metres_printed} m)" if setback.metres_printed else ""
            add(key, label, f"{plain(setback.feet)} ft{metres}", setback.feet, "ft", setback.note)
    if rule.min_road_width_ft:
        width = rule.min_road_width_ft
        add("road_width", "Minimum road width", f"{plain(width)} ft", width, "ft")
    return values


def _not_printed(rule: Rule) -> list[str]:
    """Blank cells matter: a blank is not zero and not “no limit”."""
    if not rule.table_row or rule.category == "source_gap":
        return []
    cells = [
        # The Old City tables print a reference to the zone ratios in this column.
        ("floor area ratio", rule.far_printed or rule.special_area == "old_city" or None),
        ("front open space", rule.front_setback or rule.arcade),
        ("side open space", rule.side_setback),
        ("rear open space", rule.rear_setback),
    ]
    if rule.regulation in ("25-3.1", "25-5.2"):
        cells.append(("maximum floors", rule.floors_printed))
    if rule.regulation != "25-5.2":
        cells.append(("footprint", rule.footprint_printed))
    return [label for label, value in cells if value is None]


def _notes(dataset, rule, notes, answers):
    views = []
    for note in notes:
        document = dataset.document(note.document_id or rule.document_id)
        status, missing = evaluate_note(note, answers)
        views.append(
            PageNote(
                **note.model_dump(exclude={"checks", "document_id"}),
                page_url=page_url(document, note.pdf_page),
                source_id=document.id,
                status=status,
                missing=missing,
            )
        )
    return views


def rule_view(
    dataset: Dataset, rule: Rule, role: str = "APPLIES", answers: Answers | None = None
) -> RuleView:
    """Without `answers`, no condition is evaluated."""
    replacement = rule.superseded_by and dataset.instrument_version(rule.superseded_by)
    return RuleView(
        id=rule.id,
        role=role,
        regulation=rule.regulation,
        title=rule.title,
        source_text=rule.source_text,
        plain_explanation=rule.plain_explanation,
        values=_values(rule),
        not_printed=_not_printed(rule),
        conditions=_notes(dataset, rule, rule.conditions, answers),
        exceptions=_notes(dataset, rule, rule.exceptions, answers),
        conflicts=[
            ConflictView(field=c.field, values=list(c.values), explanation=c.explanation)
            for c in rule.known_conflicts
        ],
        verification_status=rule.verification_status,
        applicability_status=rule.applicability_status,
        amendment_note=rule.amendment_note,
        replaced_by=replacement.label if replacement else None,
        citation=cite(dataset, rule),
    )


def road_view(dataset: Dataset, road: Road, match: str) -> RoadView:
    return RoadView(
        id=road.id,
        number=road.road_number,
        printed_name=road.printed_name,
        printed_limits=road.printed_limits,
        floors_note=road.floors_note,
        note=road.note,
        match=match,
        verification_status=road.verification_status,
        amendment_note=road.amendment_note,
        citation=cite(dataset, road),
    )
