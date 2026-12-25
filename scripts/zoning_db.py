"""Check, validate or import the Karachi zoning dataset. Reads data/karachi/zoning only.

Run with the backend's Python:
  python scripts/zoning_db.py check
  python scripts/zoning_db.py validate --report report.md --json report.json
  python scripts/zoning_db.py import

`import` writes to the local database. A hosted database needs CLAIMVERITAS_ENV and --target.
Exit codes: 0 fine, 1 refused or failed, 2 records quarantined or blocking findings.
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
sys.path.insert(0, str(BACKEND if BACKEND.is_dir() else ROOT))

from app.core.database import (  # noqa: E402
    DatabaseConfigError,
    confirm_change,
    database_engine,
    database_target,
)
from app.domains.karachi_property.zoning.importer import (  # noqa: E402
    DatasetError,
    import_dataset,
    load_dataset,
)
from app.domains.karachi_property.zoning.validation import (  # noqa: E402
    as_json,
    as_markdown,
    check_files,
    summary,
    validate,
)
from sqlalchemy.exc import SQLAlchemyError  # noqa: E402


def run_validate(args, loaded) -> int:
    findings = validate(loaded)
    if args.documents:
        findings += check_files(loaded.dataset, args.documents)
    if args.json:
        args.json.write_text(as_json(loaded, findings), encoding="utf-8", newline="\n")
    if args.report:
        args.report.write_text(as_markdown(loaded, findings), encoding="utf-8", newline="\n")
    totals = summary(findings)
    print(json.dumps({"version": loaded.dataset.version, **totals}, indent=2))
    for finding in findings:
        if finding.severity == "BLOCKING":
            print(f"BLOCKING {finding.id}: {finding.explanation}", file=sys.stderr)
    return 2 if totals["by_severity"]["BLOCKING"] else 0


def run(args) -> int:
    loaded = load_dataset(args.data)
    if args.action == "validate":
        return run_validate(args, loaded)
    for item in loaded.quarantined:
        print(json.dumps({"quarantined": vars(item)}), file=sys.stderr)
    if args.action == "check":
        result = {
            "version": loaded.dataset.version,
            "rules": len(loaded.dataset.rules),
            "roads": len(loaded.dataset.roads),
            "quarantined": len(loaded.quarantined),
        }
    else:
        target = database_target()
        confirm_change(target, args.target)
        print(f"Importing into {target}.", file=sys.stderr)
        engine = database_engine(target)
        try:
            result = import_dataset(engine, loaded, allow_quarantine=args.allow_quarantine)
        finally:
            engine.dispose()
    print(json.dumps(result, indent=2))
    return 2 if loaded.quarantined or result.get("blocking") else 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("action", choices=["check", "validate", "import"])
    parser.add_argument("--data", type=Path, default=ROOT / "data/karachi/zoning")
    parser.add_argument("--target", help="name the hosted environment that import may change")
    parser.add_argument(
        "--allow-quarantine",
        action="store_true",
        help="activate despite quarantined records or blocking findings",
    )
    parser.add_argument("--json", type=Path, help="validate: write the findings as JSON")
    parser.add_argument("--report", type=Path, help="validate: write a readable report")
    parser.add_argument(
        "--documents", type=Path, help="validate: folder of downloaded sources to fingerprint"
    )
    try:
        return run(parser.parse_args())
    except (DatasetError, DatabaseConfigError) as error:
        print(str(error), file=sys.stderr)
    except SQLAlchemyError as error:
        # Driver messages can contain connection details.
        print(f"Database error: {type(error).__name__}. Run the migration first.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
