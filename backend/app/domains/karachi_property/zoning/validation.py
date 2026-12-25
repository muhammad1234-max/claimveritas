"""Deterministic checks of a whole dataset, separate from any lookup.

The engine looks for four kinds of problem: size ranges, printed measurements, conflicts inside
the source, and provenance. It never changes a rule.

- BLOCKING: the data itself cannot be trusted, for example a dropped row or a unit mismatch that
  nobody has reviewed. The importer does not activate such a dataset.
- WARNING: the official source is unclear or incomplete, and a person has recorded it. Lookups it
  affects return the printed text and no answer.
- INFORMATIONAL: worth knowing, and no answer depends on it. Findings about text that a later
  notification replaced are always informational.
"""

import hashlib
import json
import re
from collections import Counter, defaultdict
from collections.abc import Iterator
from decimal import Decimal, localcontext
from itertools import combinations
from pathlib import Path
from typing import TYPE_CHECKING, Literal, get_args
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict

from app.domains.karachi_property.zoning.measure import M_PER_FT, SQ_M_PER_SQ_YD, plain
from app.domains.karachi_property.zoning.records import Dataset, Road, Rule
from app.domains.karachi_property.zoning.roads import normalise

if TYPE_CHECKING:
    from app.domains.karachi_property.zoning.importer import LoadedDataset

# The printed metres are rounded, some of them to one decimal place. These limits separate that
# rounding from a real disagreement. They are not legal tolerances.
AREA_TOLERANCE = Decimal("0.01")
LENGTH_TOLERANCE = Decimal("0.03")
OFFICIAL_HOST = ".gos.pk"
# Plot tables step in whole square yards, so 120 to 121 is a step and not a missing row.
STEP = Decimal(1)

Severity = Literal["BLOCKING", "WARNING", "INFORMATIONAL"]
SEVERITIES = get_args(Severity)


