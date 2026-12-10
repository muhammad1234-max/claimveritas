"""Verify one quotation against a pinned, stored section and print only checked output."""

import argparse
import json
import sys
from importlib import import_module

from corpus_db import ROOT, engine, snapshot_module, sqlalchemy

QuoteVerifier = import_module("app.verification.service").QuoteVerifier


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("section_id", help="Full stable G1 section ID")
    parser.add_argument("--text", help="Proposed quotation, or exact text accompanying offsets")
    parser.add_argument("--start", type=int)
    parser.add_argument("--end", type=int)
    args = parser.parse_args()
    proposal = args.text
    if args.start is not None or args.end is not None:
        proposal = {"start": args.start, "end": args.end}
        if args.text is not None:
            proposal["quote"] = args.text
    db = engine()
    try:
        with db.begin() as conn:
            conn.execute(sqlalchemy.text("SET TRANSACTION READ ONLY"))
            conn.execute(sqlalchemy.text("SET LOCAL statement_timeout='5s'"))
            verifier = QuoteVerifier(conn, snapshot_module.load_snapshot(ROOT / "data"))
            result = verifier.verify_quote(args.section_id, proposal)
            if result["verified"]:
                result = verifier.serialize(result)
            print(json.dumps(result, ensure_ascii=True))
            return 0 if result["verified"] else 1
    finally:
        db.dispose()


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, sqlalchemy.exc.SQLAlchemyError):
        sys.exit("Cannot check the pinned source or local database.")
