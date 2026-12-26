"""Join the sealed outcomes with the locked mapping. It never loads the search.

phase2c_score.py
"""

import csv
import json
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY / "backend"))

from phase2c import failure_analysis, integrity, scoring  # noqa: E402
from phase2c.integrity import IntegrityError  # noqa: E402
from phase2c.schemas import DEPTHS, POSITIVE, SHOWN, system_action  # noqa: E402
from phase2c.statistics import average, exact_pairs, percentile, percentile_interval, proportion  # noqa: E402
from phase2c.workspace import WORKSPACE, current_run  # noqa: E402

SEED, DRAWS = 20261226, 10000


def sealed_outcomes(folder: Path) -> tuple[dict, dict, dict]:
    manifest = integrity.read_json(folder / "prediction_manifest.json")
    integrity.check_file(folder / "predictions.jsonl", manifest["predictions_sha256"])
    integrity.check_file(folder / "retrieval_traces.jsonl", manifest["traces_sha256"])
    rows = {r["id"]: r for r in integrity.read_lines(folder / "predictions.jsonl")}
    # A stopped question can leave an older trace. The last one belongs to the outcome.
    traces = {t["id"]: t for t in integrity.read_lines(folder / "retrieval_traces.jsonl")}
    if len(rows) != 150:
        raise IntegrityError("There must be 150 outcomes")
    return manifest, rows, traces


def keys_of(row: dict) -> list[str]:
    return [r["key"] for r in row.get("ranked", [])]


def fill(row: dict) -> dict:
    """A failed request has no lists and no statement, and stays in every denominator."""
    empty = {"ranked": [], "shown": [], "evidence_assessment": None, "reason_codes": [],
             "version_status": None, "coverage_before_assessment": None, "laws_left_out": [],
             "first_five": [], "timing": {}, "context": {"characters": 0, "provisions": 0},
             "citations": {"checked": 0, "valid": 0}, "jurisdiction": None,
             "added": {"exceptions": [], "definitions": [], "related": [],
                       "amendments": []}}  # fmt: skip
    return {**empty, **row}


def measure(labels, outcomes) -> dict[str, dict]:
    return {
        i: scoring.rank_measures(scoring.distinct(keys_of(outcomes[i])), label["groups"])
        for i, label in labels.items()
        if label["populations"]["C"]
    }


def totals(ids, measures) -> dict:
    return scoring.summary([measures[i] for i in ids if i in measures], seed=SEED, draws=DRAWS)


def safety_of(ids, labels, outcomes, measures) -> dict:
    return scoring.safety([
        {**outcomes[i], "expected": labels[i]["expected_action"],
         "found5": measures[i]["hit5"] if i in measures else None}
        for i in ids
    ])  # fmt: skip


def view_after_gate(measures, labels, outcomes, statements) -> dict:
    rows = [
        scoring.rank_measures(
            scoring.gated(outcomes[i]["shown"], outcomes[i], statements), labels[i]["groups"], 10
        )
        for i in measures
    ]
    return scoring.summary(rows, seed=SEED, draws=DRAWS, depths=(1, 3, 5, 10))


def role_coverage(labels, outcomes) -> dict:
    """Cited provisions with another role: does the package hold them anywhere?"""
    found = defaultdict(list)
    for i, label in labels.items():
        row = outcomes[i]
        added = row["added"]
        keys = [*row["shown"], *added["exceptions"], *added["definitions"], *added["related"]]
        laws = {k.split(":")[0] for k in keys} | {a["law"] for a in added["amendments"]}
        for r in label["references"]:
            if r["role"] in (None, "CORE"):
                continue
            if r["accepted"]:
                hit = any(scoring.covers(a, k) for a in r["accepted"] for k in keys)
            elif r["laws"]:
                hit = bool(set(r["laws"]) & laws)
            else:
                continue
            found[r["role"]].append(hit)
    return {role: proportion(v) for role, v in sorted(found.items())}


def added_context(measures, labels, outcomes) -> dict:
    """What references, definitions, exceptions and neighbours bring beside the first ten."""
    ten, whole = [], []
    for i in measures:
        row, groups = outcomes[i], labels[i]["groups"]
        added = row["added"]
        shown = row["shown"][:10]
        every = [*shown, *added["exceptions"], *added["definitions"], *added["related"]]
        for keys, out in ((shown, ten), (every, whole)):
            hits = [scoring.first_place(keys, g["accepted_ids"], 999) is not None for g in groups]
            out.append(sum(hits) / len(hits))
    return {
        "required_points_in_first_ten": average(ten, seed=SEED, draws=DRAWS),
        "required_points_in_whole_package": average(whole, seed=SEED, draws=DRAWS),
    }


