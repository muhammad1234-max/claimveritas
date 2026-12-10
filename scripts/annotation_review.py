"""Read-only human annotation helper: local source browsing, G4 spans and form checks.

Never invokes a provider, reads credentials, writes annotations or opens a database.
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.ingestion.snapshot import load_snapshot  # noqa: E402
from app.verification.quotes import Rejection, match_quote  # noqa: E402

ROLES = ("reviewer_a", "reviewer_b", "adjudicator")


def check_form(dataset, snapshot, form, role, *, blank=False):
    from app.evaluation.annotations import template, validate_form

    if blank:
        if form != template(dataset, role):
            raise ValueError("Not an untouched blank template; use completed-form validation")
        return dict(valid=True, state="blank_template_only_not_human_gold", role=role, cases=20)
    validate_form(dataset, form, role, snapshot)
    return dict(valid=True, state="individual_form_valid_not_final_freeze", role=role, cases=20)


def source_view(snapshot, section_id, *, start=None, end=None, text=None):
    sections = {s["id"]: s for s in snapshot["sections"]}
    if section_id not in sections:
        raise ValueError("Unknown full stable section ID")
    section = sections[section_id]
    result = dict(
        scope="local_frozen_source_not_database_citation",
        section_id=section_id,
        document_id=section["document_version"],
        source_sha256=snapshot["manifest"]["raw_sha256"],
        section_sha256=section["raw_sha256"],
        source_url=section["source_url"],
        source_locator=section["source_locator"],
        code_points=len(section["raw_text"]),
    )
    if start is None and end is None and text is None:
        return dict(result, raw_text=section["raw_text"])
    if start is not None or end is not None:
        proposal = dict(start=start, end=end)
        if text is not None:
            proposal["quote"] = text
    else:
        proposal = text
    match = match_quote(section["raw_text"], proposal)
    if isinstance(match, Rejection):
        raise ValueError("G4 source-span check rejected: " + match.reason.value)
    assert section["raw_text"][match.start : match.end] == match.quote
    return dict(
        result,
        matched_original_slice=True,
        start=match.start,
        end=match.end,
        quote=match.quote,
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=ROOT / "evaluation/candidates.json")
    commands = parser.add_subparsers(dest="command", required=True)
    listing = commands.add_parser("sections", help="Neutral corpus index, never proposed evidence")
    listing.add_argument("--contains", help="Case-insensitive literal search over full source text")
    source = commands.add_parser("source", help="Complete original section or G4-checked span")
    source.add_argument("section_id")
    source.add_argument("--start", type=int)
    source.add_argument("--end", type=int)
    source.add_argument("--text")
    check = commands.add_parser("check", help="Validate one form without changing it")
    check.add_argument("role", choices=ROLES)
    check.add_argument("form", type=Path)
    check.add_argument("--blank", action="store_true", help="Check template only, never human gold")
    args = parser.parse_args(argv)
    try:
        snapshot = load_snapshot(ROOT / "data")
        if args.command == "check":
            from app.evaluation.benchmark import validate

            dataset = json.loads(args.dataset.read_text(encoding="utf-8-sig"))
            validate(dataset, {s["id"]: s for s in snapshot["sections"]})
            if dataset["source_sha256"] != snapshot["manifest"]["raw_sha256"]:
                raise ValueError("Dataset/source checksum mismatch")
            form = json.loads(args.form.read_text(encoding="utf-8-sig"))
            result = check_form(dataset, snapshot, form, args.role, blank=args.blank)
        elif args.command == "source":
            result = source_view(
                snapshot, args.section_id, start=args.start, end=args.end, text=args.text
            )
        else:
            needle = args.contains.casefold() if args.contains is not None else None
            result = dict(
                scope="neutral_full_corpus_index_not_gold_or_retrieval_ranking",
                sections=[
                    dict(
                        section_id=s["id"],
                        parent_label=s["parent_label"],
                        code_points=len(s["raw_text"]),
                    )
                    for s in snapshot["sections"]
                    if needle is None or needle in s["raw_text"].casefold()
                ],
            )
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as exc:
        # No raw rejected annotation, file content or exception traceback is exported.
        detail = str(exc) if type(exc) is ValueError else "Malformed or unavailable local input"
        print(json.dumps(dict(valid=False, error="annotation_check_failed", detail=detail)))
        return 1
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
