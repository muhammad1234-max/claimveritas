"""Local integration probes with real G3/G4 tools and controlled mock assessments."""

import argparse
import json
import time
import urllib.request
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
QUERY = "technical documentation prepared before placing a system on the market"
CASES = [
    ("supported", "Technical documentation must be prepared before market placement.", "SUPPORTED"),
    (
        "contradicted",
        "Technical documentation may always be prepared after market placement.",
        "CONTRADICTED",
    ),
    ("linked", QUERY, "SUPPORTED"),
    ("review", "The requirements have uncertain applicability to my system.", "NEEDS_REVIEW"),
    ("insufficient", "The corpus establishes a worldwide tax rate.", "INSUFFICIENT_EVIDENCE"),
    ("retry_success", QUERY, "SUPPORTED"),
    ("retry_abstain", QUERY, "INSUFFICIENT_EVIDENCE"),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="http://localhost:3000")
    parser.add_argument("--output", type=Path, default=ROOT / "artifacts/g7-smoke.json")
    parser.add_argument("--reload", action="store_true")
    args = parser.parse_args()
    if args.base not in {"http://localhost:3000", "http://127.0.0.1:3000"}:
        raise ValueError("Only the local development frontend is allowed.")
    sections = {
        s["id"]: s
        for s in json.loads((ROOT / "data/parsed/sections.json").read_text(encoding="utf-8"))
    }

    def api(path, body=None):
        request = urllib.request.Request(
            args.base + "/api/v1/" + path,
            data=None if body is None else json.dumps(body).encode(),
            headers={"Content-Type": "application/json", "Origin": args.base},
        )
        with urllib.request.urlopen(request, timeout=125) as response:
            return json.load(response)

    if args.reload:
        saved = json.loads(args.output.read_text(encoding="utf-8"))
        for entry in saved:
            assert api("runs/" + entry["run"]["run_id"]) == entry["run"]
        print(f"Restart persistence passed for {len(saved)} complete runs and their reviews.")
        return
    assert api("ready")["status"] == "ok"
    records = []
    for scenario, statement, verdict in CASES + [
        ("supported", QUERY + "\nA quality management system is required.", "SUPPORTED")
    ]:
        body = dict(text=statement, mock_scenario=scenario, request_id=str(uuid4()))
        start = time.perf_counter()
        run = api("verify", body)
        elapsed = time.perf_counter() - start
        assert run["status"] == "completed", run
        assert run["model_id"] == "offline-scripted-mock"
        assert all(r["machine_verdict"] == verdict for r in run["atomic_results"])
        assert len(run["atomic_results"]) == (2 if "\n" in statement else 1)
        assert any(e["operation"] == "hybrid_search" and e["status"] == "ok" for e in run["trace"])
        for result in run["atomic_results"]:
            assert result["retry_count"] <= 1
            if scenario in {"insufficient", "retry_success", "retry_abstain"}:
                assert result["retry_count"] == 1
            for evidence in result["evidence"]:
                section = sections[evidence["canonical_section_id"]]
                assert evidence["quote"] == section["raw_text"][evidence["start"] : evidence["end"]]
                assert evidence["verified"] and evidence["retrieval_method"] != "fixture"
                assert sum(s["kind"] == "reference" for s in evidence["retrieval_path"]) <= 2
            attempt = result["workflow_metadata"]["attempts"][0]["references"]
            assert attempt["trusted_occurrences"] == 12
            assert attempt["excluded_unreviewed_occurrences"] == 112
            assert attempt["excluded_unresolved_diagnostics"] == 57
        if scenario == "linked":
            assert any(e["retrieval_path"] for e in run["atomic_results"][0]["evidence"])
        assert api("verify", body) == run  # same request ID, zero duplicate execution
        result = run["atomic_results"][0]
        api(
            "results/" + result["result_id"] + "/reviews",
            {"final_verdict": "NEEDS_REVIEW", "note": "G7 operational smoke review."},
        )
        saved = api("runs/" + run["run_id"])
        assert saved["atomic_results"][0]["machine_verdict"] == verdict
        assert (
            saved["atomic_results"][0]["review_decision"]["note"] == "G7 operational smoke review."
        )
        records.append({"scenario": scenario, "http_seconds": elapsed, "run": saved})
        print(f"{scenario}: {verdict}, {elapsed:.3f}s, run={run['run_id']}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(records, ensure_ascii=True, indent=2) + "\n", encoding="utf-8"
    )
    print("Eight integrated workflow, quote, retry, review and idempotency probes passed.")


if __name__ == "__main__":
    main()
