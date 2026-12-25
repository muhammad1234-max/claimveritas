"""Match a typed road name to the printed list without guessing.

Only documented spellings count as a match. A partial name returns candidates for the user
to choose from. There is no fuzzy or semantic matching.
"""

import re
import unicodedata
from typing import NamedTuple

from app.domains.karachi_property.zoning.records import Road

_SHAHRAH = {"sharah", "shara", "shahrah", "shahra", "shahrae", "sharae", "sharahe", "shahrahe"}
_FILLER = {"road", "rd", "e", "i", "the"}


class RoadMatch(NamedTuple):
    exact: Road | None
    candidates: tuple[Road, ...]


def normalise(name: str) -> str:
    text = unicodedata.normalize("NFKD", name)
    text = "".join(char for char in text if not unicodedata.combining(char)).casefold()
    tokens = re.sub(r"[^a-z0-9]+", " ", text).split()
    return " ".join(
        "shahrah" if token in _SHAHRAH else token for token in tokens if token not in _FILLER
    )


def match_road(name: str, roads: tuple[Road, ...]) -> RoadMatch:
    wanted = normalise(name)
    if not wanted:
        return RoadMatch(None, ())
    known = {
        road.id: {normalise(value) for value in (road.printed_name, *road.spelling_variants)}
        for road in roads
    }
    exact = [road for road in roads if wanted in known[road.id]]
    if len(exact) == 1:
        return RoadMatch(exact[0], ())
    words = set(wanted.split())
    candidates = []
    for road in roads:
        names = known[road.id] | {normalise(value) for value in road.ambiguous_names}
        if any(words <= set(value.split()) or words >= set(value.split()) for value in names):
            candidates.append(road)
    return RoadMatch(None, tuple(candidates))