class View(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class SourceRef(View):
    document_id: str
    regulation: str
    printed_page: str
    pdf_page: int


class Measurement(View):
    printed: str
    printed_metric: str
    converted: str
    absolute_difference: str
    relative_difference_percent: Decimal
    tolerance_percent: Decimal


class Finding(View):
    id: str
    type: str
    severity: Severity
    origin: Literal["SOURCE", "DATA_ENTRY", "COVERAGE"]
    rule_ids: list[str]
    sources: list[SourceRef]
    original_values: list[str]
    explanation: str
    detection: Literal["AUTOMATIC", "REVIEWED_ANNOTATION"]
    verification_status: str
    recommended_action: str
    superseded: bool = False
    measurement: Measurement | None = None


CHECK_ENTRY = "Compare the record with the cited page and correct the dataset."
ASK = "Ask the authority in writing which printed value is correct."


def _refs(*records: Rule | Road) -> list[SourceRef]:
    return [
        SourceRef(
            document_id=record.document_id,
            regulation=record.regulation if isinstance(record, Rule) else "18-13.1",
            printed_page=record.printed_page,
            pdf_page=record.pdf_page,
        )
        for record in records
    ]


def _finding(kind, key, severity, origin, rules, explanation, action, **extra) -> Finding:
    old = bool(rules) and all(rule.superseded_by for rule in rules)
    if old:
        severity = "INFORMATIONAL"
        explanation += " A later notification replaced this text, so no lookup uses it."
    return Finding(
        id=f"{kind.lower().replace('_', '-')}:{key}",
        type=kind,
        severity=severity,
        origin=origin,
        rule_ids=[rule.id for rule in rules],
        sources=extra.pop("sources", None) or _refs(*rules),
        original_values=extra.pop("values", []),
        explanation=explanation,
        detection=extra.pop("detection", "AUTOMATIC"),
        verification_status=rules[0].verification_status if rules else "NOT_APPLICABLE",
        recommended_action=action,
        superseded=old,
        **extra,
    )


# ---- A. size ranges -------------------------------------------------------------------


def _family(rule: Rule):
    """Rows are compared only when every one of these is the same."""
    return (
        rule.superseded_by or "", rule.category.replace("source_gap", "bulk_standard"),
        rule.regulation, rule.jurisdiction, rule.plot_classification or "",
        rule.special_area or "", rule.old_city_zone or "", rule.residential_category or "",
        rule.original_area_unit or "",
    )  # fmt: skip


def _ranges(dataset: Dataset) -> Iterator[Finding]:
    families = defaultdict(list)
    for rule in dataset.rules:
        if rule.min_area_sq_yd is not None or rule.max_area_sq_yd is not None:
            families[_family(rule)].append(rule)
    for rules in families.values():
        rows = sorted(
            (rule for rule in rules if rule.category != "source_gap"),
            key=lambda rule: (rule.min_area_sq_yd or 0, not rule.min_inclusive),
        )
        yield from _family_findings(rows, [r for r in rules if r.category == "source_gap"])
    yield from _conditional_overlaps(dataset)


def _family_findings(rows: list[Rule], recorded_gaps: list[Rule]) -> Iterator[Finding]:
    if not rows:
        return
    first = rows[0]
    for rule in rows:
        low, high = rule.min_area_sq_yd, rule.max_area_sq_yd
        if low is not None and low == high and not (rule.min_inclusive and rule.max_inclusive):
            yield _finding(
                "UNREACHABLE_RULE", rule.id, "BLOCKING", "DATA_ENTRY", [rule],
                "The size range contains no value, so this row can never match.", CHECK_ENTRY,
                values=[rule.printed_area or ""],
            )  # fmt: skip
    if first.min_area_sq_yd is not None and first.residential_category is None:
        yield _finding(
            "RANGE_STARTS_ABOVE_ZERO", first.id, "INFORMATIONAL", "COVERAGE", [first],
            f"The smallest printed size is {plain(first.min_area_sq_yd)} sq yd. Smaller plots "
            "get no figure.", "No action if the source prints a minimum plot size.",
            values=[first.printed_area or plain(first.min_area_sq_yd)],
        )  # fmt: skip
    steps = []
    widest = first  # the row that reaches furthest so far
    for rule in rows[1:]:
        end, start = widest.max_area_sq_yd, rule.min_area_sq_yd
        pair = [widest, rule]
        values = [row.printed_area or row.title for row in pair]
        key = f"{widest.id}:{rule.id}"
        if (start, rule.min_inclusive, rule.max_area_sq_yd, rule.max_inclusive) == (
            widest.min_area_sq_yd, widest.min_inclusive, end, widest.max_inclusive,
        ):  # fmt: skip
            yield _finding(
                "DUPLICATE_RANGE", key, "BLOCKING", "DATA_ENTRY", pair,
                "Two rows of the same table have the same size range.", CHECK_ENTRY, values=values,
            )  # fmt: skip
        elif end is None or start is None or start < end:
            known = any(
                c.other_rule_id in (widest.id, rule.id) for r in pair for c in r.known_conflicts
            )
            yield _finding(
                "OVERLAPPING_RANGE", key, "WARNING" if known else "BLOCKING",
                "SOURCE" if known else "DATA_ENTRY", pair,
                "Two rows of the same table cover some of the same sizes.",
                ASK if known else CHECK_ENTRY, values=values,
            )  # fmt: skip
        elif start == end and rule.min_inclusive and widest.max_inclusive:
            yield _finding(
                "AMBIGUOUS_BOUNDARY", key, "WARNING", "SOURCE", pair,
                f"Both rows include exactly {plain(end)} sq yd.", ASK, values=values,
            )  # fmt: skip
        elif start == end and not rule.min_inclusive and not widest.max_inclusive:
            yield _finding(
                "BOUNDARY_NOT_COVERED", key, "WARNING", "SOURCE", pair,
                f"No row covers exactly {plain(end)} sq yd.", ASK, values=values,
            )  # fmt: skip
        elif start > end:
            if start - end <= STEP and start == int(start) and end == int(end):
                steps.append((widest, rule))
            else:
                yield _missing(widest, rule, recorded_gaps, key)
        if end is not None and (rule.max_area_sq_yd is None or rule.max_area_sq_yd > end):
            widest = rule
    if steps:
        yield _finding(
            "FRACTIONAL_STEP", first.id, "INFORMATIONAL", "SOURCE",
            list(dict.fromkeys(rule for pair in steps for rule in pair)),
            "The rows step in whole square yards, so a size such as "
            f"{plain(steps[0][0].max_area_sq_yd)}.5 sq yd falls between two rows. It returns a "
            "gap, not a neighbouring row.", "No action. The step is printed that way.",
            values=[f"{plain(a.max_area_sq_yd)} / {plain(b.min_area_sq_yd)}" for a, b in steps],
        )  # fmt: skip


def _missing(before: Rule, after: Rule, recorded: list[Rule], key: str) -> Finding:
    low, high = before.max_area_sq_yd, after.min_area_sq_yd
    middle = (low + high) / 2
    gap = next((rule for rule in recorded if rule.covers(middle)), None)
    return _finding(
        "MISSING_RANGE", key, "WARNING" if gap else "BLOCKING", "SOURCE" if gap else "DATA_ENTRY",
        [before, after, *([gap] if gap else [])],
        f"No row covers plots above {plain(low)} and below {plain(high)} sq yd."
        + (" The gap was checked on the page and recorded." if gap else " No gap is recorded."),
        "Find the complete table or a later notification." if gap else CHECK_ENTRY,
        values=[before.printed_area or before.title, after.printed_area or after.title],
    )  # fmt: skip


def _conditional_overlaps(dataset: Dataset) -> Iterator[Finding]:
    for special in dataset.rules:
        if special.residential_category is None:
            continue
        general = [
            rule
            for rule in dataset.rules
            if rule.residential_category is None
            and _family(rule)[:7] == _family(special)[:7]
            and rule.covers(special.min_area_sq_yd)
        ]
        if general:
            yield _finding(
                "CONDITIONAL_OVERLAP", special.id, "INFORMATIONAL", "SOURCE", [special, *general],
                f"The category {special.residential_category} row overlaps a general row. They "
                "have different conditions, so this is not an error. A lookup shows both.",
                "Ask the authority which row applies to a category plot.",
                values=[rule.printed_area or rule.title for rule in (special, *general)],
            )  # fmt: skip


# ---- B. printed measurements ------------------------------------------------------------


def _numbers(text: str) -> list[Decimal]:
    return [Decimal(value) for value in re.findall(r"\d+(?:\.\d+)?", text)]


def _pairs(rule: Rule):
    """Every place where the page prints one measurement in two units."""
    if rule.printed_area_metric and rule.original_area_unit == "sq_yd":
        bounds = [v for v in (rule.min_area_sq_yd, rule.max_area_sq_yd) if v is not None]
        metric = _numbers(rule.printed_area_metric.replace("m²", ""))
        if len(bounds) == len(metric):
            for yards, metres in zip(bounds, metric, strict=True):
                yield "plot_area", yards, "sq yd", metres, "m²", SQ_M_PER_SQ_YD, AREA_TOLERANCE
        else:
            yield "plot_area", None, "sq yd", None, "m²", SQ_M_PER_SQ_YD, AREA_TOLERANCE
    for name in ("front_setback", "side_setback", "rear_setback", "arcade"):
        setback = getattr(rule, name)
        if setback and setback.metres_printed:
            metres = Decimal(setback.metres_printed)
            yield name, setback.feet, "ft", metres, "m", M_PER_FT, LENGTH_TOLERANCE
    height = re.search(r"([\d.]+) ?ft \(([\d.]+) ?m\)", rule.height_printed or "")
    if height:
        feet, metres = map(Decimal, height.groups())
        yield "height", feet, "ft", metres, "m", M_PER_FT, LENGTH_TOLERANCE


def _measurements(dataset: Dataset) -> Iterator[Finding]:
    for rule in dataset.rules:
        for field, value, unit, metric, metric_unit, factor, tolerance in _pairs(rule):
            if value is None:
                yield _finding(
                    "UNREADABLE_MEASUREMENT", f"{rule.id}:{field}", "BLOCKING", "DATA_ENTRY",
                    [rule], "The metric text does not have one number for each printed bound.",
                    CHECK_ENTRY, values=[rule.printed_area or "", rule.printed_area_metric or ""],
                )  # fmt: skip
                continue
            with localcontext() as context:
                context.prec = 50
                converted = value * factor
                difference = abs(converted - metric)
                relative = difference / converted
                if relative <= tolerance:
                    continue
                other = metric / factor
            reviewed = [c for c in rule.known_conflicts if c.field == field]
            # The annotation must cover the disputed sizes, or a lookup would still answer there.
            covered = any(field != "plot_area" or c.affects((value + other) / 2) for c in reviewed)
            digits = Decimal("0.01")
            yield _finding(
                "UNIT_CONFLICT", f"{rule.id}:{field}:{plain(value)}",
                "WARNING" if covered else "BLOCKING", "SOURCE" if covered else "DATA_ENTRY", [rule],
                f"The page prints {plain(value)} {unit} and {plain(metric)} {metric_unit} as the "
                f"same measurement. {plain(value)} {unit} is {plain(converted.quantize(digits))} "
                f"{metric_unit}, and {plain(metric)} {metric_unit} is "
                f"{plain(other.quantize(digits))} {unit}."
                + (
                    " It was checked on the page. A lookup that depends on it shows both values "
                    "and does not choose."
                    if covered
                    else " Nobody has reviewed this, so it may be a copying mistake."
                ),
                ASK if covered else CHECK_ENTRY,
                values=[f"{plain(value)} {unit}", f"{plain(metric)} {metric_unit}"],
                measurement=Measurement(
                    printed=f"{plain(value)} {unit}",
                    printed_metric=f"{plain(metric)} {metric_unit}",
                    converted=f"{plain(converted.quantize(Decimal('0.0001')))} {metric_unit}",
                    absolute_difference=f"{plain(difference.quantize(Decimal('0.0001')))} "
                    f"{metric_unit}",
                    relative_difference_percent=(relative * 100).quantize(digits),
                    tolerance_percent=tolerance * 100,
                ),
            )  # fmt: skip


# ---- C. conflicts inside the source -------------------------------------------------------


def _conflicts(dataset: Dataset) -> Iterator[Finding]:
    measured = {(rule.id, field) for rule in dataset.rules for field in _mismatched(rule)}
    for rule in dataset.rules:
        for conflict in rule.known_conflicts:
            # Unit conflicts are reported by the measurement check. The rule beside one shares it.
            if {(rule.id, conflict.field), (conflict.other_rule_id, conflict.field)} & measured:
                continue
            yield _finding(
                "FAR_CONFLICT" if conflict.field == "far" else "SOURCE_CONFLICT",
                f"{rule.id}:{conflict.field}", "WARNING", "SOURCE", [rule], conflict.explanation,
                ASK, values=list(conflict.values), detection="REVIEWED_ANNOTATION",
            )  # fmt: skip
        if rule.verification_status == "REQUIRES_REVIEW" and not rule.known_conflicts:
            yield _finding(
                "UNCLEAR_TEXT", rule.id, "WARNING", "SOURCE", [rule], rule.plain_explanation, ASK,
                values=[rule.source_text], detection="REVIEWED_ANNOTATION",
            )  # fmt: skip
        if rule.verification_status == "INCOMPLETE_SOURCE" and rule.category != "source_gap":
            yield _finding(
                "SOURCE_TEXT_MISSING", rule.id, "WARNING", "SOURCE", [rule],
                rule.plain_explanation, "Obtain the base text from the authority.",
                detection="REVIEWED_ANNOTATION",
            )  # fmt: skip
        ratios = {
            ratio
            for note in (*rule.conditions, *rule.exceptions)
            for ratio in re.findall(r"\b1:\d+(?:\.\d+)?", note.text)
            if rule.far_value and Decimal(ratio[2:]) != rule.far_value
        }
        if ratios:
            yield _finding(
                "NOTE_PRINTS_OTHER_RATIO", rule.id, "INFORMATIONAL", "SOURCE", [rule],
                f"A note on this row prints {', '.join(sorted(ratios))}, and the row prints "
                f"{rule.far_printed}. The note is shown and not applied.",
                "Ask the authority whether the note applies to the plot.",
                values=[rule.far_printed, *sorted(ratios)],
            )  # fmt: skip
    yield from _references(dataset)
    yield from _roads(dataset)


def _mismatched(rule: Rule) -> set[str]:
    return {
        field
        for field, value, _unit, metric, _metric_unit, factor, tolerance in _pairs(rule)
        if value is not None and abs(value * factor - metric) > tolerance * value * factor
    }


def _references(dataset: Dataset) -> Iterator[Finding]:
    seen = defaultdict(list)
    for rule in dataset.rules:
        if rule.table_row and rule.category != "source_gap":
            seen[(*_family(rule), rule.printed_area)].append(rule)
        authority = dataset.authority(rule.authority_id)
        if authority and authority.jurisdiction != rule.jurisdiction:
            yield _finding(
                "JURISDICTION_CONFLICT", rule.id, "BLOCKING", "DATA_ENTRY", [rule],
                f"The rule says {rule.jurisdiction}, and its authority covers "
                f"{authority.jurisdiction}.", CHECK_ENTRY,
                values=[rule.jurisdiction, authority.jurisdiction],
            )  # fmt: skip
    for rules in seen.values():
        if len(rules) > 1:
            yield _finding(
                "DUPLICATE_REFERENCE", rules[0].id, "BLOCKING", "DATA_ENTRY", rules,
                "Two records cite the same row of the same table.", CHECK_ENTRY,
                values=[rules[0].printed_area or ""],
            )  # fmt: skip


def _roads(dataset: Dataset) -> Iterator[Finding]:
    names = {
        road.id: {normalise(name) for name in (road.printed_name, *road.spelling_variants)}
        for road in dataset.roads
    }
    for one, two in combinations(dataset.roads, 2):
        shared = names[one.id] & names[two.id]
        if shared:
            yield _finding(
                "ROAD_NAME_CONFLICT", f"{one.id}:{two.id}", "BLOCKING", "DATA_ENTRY", [],
                "Two listed roads share a spelling, so a name could match either.", CHECK_ENTRY,
                values=sorted(shared), sources=_refs(one, two),
            )  # fmt: skip
    for road in dataset.roads:
        if road.verification_status == "REQUIRES_REVIEW":
            yield _finding(
                "ROAD_NAME_CONFLICT", road.id, "WARNING", "SOURCE", [],
                road.note or "The printed road name is unclear.", ASK,
                values=[road.printed_name, *road.ambiguous_names], sources=_refs(road),
                detection="REVIEWED_ANNOTATION",
            )  # fmt: skip


# ---- D. provenance ------------------------------------------------------------------------


def _provenance(dataset: Dataset) -> Iterator[Finding]:
    def issue(kind, key, severity, origin, text, action, values=()):
        return _finding(kind, key, severity, origin, [], text, action, values=list(values))

    versions = {version.id: version for version in dataset.instrument_versions}
    cited = {rule.document_id for rule in dataset.rules} | {
        note.document_id
        for rule in dataset.rules
        for note in (*rule.conditions, *rule.exceptions)
        if note.document_id
    }
    for digest, count in Counter(document.sha256 for document in dataset.documents).items():
        if count > 1:
            yield issue(
                "DUPLICATE_DOCUMENT", digest[:12], "BLOCKING", "DATA_ENTRY",
                "Two documents have the same fingerprint.", CHECK_ENTRY, [digest],
            )  # fmt: skip
    for document in dataset.documents:
        host = urlsplit(document.source_url).hostname or ""
        if not host.endswith(OFFICIAL_HOST):
            yield issue(
                "UNOFFICIAL_SOURCE", document.id, "BLOCKING", "DATA_ENTRY",
                "A rule document must come from a Sindh government website.", CHECK_ENTRY, [host],
            )  # fmt: skip
        if document.id not in cited:
            yield issue(
                "DOCUMENT_NOT_CITED", document.id, "INFORMATIONAL", "COVERAGE",
                "No rule cites this document.", "Remove it, or add the rules that use it.",
            )  # fmt: skip
    for version in versions.values():
        if version.published_on is None:
            yield issue(
                "PUBLICATION_DATE_UNKNOWN", version.id, "INFORMATIONAL", "COVERAGE",
                "No publication date is recorded for this copy.",
                "Ask the authority for the date.", [version.label],
            )  # fmt: skip
        elif version.published_on > dataset.date_checked:
            yield issue(
                "INVALID_DATE", version.id, "BLOCKING", "DATA_ENTRY",
                "The publication date is after the date the source was checked.", CHECK_ENTRY,
                [version.published_on.isoformat(), dataset.date_checked.isoformat()],
            )  # fmt: skip
    for rule in dataset.rules:
        if rule.superseded_on and (
            rule.superseded_on != versions[rule.superseded_by].published_on
            or (rule.effective_date and rule.effective_date > rule.superseded_on)
        ):
            yield Finding(
                **_finding(
                    "INVALID_INTERVAL", rule.id, "BLOCKING", "DATA_ENTRY", [rule],
                    "The dates of this rule and of the notification that replaced it disagree.",
                    CHECK_ENTRY, values=[rule.superseded_on.isoformat()],
                ).model_dump()
                | {"severity": "BLOCKING"}
            )  # fmt: skip
    undated = sum(rule.effective_date is None for rule in dataset.live_rules)
    if undated:
        yield issue(
            "EFFECTIVE_DATE_NOT_STATED", "rules", "INFORMATIONAL", "COVERAGE",
            f"{undated} rules in use have no effective date. The notifications say “immediate "
            "effect” without a calendar date.", "Ask the authority for the dates.",
        )  # fmt: skip
    documents = {document.id: document for document in dataset.documents}
    for item in dataset.acquisitions:
        if item.document_id and (
            item.document_id not in documents or documents[item.document_id].sha256 != item.sha256
        ):
            yield issue(
                "FINGERPRINT_CHANGED", item.id, "BLOCKING", "DATA_ENTRY",
                "The search record and the document list give different fingerprints.", CHECK_ENTRY,
            )  # fmt: skip
        if item.outcome == "UNAVAILABLE":
            yield issue(
                "INSTRUMENT_UNAVAILABLE", item.id, "WARNING", "COVERAGE",
                f"{item.title}: {item.uncertainty}", f"Request a copy from: {item.authority}.",
                [item.reference] if item.reference else [],
            )  # fmt: skip


def check_files(dataset: Dataset, folder: Path) -> list[Finding]:
    """Compare downloaded source files with the recorded fingerprints. Nothing is downloaded."""
    findings = []
    for document in dataset.documents:
        path = folder / urlsplit(document.source_url).path.rsplit("/", 1)[-1]
        if not path.is_file():
            continue
        with path.open("rb") as file:
            digest = hashlib.file_digest(file, "sha256").hexdigest()
        if digest != document.sha256:
            findings.append(
                _finding(
                    "FINGERPRINT_CHANGED", f"{document.id}:file", "BLOCKING", "SOURCE", [],
                    "The file is not the copy that was read. Its rules must be checked again.",
                    "Read the new file and publish a new dataset version.",
                    values=[document.sha256, digest],
                )
            )  # fmt: skip
    return findings


# ---- the whole run ---------------------------------------------------------------------------


def validate_records(dataset: Dataset) -> list[Finding]:
    """Check a dataset that was already accepted, for example one read from the database."""
    findings = [
        finding
        for check in (_ranges, _measurements, _conflicts, _provenance)
        for finding in check(dataset)
    ]
    return sorted(findings, key=lambda item: (SEVERITIES.index(item.severity), item.type, item.id))


def validate(loaded: "LoadedDataset") -> list[Finding]:
    """Check a dataset that was just loaded, including the records that could not be accepted."""
    rejected = [
        _finding(
            "INVALID_RECORD", f"{item.record_type}:{item.position}", "BLOCKING", "DATA_ENTRY", [],
            f"The {item.record_type} {item.record_id or 'without an id'} was refused: "
            + "; ".join(item.reasons), CHECK_ENTRY, values=item.reasons,
        )
        for item in loaded.quarantined
    ]  # fmt: skip
    return rejected + validate_records(loaded.dataset)


def summary(findings: list[Finding]) -> dict:
    severities = Counter(finding.severity for finding in findings)
    return {
        "by_severity": {
            name: severities[name] for name in ("BLOCKING", "WARNING", "INFORMATIONAL")
        },
        "by_type": dict(sorted(Counter(finding.type for finding in findings).items())),
        "about_superseded_text": sum(finding.superseded for finding in findings),
    }


def as_json(loaded: "LoadedDataset", findings: list[Finding]) -> str:
    body = {
        "dataset_version": loaded.dataset.version,
        "content_sha256": loaded.content_sha256,
        "summary": summary(findings),
        "findings": [finding.model_dump(mode="json") for finding in findings],
    }
    return json.dumps(body, ensure_ascii=False, indent=2) + "\n"


def as_markdown(loaded: "LoadedDataset", findings: list[Finding]) -> str:
    totals = summary(findings)["by_severity"]
    lines = [
        f"# Validation report for dataset {loaded.dataset.version}",
        "",
        "Written by `scripts/zoning_db.py validate`. Do not edit it by hand.",
        "",
        "| Severity | Findings |",
        "|---|---|",
        *(f"| {name.capitalize()} | {count} |" for name, count in totals.items()),
    ]
    for severity in totals:
        chosen = [finding for finding in findings if finding.severity == severity]
        lines += ["", f"## {severity.capitalize()}"]
        if not chosen:
            lines += ["", "None."]
        for finding in chosen:
            pages = ", ".join(
                f"{ref.regulation} page {ref.printed_page} (PDF {ref.pdf_page}, "
                f"`{ref.document_id}`)"
                for ref in dict.fromkeys(finding.sources)
            )
            lines += ["", f"### `{finding.id}`", "", finding.explanation, ""]
            if finding.original_values:
                lines.append(f"- Printed: {' · '.join(finding.original_values)}")
            if finding.measurement:
                item = finding.measurement
                lines.append(
                    f"- Converted: {item.converted}, a difference of {item.absolute_difference} "
                    f"({item.relative_difference_percent}%, limit {plain(item.tolerance_percent)}%)"
                )
            if pages:
                lines.append(f"- Source: {pages}")
            lines += [
                f"- Found by: {finding.detection.replace('_', ' ').lower()}",
                f"- Next step: {finding.recommended_action}",
            ]
    return "\n".join(lines) + "\n"