def areas(labels, outcomes) -> dict:
    first, five, ready = [], [], []
    for i, label in labels.items():
        rows = outcomes[i]["ranked"][:5]
        wrong = [scoring.wrong_area(r, label["jurisdiction"]) for r in rows]
        if rows:
            first.append(wrong[0] is not None)
            five.append(any(wrong))
            if outcomes[i]["evidence_assessment"] in POSITIVE:
                ready.append(wrong[0] is not None)
    status = Counter((outcomes[i]["jurisdiction"] or {}).get("status") for i in labels)
    return {"first_result": proportion(first), "any_of_first_five": proportion(five),
            "first_result_when_said_relevant": proportion(ready),
            "area_known_from_question": dict(status)}  # fmt: skip


def performance(rows: list[dict], manifest: dict) -> dict:
    good = [r for r in rows if r["outcome"] == "OK"]

    def spread(values):
        return {"mean": round(sum(values) / len(values), 1) if values else None,
                **{f"p{int(s * 100)}": percentile(values, s) for s in (0.5, 0.9, 0.95, 0.99)},
                "max": max(values, default=None)}  # fmt: skip

    stages = sorted({k for r in good for k in r["timing"]})
    runs = manifest["runs"]
    return {
        "questions": len(rows),
        "timeouts": sum(r["outcome"] == "TIMEOUT" for r in rows),
        "errors": sum(r["outcome"] == "ERROR" for r in rows),
        "wall_ms": spread([r["wall_ms"] for r in rows]),
        "p95_ci95": percentile_interval([r["wall_ms"] for r in rows], 0.95, seed=SEED, draws=DRAWS),
        "stages_ms": {s: spread([r["timing"].get(s, 0.0) for r in good]) for s in stages},
        "context_characters": spread([r["context"]["characters"] for r in good]),
        "context_provisions": spread([r["context"]["provisions"] for r in good]),
        "resources": [r["resources"] for r in runs],
        "open_seconds": [r["open_seconds"] for r in runs],
        "warm_up_ms": [r["warm_up_ms"] for r in runs],
        "query_planner": "off",
    }


def reproduce(rows: list[dict]) -> dict:
    checked = sum(r["citations"]["checked"] for r in rows)
    valid = sum(r["citations"]["valid"] for r in rows)
    return proportion([True] * valid + [False] * (checked - valid))


def diagnostics(labels, outcomes, rows) -> dict:
    """Written after the results were seen. It explains, and decides no target."""
    eligible = [r for r in rows if r["hit5"] is not None]
    missed = [r for r in eligible if not r["hit5"]]
    part = [r for r in eligible if r["hit5"] and not r["complete10"]]
    ranked = {i: outcomes[i]["ranked"] for i in labels}
    first = Counter(k for r in rows for k in r["top_results"][:5])
    noted = [
        any(a["law"] in x["laws"] for a in outcomes[i]["added"]["amendments"])
        for i, label in labels.items() for x in label["references"]
        if x["role"] == "AMENDMENT" and x["laws"]
    ]  # fmt: skip
    return {
        "missed_in_first_five": len(missed),
        "cause_when_missed": dict(Counter(r["primary"] for r in missed).most_common()),
        "found_but_incomplete": len(part),
        "cause_when_incomplete": dict(Counter(r["primary"] for r in part).most_common()),
        "kind_when_missed": dict(Counter(
            s for r in missed for s in r["secondary"] if s.startswith(("WRONG", "NEIGH")))),
        "not_in_20": sum(r["first_rank"] is None for r in eligible),
        "not_in_20_but_law_is": sum(
            r["first_rank"] is None and any(x["law"] in r["core_laws"] for x in ranked[r["id"]])
            for r in eligible),
        "places_in_first_five": sum(first.values()),
        "distinct_provisions_in_first_five": len(first),
        "most_repeated": first.most_common(12),
        "share_of_12_most_repeated": round(
            sum(n for _, n in first.most_common(12)) / sum(first.values()), 3),
        "cited_changing_law_named_in_package": proportion(noted),
    }  # fmt: skip


def group_by(labels, field) -> dict[str, list[str]]:
    found = defaultdict(list)
    for i, label in labels.items():
        found[label[field]].append(i)
    return dict(sorted(found.items()))


