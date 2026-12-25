"""Deterministic zoning lookup over one immutable dataset.

The evaluator is a pure function of the request and the dataset. It never infers a missing
row, picks the closest plot size or decides what a plot is designated for.
"""

from collections.abc import Iterable
from decimal import Decimal, localcontext

from app.domains.karachi_property.schemas import (
    CalculationStep,
    ContactView,
    Flag,
    LookupRequest,
    LookupResponse,
    MissingInput,
    NormalizedInputs,
    NoticeView,
    Outcome,
    RoadView,
    RuleView,
)
from app.domains.karachi_property.zoning.citations import road_view, rule_view
from app.domains.karachi_property.zoning.measure import (
    M_PER_FT,
    SQ_FT_PER_SQ_YD,
    SQ_M_PER_SQ_YD,
    plain,
)
from app.domains.karachi_property.zoning.records import Dataset, Road, Rule
from app.domains.karachi_property.zoning.roads import match_road

FOUR_PLACES = Decimal("0.0001")

EDUCATION_OR_HEALTH = {
    "primary_school",
    "secondary_school",
    "college",
    "university",
    "clinic",
    "hospital",
}
CLASS_LABELS = {
    "residential_house": "a house plot",
    "commercial": "a commercial plot",
    "flat_site": "a flat site",
    "amenity": "an amenity plot",
    "industrial": "an industrial plot",
    "residential_cum_commercial": "a residential-cum-commercial plot",
}
USE_LABELS = {
    "residential": "houses",
    "flats": "flats",
    "commercial": "shops or offices",
    "industrial": "industrial use",
    "petrol_or_cng": "a petrol pump or CNG station",
    "primary_school": "a primary school",
    "secondary_school": "a secondary school",
    "college": "a college",
    "university": "a university",
    "clinic": "a clinic",
    "hospital": "a hospital",
    "other": "another use",
}
UNIT_LABELS = {"sq_yd": "sq yd", "sq_ft": "sq ft", "sq_m": "sq m", "ft": "ft", "m": "m"}
QUESTIONS = {
    "authority": "Which authority controls the plot? Your allotment letter or lease names it.",
    "special_area": "Is the plot in an area with its own rules, such as an Old City quarter?",
    "old_city_zone": "Which Old City zone lists the plot's quarter?",
    "classification": "What type of plot do the property papers say it is?",
    "residential_category": "Do the papers call it a category G or category H residential plot?",
    "proposed_use": "What do you want to use the plot for?",
    "plot_area": "What plot size do the property papers give?",
    "road_name": "Which road does the plot face?",
    "road_choice": "Which of the listed roads below is yours, or is it none of them?",
    "road_width": "How wide is the road in front of the plot?",
    "rear_boundary": "What is behind the plot?",
    "rear_street_width": "How wide is the street behind the plot?",
    "side_street_width": "If it is a corner plot, how wide is the road at the side?",
    "reserved_purpose": "What purpose is the amenity plot reserved for in its allotment papers?",
}
CONDITION_FIELDS = {
    "plot_area_sq_yd": "plot_area",
    "rear_street_width_ft": "rear_street_width",
    "side_street_width_ft": "side_street_width",
}
RULE_FLAGS = (
    Flag.AS_PRINTED,
    Flag.CURRENT_STATUS_UNCONFIRMED,
    Flag.AMENDMENT_INFORMATION_MISSING,
    Flag.AUTHORITY_CONFIRMATION_REQUIRED,
)


def _to_feet(value: Decimal, unit: str) -> Decimal:
    if unit == "ft":
        return value
    with localcontext() as context:
        context.prec = 50
        return value / M_PER_FT


# Old City clauses that point wide-road plots to the general tables: rule and printed width.
WIDE_ROAD = {
    "residential_house": ("kbtpr-25-9.6.6", "30 ft", _to_feet(Decimal(30), "ft")),
    "residential_cum_commercial": ("kbtpr-25-9.6.7", "10 m", _to_feet(Decimal(10), "m")),
    "commercial": ("kbtpr-25-9.6.7", "10 m", _to_feet(Decimal(10), "m")),
}


def evaluate(request: LookupRequest, dataset: Dataset) -> LookupResponse:
    return _Lookup(request, dataset).run()


