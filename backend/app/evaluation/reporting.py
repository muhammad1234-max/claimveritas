"""Read-only presentation exports from checksum-bound hosted scorer output."""

import html
import json

from app.evaluation.benchmark import digest
from app.evaluation.exploratory import PROTOCOL, PROVENANCE
from app.evaluation.metrics import VERDICTS, summarize


def figures(dataset, summary, records):
    if (
        not records
        or dataset.get("annotation_protocol") != PROTOCOL
        or dataset.get("reference_provenance") != PROVENANCE
        or summary.get("human_validated") is not False
        or summary.get("mode") != "read_only_hosted_scoring"
        or summary.get("benchmark_sha256") != dataset["benchmark_sha256"]
        or summary.get("records_sha256") != digest(records)
        or summary.get("reference_provenance") != dataset.get("reference_provenance")
    ):
        raise ValueError(
            "Identified nonempty hosted score artifacts bound to frozen references required"
        )
    recalculated = summarize(
        dataset["cases"], records, labelled=True, input_usd_per_million=2, output_usd_per_million=10
    )
    if any(summary.get(k) != v for k, v in recalculated.items()):
        raise ValueError("Presentation metrics differ from deterministic scorer")

    def esc(value):
        return html.escape(str(value))

    metrics = [
        ("AI reference agreement", summary["accuracy"], 70),
        ("Initial retrieval hit@5", summary["retrieval_at_5"], 75),
        ("Insufficient-evidence recall", summary["insufficient_recall"], 80),
        ("Quotation integrity", summary["quote_integrity"], 100),
        ("Tool success", summary["tool_success"], 90),
    ]

    def svg(body, height):
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{height}" '
            f'viewBox="0 0 1000 {height}" role="img">'
            "<title>Exploratory AI reference evaluation</title>"
            '<rect width="100%" height="100%" fill="white"/>'
            '<g font-family="sans-serif" font-size="16" fill="#18332d">' + body + "</g></svg>"
        )

    bars = (
        '<text x="25" y="30" font-size="21">'
        "Exploratory results — AI references, no human validation</text>"
    )
    for i, (name, value, target) in enumerate(metrics):
        y = 80 + i * 64
        percent = value["percent"]
        bars += f'<text x="25" y="{y}">{esc(name)}</text>'
        bars += f'<rect x="300" y="{y - 20}" width="500" height="27" fill="#edf1ed"/>'
        if percent is not None:
            bars += (
                f'<rect x="300" y="{y - 20}" width="{percent * 5:.2f}" height="27" fill="#32735b"/>'
            )
        x = 300 + target * 5
        bars += f'<path d="M {x} {y - 25} v 37" stroke="#8b4a12" stroke-width="2"/>'
        display = "N/A" if percent is None else f"{percent:.1f}%"
        bars += f'<text x="820" y="{y}">{display} ({value["count"]}/{value["total"]})</text>'
    bars += (
        '<text x="25" y="425">Ticks: original proposal targets; '
        "reference methodology differs. N/A is not 100%.</text>"
    )
    matrix = (
        '<text x="25" y="30" font-size="21">'
        "Confusion matrix — rows: AI reference; columns: application</text>"
    )
    labels = (*VERDICTS, "FAILED")
    for j, p in enumerate(labels):
        matrix += f'<text x="{280 + j * 140}" y="65" font-size="12">{esc(p)}</text>'
    for i, ref in enumerate(VERDICTS):
        y = 100 + i * 65
        matrix += f'<text x="15" y="{y + 24}" font-size="13">{esc(ref)}</text>'
        for j, p in enumerate(labels):
            n = summary["confusion_matrix"][ref][p]
            x = 280 + j * 140
            matrix += f'<rect x="{x}" y="{y}" width="130" height="48" fill="#e0ece3"/>'
            matrix += f'<text x="{x + 55}" y="{y + 30}">{n}</text>'
    matrix += (
        '<text x="25" y="400">Missing/failed cases remain in the twenty-case denominator.</text>'
    )
    by_id = {r["id"]: r for r in records}
    rows = []
    for c in dataset["cases"]:
        r = by_id.get(c["id"])
        status = r["status"] if r else "NOT_EXECUTED"
        prediction = r.get("verdict", "N/A") if r else "N/A"
        reasons = ", ".join(r.get("failure_reasons", [])) if r else "No execution record"
        rows.append(
            "<tr>"
            + "".join(
                f"<td>{esc(v)}</td>"
                for v in (
                    c["id"],
                    c["claim"],
                    c["gold_verdict"],
                    prediction,
                    status,
                    reasons,
                    r.get("latency_seconds", "unknown") if r else "unknown",
                )
            )
            + "</tr>"
        )
    overview = svg(bars, 460)
    confusion = svg(matrix, 440)
    category_body = (
        '<text x="25" y="30" font-size="21">Category agreement — exploratory AI references</text>'
    )
    for i, (name, value) in enumerate(summary["per_category"].items()):
        y = 90 + i * 65
        score = value["accuracy"]
        percent = score["percent"]
        category_body += f'<text x="25" y="{y}">{esc(name)}</text>'
        category_body += f'<rect x="250" y="{y - 22}" width="500" height="30" fill="#edf1ed"/>'
        if percent is not None:
            category_body += (
                f'<rect x="250" y="{y - 22}" width="{percent * 5:.2f}" height="30" fill="#32735b"/>'
            )
        display = "N/A" if percent is None else f"{percent:.1f}%"
        category_body += (
            f'<text x="780" y="{y}">{display} ({score["count"]}/{score["total"]})</text>'
        )
    categories = svg(category_body, 400)
    report = (
        '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" '
        'content="width=device-width,initial-scale=1">'
        "<title>ClaimVeritas exploratory evaluation</title>"
        "<style>body{font:16px/1.5 system-ui;margin:24px;color:#18332d}"
        "svg{max-width:100%;height:auto}table{border-collapse:collapse}"
        "td,th{padding:9px;border:1px solid #ccd5ce;vertical-align:top}"
        "pre{white-space:pre-wrap;overflow-wrap:anywhere}.scroll{overflow:auto}</style>"
        "<h1>Source-grounded dual-model AI-annotated exploratory benchmark</h1>"
        "<p>No independent human gold or human source validation. Partial batches retain all "
        "twenty reference cases; absent results are visibly NOT_EXECUTED.</p>"
        + overview
        + confusion
        + categories
        + '<div class="scroll"><table><tr><th>ID</th><th>Claim</th><th>AI reference</th>'
        "<th>Application</th><th>Status</th><th>Failure</th><th>Seconds</th></tr>"
        + "".join(rows)
        + "</table></div><h2>All metrics and measurement limitations</h2><pre>"
        + esc(json.dumps(summary, indent=2))
        + "</pre></html>"
    )
    return {
        "metrics.svg": overview,
        "confusion-matrix.svg": confusion,
        "per-category.svg": categories,
        "report.html": report,
    }