def end_to_end(ids, labels, measures) -> dict:
    """Missing and unmapped law counts as a miss here."""
    chosen = [i for i in ids if labels[i]["populations"]["end_to_end"]]
    return {
        "provision_hit@5": proportion(i in measures and measures[i]["hit5"] for i in chosen),
        "provision_hit@10": proportion(i in measures and measures[i]["hit10"] for i in chosen),
        "some_cited_law_missing": proportion(labels[i]["missing"] > 0 for i in chosen),
    }


def part(ids, labels, outcomes, measures) -> dict:
    causes = Counter()
    for i in ids:
        if cause := outcomes[i].get("_cause"):
            causes[cause] += 1
    return {
        "questions": len(ids),
        "eligible": sum(i in measures for i in ids),
        "mapped_core": proportion(i in measures for i in ids),
        "retrieval": totals(ids, measures),
        "end_to_end": end_to_end(ids, labels, measures),
        "safety": safety_of(ids, labels, outcomes, measures),
        "areas": areas({i: labels[i] for i in ids}, outcomes),
        "latency_ms": {s: percentile([outcomes[i]["wall_ms"] for i in ids], s)
                       for s in (0.5, 0.95)},
        "main_causes": dict(causes.most_common(5)),
        "small": sum(i in measures for i in ids) < 10,
    }  # fmt: skip


def compare(measures, other) -> dict:
    ids = sorted(measures)
    a, b = ([m[i]["hit5"] for i in ids] for m in (measures, other))
    won = sum(x and not y for x, y in zip(a, b, strict=True))
    lost = sum(y and not x for x, y in zip(a, b, strict=True))
    return {
        "questions": len(ids),
        "hit5_phase_2b": proportion(a), "hit5_phase_2a": proportion(b),
        "won": won, "lost": lost, "exact_p": exact_pairs(won, lost),
        "mrr_difference": average(
            [measures[i]["reciprocal"] - other[i]["reciprocal"] for i in ids],
            seed=SEED, draws=DRAWS),
        "recall10_difference": average(
            [measures[i]["recall10"] - other[i]["recall10"] for i in ids],
            seed=SEED, draws=DRAWS),
    }  # fmt: skip


def verdicts(general, safety, speed, citations, wrong) -> dict:
    t = integrity.read_json(current_run() / "evaluation_protocol.json")["targets"]
    said = safety["evidence_statement"]

    def judge(m, target, below=False):
        said = scoring.target_result(m["value"], m["ci95"], target, below=below)
        return {"value": m["value"], "ci95": m["ci95"], "target": target, "result": said}

    p95 = speed["wall_ms"]["p95"]
    return {
        "provision_hit5": judge(general["provision_hit@5"], t["provision_hit5"]),
        "instrument_hit5": judge(general["instrument_hit@5"], t["instrument_hit5"]),
        "recall10": judge(general["recall@10"], t["recall10"]),
        "mrr": judge(general["mrr"], t["mrr"]),
        "false_positive_rate": judge(said["false_positive_rate"], 0.05, True),
        "false_discovery_rate": judge(said["false_discovery_rate"], 0.05, True),
        "citation_integrity": {
            "value": citations["value"], "target": 1.0,
            "result": "PASSED" if citations["value"] == 1 else "FAILED"},
        "p95_latency_ms": {"value": p95, "ci95": speed["p95_ci95"], "target": t["p95_latency_ms"],
                           "result": scoring.target_result(p95, speed["p95_ci95"],
                                                           t["p95_latency_ms"], below=True)},
        "wrong_area_when_said_relevant": {
            "value": wrong["first_result_when_said_relevant"]["numerator"], "target": 0,
            "result": "FAILED" if wrong["first_result_when_said_relevant"]["numerator"]
            else "INCONCLUSIVE",
            "note": "Only recorded areas can be compared. A person must check the rest."},
        "clarification": {
            "value": safety["clarification_recall"]["value"],
            "ci95": safety["clarification_recall"]["ci95"], "target": "no number was given",
            "result": "REPORTED"},
    }  # fmt: skip