class _Lookup:
    """Collects the parts of one answer, then builds the response."""

    def __init__(self, request: LookupRequest, dataset: Dataset):
        self.request = request
        self.dataset = dataset
        self.normalized = NormalizedInputs()
        self.explanation: list[str] = []
        self.rules: list[RuleView] = []
        self.roads: list[RoadView] = []
        self.steps: list[CalculationStep] = []
        self.missing: list[str] = []
        self.limitations: list[str] = []
        self.confirm: list[str] = []
        self.contacts = ["sbca"]
        self.manual_review = False
        self.uses_classification = False
        self.area = self._area()
        self.width = self._width()
        self.answers = self._answers()

    # ---- inputs and exact arithmetic ----------------------------------------------

    def _area(self) -> Decimal | None:
        value, unit = self.request.plot_area, self.request.plot_area_unit
        if value is None or self.request.investigation == "road":
            return None
        if unit == "sq_yd":
            self.normalized.plot_area_sq_yd = Decimal(plain(value))
            return value
        with localcontext() as context:
            context.prec = 50
            divisor = SQ_FT_PER_SQ_YD if unit == "sq_ft" else SQ_M_PER_SQ_YD
            area = value / divisor
            shown = area.quantize(FOUR_PLACES)
            rounded = shown != area
        self.normalized.plot_area_sq_yd = Decimal(plain(shown))
        self.normalized.plot_area_rounded = rounded
        self.steps.append(
            CalculationStep(
                kind="CONVERSION",
                description=f"{plain(value)} {UNIT_LABELS[unit]} ÷ {plain(divisor)}",
                result=f"{plain(shown)} sq yd{' (rounded for display)' if rounded else ''}",
            )
        )
        return area

    def _width(self) -> Decimal | None:
        value = self.request.road_width
        used = self.request.investigation == "change_of_use" or (
            self.request.investigation == "building_limits"
            and self.request.special_area == "old_city"
        )
        if value is None or not used:
            return None
        width = _to_feet(value, self.request.road_width_unit)
        if self.request.road_width_unit == "ft":
            self.normalized.road_width_ft = Decimal(plain(value))
            return value
        shown = width.quantize(FOUR_PLACES)
        rounded = shown != width
        self.normalized.road_width_ft = Decimal(plain(shown))
        self.normalized.road_width_rounded = rounded
        self.steps.append(
            CalculationStep(
                kind="CONVERSION",
                description=f"{plain(value)} m ÷ {plain(M_PER_FT)}",
                result=f"{plain(shown)} ft{' (rounded for display)' if rounded else ''}",
            )
        )
        return width

    def _answers(self) -> dict[str, Decimal | str | None]:
        """What the printed conditions are checked against. None means unknown."""
        request, answers = self.request, {"plot_area_sq_yd": self.area}
        for name in ("special_area", "rear_boundary"):
            value = getattr(request, name)
            answers[name] = None if value == "unknown" else value
        for name in ("rear_street_width", "side_street_width"):
            value = getattr(request, name)
            if request.investigation != "building_limits" or value is None:
                answers[f"{name}_ft"] = None
                continue
            feet = answers[f"{name}_ft"] = _to_feet(value, request.road_width_unit)
            setattr(self.normalized, f"{name}_ft", Decimal(plain(feet.quantize(FOUR_PLACES))))
        return answers

    @property
    def area_text(self) -> str:
        return f"{plain(self.normalized.plot_area_sq_yd)} sq yd"

    # ---- helpers ------------------------------------------------------------------

    def rule(self, rule_id: str) -> Rule:
        rule = self.dataset.rule(rule_id)
        if rule is None:
            raise LookupError(f"Dataset has no rule {rule_id}")
        return rule

    def show(self, rule: Rule, role: str = "APPLIES") -> None:
        if all(view.id != rule.id for view in self.rules):
            self.rules.append(rule_view(self.dataset, rule, role, self.answers))
        if rule.verification_status == "REQUIRES_REVIEW":
            self.manual_review = True

    def range_step(self, rule: Rule) -> None:
        low, high = rule.min_area_sq_yd, rule.max_area_sq_yd
        parts = []
        if low is not None:
            parts.append(f"{'at least' if rule.min_inclusive else 'more than'} {plain(low)}")
        if high is not None:
            parts.append(f"{'at most' if rule.max_inclusive else 'less than'} {plain(high)}")
        self.steps.append(
            CalculationStep(
                kind="RANGE_CHECK",
                description=f"Is {self.area_text} {' and '.join(parts)} sq yd? "
                f"({rule.regulation}, “{rule.printed_area or rule.title}”)",
                result="Yes",
            )
        )

    def answer(self, outcome: Outcome, headline: str, next_action: str) -> LookupResponse:
        shown = bool(self.rules or self.roads)
        flags = list(RULE_FLAGS) if shown else [Flag.AUTHORITY_CONFIRMATION_REQUIRED]
        if self.uses_classification:
            flags.append(Flag.USER_DECLARED_CLASSIFICATION)
        if self.manual_review or outcome is Outcome.SOURCE_CONFLICT:
            flags.append(Flag.MANUAL_REVIEW_REQUIRED)
        cited = dict.fromkeys(
            self.dataset.document(view.citation.source_id).instrument_version_id
            for view in sorted(self.rules, key=lambda view: view.role == "RELATED")
        ) or dict.fromkeys(
            self.dataset.document(view.citation.source_id).instrument_version_id
            for view in self.roads
        )
        versions = [self.dataset.instrument_version(item) for item in cited]
        self.limitations.extend(version.status_note for version in versions)
        if self.uses_classification:
            self.confirm.append(
                "The plot type is the one you entered. Check it against the lease or allotment."
            )
        if shown:
            self.confirm.append(
                "Ask whether each rule shown is still in force and applies to this plot."
            )
        investigation = self.request.investigation
        return LookupResponse(
            outcome=outcome,
            headline=headline,
            explanation=self.explanation,
            flags=flags,
            original_inputs=self.request,
            normalized_inputs=self.normalized,
            matching_rules=self.rules,
            roads=self.roads,
            calculation_steps=self.steps,
            missing_information=[
                MissingInput(field=name, question=QUESTIONS[name]) for name in self.missing
            ],
            optional_information=self._optional(),
            source_limitations=self.limitations,
            confirm_with_authority=self.confirm,
            unresolved_notices=[
                NoticeView(**notice.model_dump(exclude={"id", "investigations"}))
                for notice in self.dataset.notices
                if investigation in notice.investigations
                and outcome not in (Outcome.OUTSIDE_JURISDICTION, Outcome.OUTSIDE_COVERAGE)
            ],
            contacts=[
                ContactView(name=item.name, contact=item.contact, website=item.website)
                for item in map(self.dataset.authority, self.contacts)
                if item is not None
            ],
            next_action=next_action,
            date_checked=self.dataset.date_checked,
            document_version="; ".join(
                version.label for version in versions or self.dataset.instrument_versions[:1]
            ),
            dataset_version=self.dataset.version,
        )

    def _optional(self) -> list[MissingInput]:
        """Answers that would settle a printed condition on a rule in use."""
        wanted = dict.fromkeys(
            CONDITION_FIELDS.get(name, name)
            for view in self.rules
            if view.role != "RELATED"
            for note in (*view.conditions, *view.exceptions)
            for name in note.missing
        )
        return [
            MissingInput(field=name, question=QUESTIONS[name])
            for name in wanted
            if name not in self.missing
        ]

    def _explain_conditions(self) -> None:
        """Say which printed conditions the answers meet, because they can change the row."""
        for view in self.rules:
            if view.role == "RELATED":
                continue
            for note in (*view.conditions, *view.exceptions):
                if note.status == "SATISFIED":
                    line = f"Your answers meet this printed condition ({note.regulation}): "
                    if line + note.text not in self.explanation:
                        self.explanation.append(line + note.text)

    def need(self, *names: str, headline: str | None = None) -> LookupResponse:
        self.missing.extend(name for name in names if name not in self.missing)
        for view in self.rules:
            if view.role == "APPLIES":
                view.role = "CONDITIONAL"
        if self.rules:
            self.explanation.append(
                "The rules below are shown for reference. They may not fit until the missing "
                "information is known."
            )
        return self.answer(
            Outcome.MORE_INFORMATION_REQUIRED,
            headline or "More information is needed before a printed rule can be matched.",
            "Find the missing details in your property papers, then run the check again.",
        )

    # ---- routing ------------------------------------------------------------------

    def run(self) -> LookupResponse:
        request = self.request
        if request.authority == "unknown":
            return self.need(
                "authority", headline="First find out which authority controls the plot."
            )
        authority = self.dataset.authority(request.authority)
        if authority.lookup_status != "COVERED":
            return self._not_sbca(authority)
        return {
            "building_limits": self._building_limits,
            "height": self._height,
            "change_of_use": self._change_of_use,
            "road": self._road_only,
        }[request.investigation]()

    def _not_sbca(self, authority) -> LookupResponse:
        self.contacts = [authority.id]
        self.explanation.append(authority.notice)
        if authority.basis_rule_id:
            self.show(self.rule(authority.basis_rule_id), "RELATED")
        outcome = Outcome(authority.lookup_status)
        return self.answer(
            outcome,
            f"SBCA's printed rules are not used for {authority.short_name} plots."
            if outcome is Outcome.OUTSIDE_JURISDICTION
            else f"This tool has no verified rules for {authority.short_name} plots.",
            f"{authority.contact}. Ask for the building rules that apply to your plot in writing.",
        )

    # ---- building limits and height -------------------------------------------------

    def _missing_basics(self) -> list[str]:
        names = ["classification"] if self.request.classification == "unknown" else []
        names += ["plot_area"] if self.area is None else []
        names += ["special_area"] if self.request.special_area == "unknown" else []
        return names

    def _table(self, category: str, area: str | None = None) -> list[Rule]:
        """Rows in use for the declared plot type. Special areas have their own rows."""
        wanted = (category, "source_gap") if category == "bulk_standard" else (category,)
        return [
            rule
            for rule in self.dataset.live_rules
            if rule.category in wanted
            and rule.special_area == area
            and rule.plot_classification == self.request.classification
        ]

    def _building_limits(self) -> LookupResponse:
        request = self.request
        special = {
            "old_city": self._old_city,
            "clifton_high_density": self._clifton,
            "other_high_density": self._other_high_density,
        }.get(request.special_area)
        if special:
            return special()
        if request.classification == "unknown" or self.area is None:
            return self.need(*self._missing_basics())
        self.uses_classification = True
        self._no_buildable_area()
        label = CLASS_LABELS[request.classification]
        table = self._table("bulk_standard")
        if not table:
            self.explanation.append(
                f"The verified general tables have no row for {label}. The Old City areas do."
            )
            if request.special_area == "unknown":
                return self.need("special_area")
            return self.answer(
                Outcome.NO_MATCHING_RULE,
                f"No verified table covers {label} here.",
                "Ask SBCA which table applies to this plot type.",
            )
        if request.special_area == "katchi_abadi" and request.classification == "residential_house":
            self._katchi_abadi_house()
        elif request.classification == "residential_house":
            for rule in self._candidates("height"):
                self.show(rule, "RELATED")
        return self._from_table(table, f"{label} of {self.area_text}")

    def _no_buildable_area(self) -> None:
        self.limitations.append(
            "The tool does not work out a buildable area. Regulation 2-55 leaves some covered "
            "spaces out of floor area, and allotment conditions can change the ratio."
        )

    def _katchi_abadi_house(self) -> Rule:
        rule = self.rule("kbtpr-2023-25-2.2.5")
        self.show(rule)
        self.explanation.append(
            f"{rule.plain_explanation} It is narrower than the general text on second floors and "
            "height, so ask SBCA how they fit together."
        )
        return rule

    def _outside_special(self, rule_id: str, headline: str, reason: str) -> LookupResponse:
        rule = self.rule(rule_id)
        self.show(rule, "RELATED")
        self.explanation.append(reason)
        return self.answer(
            Outcome.OUTSIDE_COVERAGE,
            headline,
            f"Open regulation {rule.regulation} in the official copy, then ask SBCA which part "
            "applies to your plot.",
        )

    def _other_high_density(self) -> LookupResponse:
        return self._outside_special(
            "kbtpr-2023-25-16",
            "Other High Density Zones are not covered.",
            self.rule("kbtpr-2023-25-16").plain_explanation,
        )

    def _old_city(self) -> LookupResponse:
        """The ratio comes from the zone. Open space and footprint come from the size row."""
        request = self.request
        label = CLASS_LABELS.get(request.classification)
        if request.classification in ("flat_site", "amenity"):
            self.uses_classification = True
            return self._outside_special(
                "kbtpr-25-9",
                f"The Old City rules print no table for {label}.",
                "Regulation 25-9 prints ratios for residential, industrial, "
                "residential-cum-commercial and commercial uses only. No figure from the general "
                "tables is shown.",
            )
        names = self._missing_basics()
        zone = request.old_city_zone
        if zone == "unknown":
            names.append("old_city_zone")
            self.explanation.append(
                "The ratio depends on the zone. Some quarters are split between two zones, so ask "
                "SBCA if you are not sure."
            )
        if names:
            return self.need(*names)
        self.uses_classification = True
        self._no_buildable_area()
        self.confirm.append(f"Ask whether the plot is inside Old City zone {zone}.")
        ratios = [r for r in self._table("zone_ratio", "old_city") if r.old_city_zone == zone]
        if not ratios:
            quarters = next(
                r for r in self.dataset.live_rules if r.old_city_zone == zone and not r.far_value
            )
            self.show(quarters, "RELATED")
            self.explanation.append(f"The zone {zone} clause prints no ratio for {label}.")
            return self.answer(
                Outcome.NO_MATCHING_RULE,
                f"No printed ratio covers {label} in zone {zone}.",
                "Ask SBCA which rule applies to this plot.",
            )
        ratio = ratios[0]
        self.show(ratio)
        table = self._table("bulk_standard", "old_city")
        subject = f"{label} of {self.area_text} in Old City zone {zone}"
        if not table:
            self.explanation.append(ratio.plain_explanation)
            self.limitations.append(
                "The Old City rules print no open space or footprint table for this plot type."
            )
            return self.answer(
                Outcome.RULE_FOUND,
                f"A printed ratio was found for {subject}.",
                "Ask SBCA which open space and footprint rules apply.",
            )
        row = next((rule for rule in table if rule.covers(self.area)), None)
        if row is None:
            self.explanation.append(ratio.plain_explanation)
            self._show_neighbours(table)
            return self._gap(subject)
        self.range_step(row)
        self.show(row)
        clause_id, printed, limit = WIDE_ROAD[request.classification]
        if self.width is None:
            return self.need(
                "road_width",
                headline="The open space rules depend on the width of the road in front.",
            )
        wide = self.width > limit
        self.steps.append(
            CalculationStep(
                kind="ROAD_WIDTH_CHECK",
                description=f"Is {plain(self.normalized.road_width_ft)} ft more than {printed}?",
                result="Yes" if wide else "No",
            )
        )
        self.explanation += [ratio.plain_explanation, row.plain_explanation]
        self._explain_printed_terms([ratio, row])
        self._explain_conditions()
        if not wide:
            return self.answer(
                Outcome.RULE_FOUND,
                f"Printed rules were found for {subject}.",
                "Read the conditions on the cited pages, then ask SBCA to confirm the rules.",
            )
        clause = self.rule(clause_id)
        self.show(clause, "CONFLICTING")
        self._role(row, "CONFLICTING")
        self.explanation += [
            clause.plain_explanation,
            "The zone ratio does not depend on this. The tool does not choose an open space or "
            "footprint rule.",
        ]
        return self.answer(
            Outcome.SOURCE_CONFLICT,
            f"Two printed texts set the open space for {subject}.",
            "Show SBCA both cited pages and ask which open space and footprint rule applies.",
        )

    def _role(self, rule: Rule, role: str) -> None:
        for view in self.rules:
            if view.id == rule.id:
                view.role = role

    def _clifton(self) -> LookupResponse:
        request = self.request
        names = self._missing_basics()
        if names:
            return self.need(*names)
        self.uses_classification = True
        self._no_buildable_area()
        label = CLASS_LABELS[request.classification]
        self.confirm.append("Ask whether the plot is inside the Clifton High Density Zone.")
        table = self._table("bulk_standard", "clifton_high_density")
        row = next((rule for rule in table if rule.covers(self.area)), None)
        if row is None:
            kinds = self.rule("kbtpr-25-14.7.7")
            self.show(table[0] if table else kinds, "RELATED")
            self.explanation.append(
                "Regulation 25-14.7.1 sets a minimum plot area of 1000 sq yd for this zone."
                if table
                else kinds.plain_explanation
            )
            return self.answer(
                Outcome.NO_MATCHING_RULE,
                f"The zone's rules do not cover {label} of {self.area_text}.",
                "Ask SBCA which rules apply to this plot.",
            )
        if request.classification == "flat_site":
            for general in self._table("bulk_standard"):
                if general.covers(self.area):
                    self.show(general, "RELATED")
                    self.explanation.append(
                        "Table 25-4 is shown for its open space only. Its ratio and footprint do "
                        "not apply in this zone."
                    )
        return self._from_table(table, f"{label} of {self.area_text} in the zone")

    def _height(self) -> LookupResponse:
        request = self.request
        if request.classification not in ("residential_house", "unknown"):
            self.uses_classification = True
            self.explanation.append(
                "The height check covers house plots only. For other plots the printed limits are "
                "in the floors and floor area ratio columns of the building limits tables."
            )
            return self.answer(
                Outcome.OUTSIDE_COVERAGE,
                "The verified height rule is for house plots only.",
                "Run the building limits check for this plot type.",
            )
        area_rule = {
            "old_city": "kbtpr-25-9",
            "clifton_high_density": "kbtpr-25-14",
            "other_high_density": "kbtpr-2023-25-16",
        }.get(request.special_area)
        if area_rule:
            return self._outside_special(
                area_rule,
                "No verified house height was found for this area.",
                "The general house height rule is not used here, because this area has its own "
                "regulation. No figure is shown.",
            )
        if request.classification == "unknown" or (
            self.area is None and request.special_area != "katchi_abadi"
        ):
            return self.need(*self._missing_basics())
        self.uses_classification = True
        if request.special_area == "katchi_abadi":
            rule = self._katchi_abadi_house()
            self._explain_printed_terms([rule])
            return self.answer(
                Outcome.RULE_FOUND,
                "A printed height rule was found for houses in Katchi Abadis.",
                "Ask SBCA to confirm the rule, and that the area is a notified Katchi Abadi.",
            )
        return self._from_table(self._table("height"), f"a house plot of {self.area_text}")

    def _candidates(self, category: str) -> list[Rule]:
        rules = [
            rule
            for rule in self.dataset.live_rules
            if rule.category == category and rule.special_area is None and rule.covers(self.area)
        ]
        return [rule for rule in rules if self._category_fits(rule)]

    def _category_fits(self, rule: Rule) -> bool:
        return rule.residential_category in (None, self.request.residential_category)

    def _from_table(self, table: list[Rule], subject: str) -> LookupResponse:
        """Match one table. `table` holds every row, including recorded gaps."""
        inside = [rule for rule in table if rule.covers(self.area)]
        found = [rule for rule in inside if self._category_fits(rule)]
        gap = next((rule for rule in found if rule.category == "source_gap"), None)
        if gap:
            self.show(gap)
            self.explanation.append(gap.plain_explanation)
            return self._gap(subject)
        if not found:
            self._show_neighbours(table)
            return self._gap(subject)
        for rule in found:
            self.range_step(rule)
        conflicts = [
            (rule, conflict)
            for rule in found
            for conflict in rule.known_conflicts
            if conflict.affects(self.area)
        ]
        if conflicts:
            return self._conflict(conflicts, found, subject)
        role = "ALTERNATIVE" if len(found) > 1 else "APPLIES"
        for rule in found:
            self.show(rule, role)
        self.rules.sort(key=lambda view: view.role == "RELATED")
        unasked = []
        if self.request.residential_category == "unknown" and len(inside) > len(found):
            unasked.append("residential_category")
        if self.request.special_area == "unknown":
            unasked.append("special_area")
        if unasked:
            return self.need(*unasked)
        self.explanation.extend(rule.plain_explanation for rule in found)
        self._explain_printed_terms(found)
        self._explain_conditions()
        if len(found) > 1:
            self.explanation.append(
                "The document prints both rules for this size and does not say here which one wins."
            )
            return self.answer(
                Outcome.MULTIPLE_RULES_FOUND,
                f"{len(found)} printed rules fit {subject}.",
                "Show both rules to SBCA and ask which one applies to your plot.",
            )
        return self.answer(
            Outcome.RULE_FOUND,
            f"A printed rule was found for {subject}.",
            "Read the conditions on the cited page, then ask SBCA to confirm the rule.",
        )

    def _explain_printed_terms(self, rules: Iterable[Rule]) -> None:
        for rule in rules:
            floors = next(
                (
                    v
                    for view in self.rules
                    if view.id == rule.id
                    for v in view.values
                    if v.key == "floors"
                ),
                None,
            )
            if floors:
                self.explanation.append(
                    f"{floors.printed} is {floors.note[0].lower()}{floors.note[1:]}"
                )
            elif rule.regulation == "25-3.1":
                self.explanation.append(
                    "The table prints no maximum number of floors for this size. That is a blank, "
                    "not permission for unlimited floors."
                )
        for ratio in dict.fromkeys(rule.far_printed for rule in rules if rule.far_printed):
            self.explanation.append(
                f"A floor area ratio of {ratio} means total floor area up to "
                f"{plain(Decimal(ratio.split(':')[1]))} times the plot area. "
                "Regulation 2-56 defines it."
            )

    def _show_neighbours(self, table: list[Rule]) -> None:
        rows = [
            rule for rule in table if rule.category != "source_gap" and self._category_fits(rule)
        ]
        below = [r for r in rows if r.max_area_sq_yd is not None and r.max_area_sq_yd <= self.area]
        above = [r for r in rows if r.min_area_sq_yd is not None and r.min_area_sq_yd >= self.area]
        near = []
        if below:
            near.append(max(below, key=lambda rule: rule.max_area_sq_yd))
        if above:
            near.append(min(above, key=lambda rule: rule.min_area_sq_yd))
        for rule in near:
            self.show(rule, "RELATED")
        names = " and ".join(f"“{rule.printed_area}”" for rule in near)
        self.explanation.append(
            f"The size falls between the printed rows {names}. The document does not say which "
            "row to use, so neither is applied."
        )
        if self.request.plot_area_unit != "sq_yd":
            self.explanation.append(
                "If your papers also give the size in square yards, enter that figure. Converting "
                "a rounded figure can land between two rows."
            )

    def _gap(self, subject: str) -> LookupResponse:
        if self.request.special_area == "unknown":
            self.missing.append("special_area")
        self.rules.sort(key=lambda view: view.role == "RELATED")
        self.explanation.append("No figure is estimated from the rows above or below.")
        return self.answer(
            Outcome.SOURCE_GAP,
            f"The official copy prints no row for {subject}.",
            "Ask SBCA for the complete table, and for the notification that sets this row.",
        )

    def _conflict(self, conflicts, found, subject) -> LookupResponse:
        for rule, conflict in conflicts:
            self.show(rule, "CONFLICTING")
            other = conflict.other_rule_id and self.rule(conflict.other_rule_id)
            if other:
                self.show(other, "CONFLICTING")
            self.explanation.append(conflict.explanation)
        for rule in found:
            self.show(rule, "ALTERNATIVE")
        self.rules.sort(key=lambda view: view.role == "RELATED")
        if self.request.special_area == "unknown":
            self.missing.append("special_area")
        self.explanation.append("Both values are shown as printed. The tool does not choose one.")
        return self.answer(
            Outcome.SOURCE_CONFLICT,
            f"The official copy contradicts itself for {subject}.",
            "Show SBCA the cited page and ask which printed value is correct.",
        )

    # ---- change of use --------------------------------------------------------------

    def _change_of_use(self) -> LookupResponse:
        request = self.request
        self.contacts = ["smpa", "sbca"]
        if request.classification == "unknown" or request.proposed_use == "unknown":
            names = [
                n for n in ("classification", "proposed_use") if getattr(request, n) == "unknown"
            ]
            return self.need(*names)
        self.uses_classification = True
        if request.special_area == "clifton_high_density":
            self.show(self.rule("kbtpr-25-14"), "RELATED")
            self.limitations.append(
                "Regulation 25-14.2 has its own change of use text for this zone. "
                "It is not used here."
            )
        return {
            "amenity": self._from_amenity,
            "residential_house": self._from_house,
            "industrial": self._from_industrial,
        }.get(request.classification, self._no_change_rule)()

    def _no_change_rule(self) -> LookupResponse:
        label = CLASS_LABELS[self.request.classification]
        use = USE_LABELS[self.request.proposed_use]
        self.explanation.append(
            f"The verified clauses do not cover changing {label} to {use}. This does not "
            "mean the change is allowed or refused."
        )
        return self.answer(
            Outcome.NO_MATCHING_RULE,
            "No verified change of use clause matches these answers.",
            "Ask the Sindh Master Plan Authority which rule covers this change.",
        )

    def _from_amenity(self) -> LookupResponse:
        rule = self.rule("kbtpr-18-4.1.1")
        self.show(rule)
        self.explanation.append(rule.plain_explanation)
        if self.request.proposed_use in EDUCATION_OR_HEALTH | {"other"}:
            return self.need(
                "reserved_purpose",
                headline="The answer depends on the purpose the amenity plot is reserved for.",
            )
        return self.answer(
            Outcome.RULE_FOUND,
            f"The printed rule does not allow an amenity plot to be used for "
            f"{USE_LABELS[self.request.proposed_use]}.",
            "Check the plot type in the approved layout plan with the Sindh Master Plan Authority.",
        )

    def _from_industrial(self) -> LookupResponse:
        rule = self.rule("kbtpr-18-4.3.1")
        if self.request.proposed_use not in rule.proposed_uses:
            return self._no_change_rule()
        self.show(rule)
        self.explanation.append(rule.plain_explanation)
        self.explanation.append(rule.exceptions[0].text)
        self.confirm.append(
            "Ask whether the plot is inside a planned or notified industrial zone, and what "
            "surrounds it."
        )
        return self.answer(
            Outcome.RULE_FOUND,
            "A printed rule covers some industrial plots, with conditions.",
            "Ask the Sindh Master Plan Authority whether the plot meets the printed conditions.",
        )

    def _from_house(self) -> LookupResponse:
        use = self.request.proposed_use
        if use == "residential":
            self.explanation.append("A house plot used for houses is not a change of use.")
            return self.answer(
                Outcome.NO_MATCHING_RULE,
                "These answers do not describe a change of use.",
                "To see the printed building rules, run the building limits check.",
            )
        if use in EDUCATION_OR_HEALTH:
            return self._house_to_education_or_health()
        approval = self.rule("kbtpr-18-4.2.1")
        self.show(approval)
        self.explanation.append(approval.plain_explanation)
        self.limitations.append(
            "The clause names SBCA's Master Plan Department. That work is now reported to sit with "
            "the Sindh Master Plan Authority."
        )
        road, waiting = self._find_road()
        if waiting:
            return waiting
        if road:
            self._explain_road(road)
            return self.answer(
                Outcome.RULE_FOUND,
                "The road is on the printed list, and the plot still needs its own approval.",
                "Check that the plot is inside the printed limits, then ask the Sindh Master Plan "
                "Authority about approval for this plot.",
            )
        if self.width is None:
            return self.need("road_width")
        wide = self.rule("kbtpr-18-4.7")
        limit = wide.min_road_width_ft
        meets = self.width >= limit
        self._width_step(limit, meets)
        rule = wide if meets else self.rule("kbtpr-18-4.8")
        self.show(rule)
        self.explanation.append(rule.plain_explanation)
        return self.answer(
            Outcome.RULE_FOUND,
            "The road is not on the printed list. A separate rule covers roads this wide."
            if meets
            else "The road is not on the printed list, and the printed rule is against the change.",
            "Ask the Sindh Master Plan Authority for the current list of declared roads.",
        )

    def _width_step(self, limit: Decimal, meets: bool) -> None:
        self.steps.append(
            CalculationStep(
                kind="ROAD_WIDTH_CHECK",
                description=f"Is {plain(self.normalized.road_width_ft)} ft at least "
                f"{plain(limit)} ft?",
                result="Yes" if meets else "No",
            )
        )

    def _house_to_education_or_health(self) -> LookupResponse:
        use = USE_LABELS[self.request.proposed_use]
        clause = self.rule("kbtpr-18-4.2.2")
        self.show(clause)
        self.explanation.append(clause.plain_explanation)
        if self.area is None:
            return self.need("plot_area", *(["road_width"] if self.width is None else []))
        table = [r for r in self.dataset.live_rules if r.category == "education_health_standard"]
        row = next((rule for rule in table if rule.covers(self.area)), None)
        if row is None:
            self._show_neighbours(table)
            return self._gap(f"a house plot of {self.area_text} used for {use}")
        self.range_step(row)
        if self.request.proposed_use not in row.proposed_uses:
            self.show(row, "RELATED")
            self.explanation.append(
                f"For {self.area_text} the table lists {row.title.split(' on a ')[0]}, not {use}."
            )
            return self.answer(
                Outcome.NO_MATCHING_RULE,
                f"The printed table does not list {use} for this plot size.",
                "Ask the Sindh Master Plan Authority whether this use can be considered here.",
            )
        conflicts = [(row, c) for c in row.known_conflicts if c.affects(self.area)]
        if conflicts:
            return self._conflict(
                conflicts, [row], f"a house plot of {self.area_text} used for {use}"
            )
        self.show(row)
        self.explanation.append(row.plain_explanation)
        if self.width is None:
            return self.need("road_width")
        meets = self.width >= row.min_road_width_ft
        self._width_step(row.min_road_width_ft, meets)
        if self.request.special_area != "none":
            self.limitations.append(
                "Old City and Clifton High Density plots have their own building tables. Ask "
                "whether this table applies there."
            )
        return self.answer(
            Outcome.RULE_FOUND,
            f"The printed table lists {use} for this plot size, and approval is still needed."
            if meets
            else "The road is narrower than the printed minimum for this use.",
            "Ask the Sindh Master Plan Authority about approval and the public objection process.",
        )

    # ---- roads ----------------------------------------------------------------------

    def _find_road(self) -> tuple[Road | None, LookupResponse | None]:
        """Return the listed road, or a response asking for more, or neither if not listed."""
        request = self.request
        chosen = request.road_id
        if chosen and chosen != "none":
            road = next((road for road in self.dataset.roads if road.id == chosen), None)
            if road is None:
                return None, self.need(
                    "road_name", headline="That road is not in the printed list."
                )
            self._use_road(road, "CHOSEN")
            return road, None
        if not request.road_name:
            return (None, None) if chosen else (None, self.need("road_name"))
        if chosen != "none":
            match = match_road(request.road_name, self.dataset.roads)
            if match.exact:
                self._use_road(match.exact, "EXACT")
                return match.exact, None
            if match.candidates:
                self.roads = [
                    road_view(self.dataset, road, "CANDIDATE") for road in match.candidates
                ]
                self.explanation.append(
                    f"“{request.road_name}” could mean more than one road, or only part of a "
                    "listed name matches. The tool does not guess."
                )
                return None, self.need("road_choice", headline="Choose the road you mean.")
        self.show(self.rule("kbtpr-18-13.1"), "RELATED")
        self.explanation.append(
            f"The road name you gave does not match any of the {len(self.dataset.roads)} roads "
            "printed in regulation 18-13.1. A road declared later would not appear in this copy."
        )
        return None, None

    def _use_road(self, road: Road, match: str) -> None:
        self.roads = [road_view(self.dataset, road, match)]
        self.normalized.road_id = road.id
        self.normalized.road_name = road.printed_name
        self.manual_review = self.manual_review or road.verification_status == "REQUIRES_REVIEW"

    def _explain_road(self, road: Road) -> None:
        listing = self.rule(road.rule_id)
        self.show(listing)
        self.explanation.append(
            f"{road.printed_name} is number {road.road_number} on the printed list of roads "
            "declared open for change of land use. Being on the list does not approve any plot."
        )
        if road.printed_limits:
            self.explanation.append(f"The printed limits are: {road.printed_limits}.")
            self.confirm.append(
                "Ask whether the plot is inside the printed limits of the listed road."
            )
        else:
            self.explanation.append("The list prints no start or end point for this road.")
            self.confirm.append("Ask which part of the road the listing covers.")
        if road.floors_note:
            self.explanation.append(f"The entry adds: {road.floors_note}")
        if road.note and road.printed_limits:
            self.explanation.append(road.note)

    def _road_only(self) -> LookupResponse:
        self.contacts = ["smpa", "sbca"]
        road, waiting = self._find_road()
        if waiting:
            return waiting
        if road is None:
            return self.answer(
                Outcome.NO_MATCHING_RULE,
                "This road is not on the printed list.",
                "Ask the Sindh Master Plan Authority for the current list of declared roads.",
            )
        self._explain_road(road)
        return self.answer(
            Outcome.RULE_FOUND,
            f"{road.printed_name} is on the printed list of declared roads.",
            "Check that your plot is inside the printed limits, then ask the Sindh Master Plan "
            "Authority about approval for the plot.",
        )
