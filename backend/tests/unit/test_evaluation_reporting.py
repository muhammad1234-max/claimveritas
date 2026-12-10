"""Temporary synthetic report fixtures, never saved production measurements."""

from copy import deepcopy
from xml.etree import ElementTree

import pytest

from app.evaluation.benchmark import digest
from app.evaluation.exploratory import PROTOCOL, PROVENANCE
from app.evaluation.metrics import summarize
from app.evaluation.reporting import figures
from tests.evaluation_support import candidates


def fixture():
    d = candidates()
    for c in d["cases"]:
        c["gold_verdict"] = {
            "supported": "SUPPORTED",
            "contradicted": "CONTRADICTED",
            "multi_hop": "SUPPORTED",
            "insufficient": "INSUFFICIENT_EVIDENCE",
        }[c["bucket"]]
    d.update(
        benchmark_sha256="synthetic-not-real",
        annotation_protocol=PROTOCOL,
        reference_provenance=PROVENANCE,
    )
    records = [dict(id="CV-01", status="failed", failure_reasons=["model_timeout"])]
    summary = summarize(
        d["cases"], records, labelled=True, input_usd_per_million=2, output_usd_per_million=10
    )
    summary.update(
        mode="read_only_hosted_scoring",
        benchmark_sha256=d["benchmark_sha256"],
        records_sha256=digest(records),
        reference_provenance=PROVENANCE,
        human_validated=False,
    )
    return d, summary, records


def test_all_cases_and_unknown_measurements_remain_visible():
    d, s, r = fixture()
    result = figures(d, s, r)
    for name in ("metrics.svg", "confusion-matrix.svg", "per-category.svg"):
        ElementTree.fromstring(result[name])
    text = result["report.html"]
    assert all(c["id"] in text for c in d["cases"])
    assert "NOT_EXECUTED" in text and "model_timeout" in text and "unknown" in text
    assert "No independent human gold" in text
    assert "N/A (0/0)" in result["metrics.svg"]


@pytest.mark.parametrize("problem", ["mock", "empty", "checksum", "inflated", "human"])
def test_presentation_cannot_hide_or_fabricate_scores(problem):
    d, s, r = deepcopy(fixture())
    if problem == "mock":
        s["mode"] = "offline_fake"
    elif problem == "empty":
        r = []
    elif problem == "checksum":
        s["records_sha256"] = "wrong"
    elif problem == "inflated":
        s["accuracy"]["percent"] = 100
    else:
        s["human_validated"] = True
    with pytest.raises(ValueError):
        figures(d, s, r)