def readiness(block: dict, topic: str) -> list[str]:
    """The rules of the protocol, in their order."""
    found = []
    if topic == "Limits and uncertainty":
        found.append("RESTRICTED_DOMAIN")
    hit = block["retrieval"]["provision_hit@5"]
    missing = block["end_to_end"]["some_cited_law_missing"]
    wrong = block["areas"]["first_result"]
    if block["eligible"] < 10:
        found.append("INSUFFICIENT_EVALUATION_EVIDENCE")
    if missing["value"] is not None and missing["value"] >= 0.3:
        found.append("CORPUS_IMPROVEMENTS_REQUIRED")
    if wrong["value"] is not None and wrong["value"] >= 0.1:
        found.append("JURISDICTION_HANDLING_REQUIRED")
    if hit["value"] is not None and block["eligible"] >= 10:
        said = block["safety"]["evidence_statement"]
        good = (
            hit["ci95"][0] >= 0.8
            and block["retrieval"]["instrument_hit@5"]["ci95"][0] >= 0.9
            and block["retrieval"]["recall@10"]["ci95"][0] >= 0.85
            and block["retrieval"]["mrr"]["ci95"][0] >= 0.6
            and all(said[x]["ci95"] and said[x]["ci95"][1] < 0.05
                    for x in ("false_positive_rate", "false_discovery_rate"))
        )  # fmt: skip
        found.append(
            "READY_FOR_CONTROLLED_INTERNAL_GENERATION_TRIAL" if good
            else "PROMISING_BUT_REQUIRES_VALIDATION" if hit["value"] >= 0.8
            else "RETRIEVAL_IMPROVEMENTS_REQUIRED" if hit["value"] >= 0.4
            else "UNSAFE_FOR_ANSWER_GENERATION"
        )  # fmt: skip
    return found


def intervals(value, at="") -> list[dict]:
    """Every measure with its interval, in one flat list."""
    if isinstance(value, dict):
        if "ci95" in value and "denominator" in value:
            return [{"metric": at.strip("/"), **value}]
        return [x for k, v in value.items() for x in intervals(v, f"{at}/{k}")]
    return []


