"""Follow references from the provisions that were found, one or two steps and never in a circle.

A reference is something the text says ("subject to section 12"). It was read by software, so it
is marked as machine-extracted. A reference whose target is not known is listed, never followed.
"""

from dataclasses import dataclass, field

from sqlalchemy import text
from sqlalchemy.engine import Connection

# Rules that limit or complete a provision matter more than a passing mention.
WEIGHTS = {
    "EXCEPTION_TO": 5.0,
    "OVERRIDES": 4.5,
    "SUBJECT_TO": 4.0,
    "REQUIRES_PROCEDURE": 3.0,
    "DEFINES": 3.0,
    "IMPLEMENTS": 2.0,
    "REFERENCES": 1.0,
}
LIMITING = {"EXCEPTION_TO", "OVERRIDES", "SUBJECT_TO"}
PATHS_KEPT = 4


@dataclass(frozen=True)
class Step:
    """One reference, in the words of the law."""

    reference_id: str
    relation: str
    direction: str  # OUTGOING: the found provision names this one. INCOMING: the other way round.
    source_id: str
    target_id: str
    reference_text: str
    pdf_page: int
    resolution: str
    basis: str
    verification: str


@dataclass
class Related:
    unit: int
    seed: int
    hop: int
    score: float
    paths: list[tuple[Step, ...]] = field(default_factory=list)

    @property
    def relations(self) -> set[str]:
        return {path[-1].relation for path in self.paths}


EDGES = text("""
SELECT id, relation, source_id, target_id, reference_text, pdf_page, resolution, basis,
 verification FROM corpus_references
WHERE dataset=:d AND resolution='RESOLVED' AND target_id IS NOT NULL
 AND (source_id = ANY(:ids) OR target_id = ANY(:ids)) ORDER BY id""")
UNRESOLVED = text("""
SELECT id, relation, source_id, target_label, reference_text, pdf_page, resolution, basis,
 target_instrument FROM corpus_references
WHERE dataset=:d AND resolution<>'RESOLVED' AND source_id = ANY(:ids) ORDER BY id LIMIT :n""")


def expand(
    connection: Connection,
    catalogue,
    dataset: str,
    seeds: list[int],
    *,
    hops: int = 1,
    limit: int = 12,
    also_found: frozenset[int] = frozenset(),
) -> tuple[list[Related], dict[int, list[tuple[Step, ...]]]]:
    """Related provisions in order of use, and the reference paths between the seeds themselves."""
    keys = {catalogue.units[n].key for n in seeds}
    found: dict[str, Related] = {}
    between: dict[int, list[tuple[Step, ...]]] = {}
    if limit <= 0 or hops <= 0:
        return [], {}
    front = [(n, n, 1.0 / rank, ()) for rank, n in enumerate(seeds, 1)]
    visited = set(keys)
    for hop in range(1, min(hops, 2) + 1):
        owners: dict[str, list] = {}
        for unit, seed, weight, path in front:
            for member in catalogue.members[unit]:
                owners.setdefault(member, []).append((unit, seed, weight, path))
        front, reached = [], set()
        for row in connection.execute(EDGES, {"d": dataset, "ids": list(owners)}):
            for direction, near, far, factor in (
                ("OUTGOING", row.source_id, row.target_id, 1.0),
                ("INCOMING", row.target_id, row.source_id, 0.6),
            ):
                other = catalogue.unit_of(far)
                if near not in owners or other is None:
                    continue
                unit = catalogue.units[other]
                for here, seed, weight, path in owners[near]:
                    if unit.key == catalogue.units[here].key:
                        continue  # A section that names itself.
                    step = Step(
                        row.id, row.relation, direction, row.source_id, row.target_id,
                        row.reference_text, row.pdf_page, row.resolution, row.basis,
                        row.verification,
                    )  # fmt: skip
                    trail = (*path, step)
                    if unit.key in keys:
                        if hop == 1:
                            _keep(between.setdefault(other, []), trail)
                        continue
                    if any(unit.key == catalogue.units[u].key for u in _passed(catalogue, path)):
                        continue  # Never walk in a circle.
                    best = catalogue.best_copy(unit.key)
                    if best is None or not catalogue.units[best].context:
                        continue  # Weak scans and other territories cannot support a result.
                    score = weight * WEIGHTS.get(row.relation, 1.0) * factor * 0.4 ** (hop - 1)
                    if unit.instrument == catalogue.units[here].instrument:
                        score *= 1.2
                    if best in also_found:
                        score *= 1.5  # The search itself also found it.
                    item = found.get(unit.key)
                    if item is None:
                        item = found[unit.key] = Related(best, seed, hop, score)
                    elif score > item.score:
                        item.score = score
                        if hop <= item.hop:
                            item.seed = seed
                    _keep(item.paths, trail)
                    if unit.key not in visited and unit.key not in reached:
                        reached.add(unit.key)
                        front.append((best, seed, weight, trail))
        visited |= reached
    ranked = sorted(found.values(), key=lambda x: (-round(x.score, 9), catalogue.units[x.unit].key))
    return ranked[:limit], between


def _keep(paths: list, trail: tuple) -> None:
    if trail not in paths and len(paths) < PATHS_KEPT:
        paths.append(trail)


def _passed(catalogue, path) -> list[int]:
    rows = [catalogue.unit_of(x) for step in path for x in (step.source_id, step.target_id)]
    return [n for n in rows if n is not None]


def unresolved(connection: Connection, catalogue, dataset: str, units: list[int], limit=20):
    """References of the found provisions whose target is unknown or only known by its law."""
    ids = [member for n in units for member in catalogue.members[n]]
    return [
        dict(row)
        for row in connection.execute(UNRESOLVED, {"d": dataset, "ids": ids, "n": limit}).mappings()
    ]
