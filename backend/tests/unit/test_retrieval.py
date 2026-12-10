import copy

import pytest

from app.retrieval.ranking import identifier_labels, rrf, validate_query
from app.retrieval.traversal import containment_path, traverse


def node(label, parent=None):
    return {
        "id": label,
        "canonical_label": label,
        "parent_id": parent,
        "document_id": "doc",
        "raw_text": "reference",
    }


def edge(source, target, name=None):
    return {
        "id": name or source + target,
        "from_section_id": source,
        "to_section_id": target,
        "document_id": "doc",
        "target_label": target,
        "start_offset": 0,
        "end_offset": 9,
        "mention": "reference",
        "verified": True,
        "classification": "verified",
        "extraction_method": "synthetic",
        "review_metadata": {"reviewer": "test"},
    }


def walk(nodes, edges, seeds=None, **options):
    return traverse(
        nodes,
        edges,
        {r["id"]: r for r in edges},
        seeds or ["A"],
        {sid: {"cosine": 0.8} for sid in nodes},
        **options,
    )


def test_rrf_separate_methods_overlap_duplicates_and_tie_break():
    lexical = [
        {"section_id": "B", "score": 9},
        {"section_id": "B", "score": 9},
        {"section_id": "A", "score": 7},
    ]
    semantic = [{"section_id": "A", "score": 0.8}, {"section_id": "C", "score": 0.7}]
    result = rrf(lexical, semantic)
    assert [r["section_id"] for r in result] == ["A", "B", "C"]
    assert result[0]["rrf_score"] == pytest.approx(1 / 62 + 1 / 61)
    assert result[0]["ranks"] == {"lexical": 2, "semantic": 1}
    assert len(rrf(lexical, [])) == 2
    assert len(rrf([], semantic)) == 2
    assert rrf([], []) == []
    tied = rrf([{"section_id": "Z", "score": 1}], [{"section_id": "A", "score": 1}])
    assert [r["section_id"] for r in tied] == ["A", "Z"]
    assert rrf(lexical, semantic) == result


@pytest.mark.parametrize(
    "query, expected",
    [
        ("Article 6(2)", ["ART_6_P2"]),
        ("art. 6(1)(a)", ["ART_6_P1_POINT_A"]),
        ("Annex III", ["ANNEX_III"]),
        ("EU_2024_1689_OJ_2024_07_12_EN:ART_11_P1", ["ART_11_P1"]),
        ("ANNEX_VII_ITEM_3_1", ["ANNEX_VII_ITEM_3_1"]),
        ("ordinary words", []),
    ],
)
def test_identifiers(query, expected):
    assert identifier_labels(query) == expected


@pytest.mark.parametrize("query", ["", "  ", "a" * 1501, "unsafe\0query", None])
def test_query_bounds(query):
    with pytest.raises(ValueError):
        validate_query(query)


def test_two_hops_containment_direction_and_full_provision():
    nodes = {x: node(x, "B" if x == "B_CHILD" else None) for x in ["A", "B", "B_CHILD", "C", "D"]}
    edges = [edge("A", "B"), edge("B_CHILD", "C"), edge("C", "D")]
    result = walk(nodes, edges)
    assert [r["section_id"] for r in result["results"]] == ["B", "C"]
    second = result["results"][1]
    assert second["hop_depth"] == 2
    assert [s["kind"] for s in second["path"]] == ["reference", "containment", "reference"]
    assert second["path"][1] == {
        "kind": "containment",
        "from_section_id": "B",
        "to_section_id": "B_CHILD",
    }
    assert walk(nodes, edges, seeds=["D"])["results"] == []
    assert walk(nodes, edges, max_depth=1)["results"][0]["section_id"] == "B"
    assert walk(nodes, edges, max_depth=0)["results"] == []


def test_cycles_self_links_duplicate_paths_and_occurrences():
    nodes = {x: node(x) for x in "ABCD"}
    edges = [
        edge("A", "A"),
        edge("A", "B"),
        edge("B", "A"),
        edge("A", "C"),
        edge("C", "D"),
        edge("B", "D"),
    ]
    edges.append(edges[1])
    result = walk(nodes, edges)
    assert len({r["section_id"] for r in result["results"]}) == 3
    assert result == walk(nodes, list(reversed(edges)))
    assert result["diagnostics"]["cycles_or_duplicate_targets"] > 0
    assert result["diagnostics"]["duplicate_occurrences"] == 1


def test_cap_and_relevance_do_not_return_every_reachable_node():
    nodes = {x: node(x) for x in ["A"] + [str(i) for i in range(15)]}
    edges = [edge("A", str(i)) for i in range(15)]
    assert len(walk(nodes, edges)["results"]) == 10
    assert len(walk(nodes, edges, max_additional=3)["results"]) == 3
    assert traverse(nodes, edges, {r["id"]: r for r in edges}, ["A"], {})["results"] == []
    for options in [{"max_depth": 3}, {"max_additional": 11}, {"seeds": ["missing"]}]:
        with pytest.raises(ValueError):
            walk(nodes, edges, **options)


def test_invalid_unreviewed_diagnostics_and_forged_verified_rows_fail_closed():
    nodes = {x: node(x) for x in "AB"}
    valid = edge("A", "B")
    audit = {valid["id"]: copy.deepcopy(valid)}
    for change in [
        {"verified": False},
        {"classification": "unreviewed"},
        {"to_section_id": "missing"},
        {"mention": "fabricated"},
        {"id": "unaudited"},
        {"review_metadata": {}},
        {"reason": "outside_subset"},
    ]:
        assert (
            traverse(nodes, [dict(valid, **change)], audit, ["A"], {"B": {"cosine": 1}})["results"]
            == []
        )
    assert traverse(nodes, [valid], {}, ["A"], {"B": {"cosine": 1}})["results"] == []
    result = traverse({"A": nodes["A"]}, [valid], audit, ["A"], {})
    assert result["diagnostics"]["missing_targets_or_sources"] == 1


def test_containment_never_borrows_sibling_or_ancestor_edges():
    nodes = {"A": node("A"), "B": node("B", "A"), "C": node("C", "A"), "D": node("D")}
    assert containment_path(nodes, "B", "C") is None
    assert walk(nodes, [edge("A", "D"), edge("C", "D")], seeds=["B"])["results"] == []
    nodes["A"]["parent_id"] = "B"
    assert containment_path(nodes, "D", "B") is None