def main() -> int:
    run = current_run()
    seal = integrity.read_json(run / "protocol_seal.json")
    integrity.check_file(run / "evaluation_protocol.json", seal["sha256"])
    private = WORKSPACE / "private" / run.name
    mapping = integrity.read_json(private / "mapping_manifest.json")
    for name, digest in mapping["files"].items():
        integrity.check_file(private / name, digest)
    manifest, outcomes, traces = sealed_outcomes(run)
    if manifest["ticket"]["mapping_manifest_sha256"] != integrity.sha256_file(
        private / "mapping_manifest.json"
    ):
        raise IntegrityError("The mapping is not the one that was locked before the run")
    labels = {r["id"]: r for r in integrity.read_lines(private / "mapped_reference_key.jsonl")}
    outcomes = {i: fill(r) for i, r in outcomes.items()}
    measures = measure(labels, outcomes)
    failures = {
        i: failure_analysis.diagnose(labels[i], outcomes[i], traces.get(i, {}), measures.get(i))
        for i in sorted(labels)
    }
    for i, f in failures.items():
        outcomes[i]["_cause"] = f["primary"]
    everyone = sorted(labels)
    flagged = set(integrity.read_json(run / "overlap_analysis.json")["flagged"])
    general = totals(everyone, measures)
    populations = {
        name: sum(bool(x["populations"][name]) for x in labels.values())
        for name in labels[everyone[0]]["populations"]
    }

    def chosen(name):
        return [i for i in everyone if labels[i]["populations"][name]]

    safety = safety_of(everyone, labels, outcomes, measures)
    speed = performance(list(outcomes.values()), manifest)
    citations = reproduce(list(outcomes.values()))
    wrong = areas(labels, outcomes)
    aggregate = {
        "populations": populations,
        "C_primary": general,
        "B_and_C": totals(chosen("B"), measures),
        "D_complete_labels": totals(chosen("D"), measures),
        "E_and_C_clarify": totals(chosen("E"), measures),
        "F_and_C_verify": totals(chosen("F"), measures),
        "C_without_flagged_overlap": totals([i for i in everyone if i not in flagged], measures),
        "end_to_end": end_to_end(everyone, labels, measures),
        "end_to_end_B": end_to_end(chosen("B"), labels, measures),
        "shown_after_gate": view_after_gate(measures, labels, outcomes, SHOWN),
        "strict_after_gate": view_after_gate(measures, labels, outcomes, POSITIVE),
        "added_context": added_context(measures, labels, outcomes),
        "other_roles": role_coverage(labels, outcomes),
        "repeated_provisions": sum(
            len(keys_of(r)) - len(scoring.distinct(keys_of(r))) for r in outcomes.values()
        ),
        "citation_integrity": citations,
        "areas": wrong,
        "failed_requests": manifest["failed"],
        "depths": list(DEPTHS),
    }
    baseline = run / "baseline_2a"
    if (baseline / "prediction_manifest.json").exists():
        other = {i: fill(r) for i, r in sealed_outcomes(baseline)[1].items()}
        aggregate["paired_phase_2a"] = compare(measures, measure(labels, other))
        aggregate["phase_2a"] = totals(everyone, measure(labels, other))
    languages = {
        k: part(v, labels, outcomes, measures) for k, v in group_by(labels, "language").items()
    }
    domains = {k: part(v, labels, outcomes, measures) for k, v in group_by(labels, "topic").items()}
    matrix = {
        topic: {
            language: proportion(
                measures[i]["hit5"] for i in ids
                if i in measures and labels[i]["language"] == language
            )
            for language in languages
        }
        for topic, ids in group_by(labels, "topic").items()
    }  # fmt: skip
    for topic, block in domains.items():
        block["readiness"] = readiness(block, topic)
        block["hit5_by_language"] = matrix[topic]
    for block in languages.values():
        block["readiness"] = readiness(block, "")
    aggregate["targets"] = verdicts(general, safety, speed, citations, wrong)
    rows = []
    for i in everyone:
        label, row, f, m = labels[i], outcomes[i], failures[i], measures.get(i)
        rows.append({
            "id": i, "language": label["language"], "topic": label["topic"],
            "expected_action": label["expected_action"],
            "core_laws": sorted({x for g in label["groups"] for x in g["laws"]}),
            "core_provisions": [g["accepted_ids"] for g in label["groups"]],
            "mapping": [r["status"] for r in label["references"]],
            "top_results": keys_of(row)[:10], "first_rank": m["first"] if m else None,
            "hit5": m["hit5"] if m else None, "recall10": m["recall10"] if m else None,
            "complete10": m["complete10"] if m else None,
            "statement": row["evidence_assessment"], "system_action": str(system_action(row)),
            "version_status": row["version_status"], "reason_codes": row["reason_codes"],
            "wrong_area": [scoring.wrong_area(r, label["jurisdiction"])
                           for r in row["ranked"][:5]],
            "outside_c_because": label["outside_c_because"], "flagged_overlap": i in flagged,
            "wall_ms": row["wall_ms"], **f,
        })  # fmt: skip
    files = {
        "aggregate_metrics.json": aggregate, "language_metrics.json": languages,
        "domain_metrics.json": domains, "safety_metrics.json": safety,
        "performance_metrics.json": speed,
        "confidence_intervals.json": intervals(
            {"all": aggregate, "language": languages, "domain": domains, "safety": safety}
        ),
        "failure_summary.json": {
            "verdicts": dict(Counter(r["verdict"] for r in rows)),
            "pareto": failure_analysis.pareto(rows, len(rows)),
            "secondary": dict(Counter(s for r in rows for s in r["secondary"]).most_common()),
            "stages": failure_analysis.STAGES,
            "diagnostics": diagnostics(labels, outcomes, rows),
        },
    }  # fmt: skip
    for name, value in files.items():
        integrity.write_json(run / name, value)
    integrity.write_lines(run / "per_question_results.jsonl", rows)
    for name, fields in (
        ("per_question_results.csv", list(rows[0])),
        ("failure_analysis.csv", ["id", "language", "topic", "expected_action", "verdict",
                                  "primary", "secondary", "first_rank", "statement", "facts",
                                  "remedy", "human_review"]),
    ):  # fmt: skip
        with (run / name).open("w", encoding="utf-8-sig", newline="") as out:
            writer = csv.DictWriter(out, fields, extrasaction="ignore")
            writer.writeheader()
            for r in rows:
                writer.writerow({k: json.dumps(v, ensure_ascii=False)
                                 if isinstance(v, (list, dict)) else v
                                 for k, v in r.items()})  # fmt: skip
    for name in (*mapping["files"], "mapping_manifest.json"):  # The run is over. Keep one folder.
        if not (run / name).exists():
            shutil.copyfile(private / name, run / name)
    short = {k: aggregate["C_primary"][k] for k in ("questions", "provision_hit@5",
             "instrument_hit@5", "recall@10", "mrr")}  # fmt: skip
    print(json.dumps({"populations": populations, "primary": short,
                      "targets": {k: v["result"] for k, v in aggregate["targets"].items()}},
                     indent=1))  # fmt: skip
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
