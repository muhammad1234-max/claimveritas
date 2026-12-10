"""Directed BFS over a frozen occurrence allowlist, with explicit containment steps."""

from collections import Counter

from app.retrieval.ranking import bounded


def containment_path(nodes: dict, ancestor: str, descendant: str) -> list[dict] | None:
    path, seen, current = [], set(), descendant
    while current != ancestor:
        if current in seen or current not in nodes:
            return None
        seen.add(current)
        parent = nodes[current]["parent_id"]
        if parent not in nodes:
            return None
        if nodes[parent]["document_id"] != nodes[current]["document_id"]:
            return None
        path.append({"kind": "containment", "from_section_id": parent, "to_section_id": current})
        current = parent
    return list(reversed(path))


def traverse(
    nodes: dict,
    edges: list[dict],
    audited: dict,
    seeds: list[str],
    relevance: dict,
    *,
    max_depth: int = 2,
    max_additional: int = 10,
    minimum: float = 0.35,
) -> dict:
    if type(max_depth) is not int or not 0 <= max_depth <= 2:
        raise ValueError("Reference depth must be between zero and two.")
    bounded(max_additional, 10, "Reference expansion cap")
    if not -1 <= minimum <= 1:
        raise ValueError("Cosine minimum must be between -1 and 1.")
    if not 1 <= len(seeds) <= 20 or any(s not in nodes for s in seeds):
        raise ValueError("Traversal requires 1–20 real indexed seed IDs.")
    diagnostics = Counter()
    trusted = []
    occurrences = set()
    for edge in edges:
        expected = audited.get(edge.get("id"))
        if (
            not expected
            or edge != expected
            or not edge.get("verified")
            or edge.get("classification") != "verified"
        ):
            diagnostics["invalid_or_unreviewed_edges"] += 1
            continue
        source, target = nodes.get(edge["from_section_id"]), nodes.get(edge["to_section_id"])
        if source is None or target is None:
            diagnostics["missing_targets_or_sources"] += 1
            continue
        if (
            source["document_id"] != edge["document_id"]
            or target["document_id"] != edge["document_id"]
            or source["raw_text"][edge["start_offset"] : edge["end_offset"]] != edge["mention"]
            or target["canonical_label"] != edge["target_label"]
        ):
            diagnostics["invalid_edge_provenance"] += 1
            continue
        if not 0 <= edge["start_offset"] < edge["end_offset"] <= len(source["raw_text"]):
            diagnostics["invalid_edge_provenance"] += 1
            continue
        if edge["id"] in occurrences:
            diagnostics["duplicate_occurrences"] += 1
            continue
        occurrences.add(edge["id"])
        trusted.append(edge)
    visited = set(seeds)
    frontier = [(s, s, []) for s in dict.fromkeys(seeds)]
    results = []
    for depth in range(1, max_depth + 1):
        choices = []
        for current, seed, path in frontier:
            for edge in trusted:
                containment = containment_path(nodes, current, edge["from_section_id"])
                if containment is None:
                    continue
                target = edge["to_section_id"]
                if target in visited:
                    diagnostics["cycles_or_duplicate_targets"] += 1
                    continue
                score = relevance.get(target, {})
                cosine = score.get("cosine", -1.0)
                lexical = score.get("lexical", 0.0)
                if cosine < minimum and lexical <= 0 and not score.get("identifier_match"):
                    diagnostics["below_relevance_floor"] += 1
                    continue
                step = dict(edge, kind="reference", reference_id=edge["id"])
                steps = path + containment + [step]
                choices.append((target, seed, steps, cosine, lexical))
        choices.sort(
            key=lambda c: (-c[3], -c[4], c[0], c[1], tuple(s.get("reference_id", "") for s in c[2]))
        )
        frontier = []
        for target, seed, path, cosine, lexical in choices:
            if target in visited:
                diagnostics["cycles_or_duplicate_targets"] += 1
                continue
            if len(results) >= max_additional:
                diagnostics["expansion_cap_reached"] += 1
                continue
            visited.add(target)
            frontier.append((target, seed, path))
            results.append(
                {
                    "rank": len(results) + 1,
                    "section_id": target,
                    "origin": "reference_hop",
                    "hop_depth": depth,
                    "seed_section_id": seed,
                    "path": path,
                    "relevance": {"cosine": cosine, "lexical": lexical},
                }
            )
        if not frontier or len(results) >= max_additional:
            break
    return {
        "results": results,
        "diagnostics": dict(diagnostics),
        "max_depth": max_depth,
        "max_additional": max_additional,
        "trusted_occurrences": len(trusted),
    }
