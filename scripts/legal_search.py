"""Search the local legal corpus. It finds provisions and never writes an answer.

legal_search.py search --query "Can I be removed from a rented shop?"
legal_search.py search --query "Section 15 Sindh Rented Premises Ordinance" --mode exact
legal_search.py search --query "..." --json package.json
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT / "scripts"))

from app.core.database import DatabaseConfigError  # noqa: E402
from app.domains.karachi_property.legal_corpus.sources import CorpusError  # noqa: E402
from app.domains.karachi_property.retrieval.evidence import PackageBuilder  # noqa: E402
from app.domains.karachi_property.retrieval.search import (  # noqa: E402
    MODES,
    RetrievalConfig,
    open_retriever,
    with_changes,
)
from legal_index import local_engine  # noqa: E402


def show(package) -> None:
    print(f"\n{package.query}")
    print(f"Coverage: {package.coverage_status.status.value}")
    for reason in package.coverage_status.reasons:
        print(f"  {reason}")
    parts = (
        ("Provisions", package.primary_provisions),
        ("Judgments", package.judicial_material),
        ("Exceptions and limits", package.exceptions),
        ("Definitions", package.definitions),
        ("Other provisions they refer to", package.related_provisions),
    )
    for title, provisions in parts:
        if provisions:
            print(f"\n{title}")
        for p in provisions:
            print(f"  {p.label} (page {p.pdf_page}, {p.text_class}) [{p.provision_id}]")
            print(f"    {p.retrieval.why}")
            words = " ".join(s.text for s in p.segments)[:300].replace("\n", " ")
            print(f"    {words}")
            for warning in p.warnings:
                print(f"    ! {warning}")
    for title, lines in (
        ("Warnings", package.coverage_status.warnings),
        ("Missing", package.missing_information),
        ("Limits of the sources", package.source_limitations),
    ):
        if lines:
            print(f"\n{title}")
            print("\n".join(f"  {line}" for line in lines))
    print(f"\nTime in milliseconds: {package.timing}")


def search(args) -> int:
    changes = {"mode": args.mode, "references": not args.no_references, "top_k": args.top}
    if args.rerank:
        changes["rerank"] = True
    config = with_changes(RetrievalConfig(), changes)
    builder = PackageBuilder(open_retriever(local_engine(), reranker=config.rerank))
    package = builder.build(args.query, config)
    if args.json:
        Path(args.json).write_text(
            json.dumps(package.model_dump(mode="json"), ensure_ascii=False, indent=1),
            encoding="utf-8",
        )
        print(f"Saved to {args.json}. It holds source text, so keep it out of Git.")
    else:
        show(package)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    commands = parser.add_subparsers(required=True)
    command = commands.add_parser("search")
    command.add_argument("--query", required=True)
    command.add_argument("--mode", choices=MODES, default="hybrid")
    command.add_argument("--top", type=int, default=10)
    command.add_argument("--rerank", action="store_true")
    command.add_argument("--no-references", action="store_true")
    command.add_argument("--json", help="write the whole evidence package to this file")
    command.set_defaults(run=search)
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        return args.run(args)
    except (CorpusError, DatabaseConfigError) as error:
        print(f"{type(error).__name__}: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
