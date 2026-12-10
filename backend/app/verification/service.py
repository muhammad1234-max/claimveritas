"""Resolve citations against the pinned document and original PostgreSQL section on every read."""

from sqlalchemy import text

from app.ingestion.storage import source_records
from app.verification.quotes import Reason, Rejection, match_quote


def _same_fields(actual, expected) -> bool:
    """Compare trusted shapes strictly, including JSON booleans versus integers."""
    if type(actual) is not type(expected):
        return False
    if isinstance(expected, dict):
        return actual.keys() == expected.keys() and all(
            _same_fields(actual[key], value) for key, value in expected.items()
        )
    if isinstance(expected, list):
        return len(actual) == len(expected) and all(
            _same_fields(a, e) for a, e in zip(actual, expected, strict=True)
        )
    return actual == expected


class QuoteVerifier:
    def __init__(self, connection, snapshot):
        # The caller supplies a trusted G1 load_snapshot result, never request metadata.
        records = source_records(snapshot)
        self.connection = connection
        self.document = records["documents"][0]
        self.sections = {s["id"]: s for s in records["sections"]}

    def _section(self, section_id):
        if not isinstance(section_id, str) or section_id not in self.sections:
            return Rejection(Reason.UNKNOWN_SECTION)
        row = (
            self.connection.execute(
                text("""
            SELECT s.id,s.document_id,s.canonical_label,s.raw_text,s.raw_sha256,
                   s.root_id,s.parent_id,s.root_start,s.root_end,s.source_url,s.source_anchor,
                   s.source_locator,s.source_order,s.kind,d.raw_sha256 AS corpus_sha256,
                   d.manifest_sha256,d.edition_type,d.publication_date,d.language,d.celex
            FROM sections s JOIN documents d ON d.id=s.document_id
            WHERE s.id=:sid AND d.id=:doc
        """),
                {"sid": section_id, "doc": self.document["id"]},
            )
            .mappings()
            .one_or_none()
        )
        if row is None:
            return Rejection(Reason.UNKNOWN_SECTION)
        expected = self.sections[section_id]
        for key, value in row.items():
            if key == "corpus_sha256":
                pinned = self.document["raw_sha256"]
            elif key in expected:
                pinned = expected[key]
            else:
                pinned = self.document[key]
            if not _same_fields(value, pinned):
                return Rejection(Reason.SOURCE_MISMATCH)
        return row

    def verify_quote(self, section_id: str, candidate_text_or_span: object) -> dict:
        """Return a freshly extracted citation or a typed reason with no proposed wording."""
        row = self._section(section_id)
        if isinstance(row, Rejection):
            return row.payload()
        return self._verify(row, candidate_text_or_span)

    @staticmethod
    def _verify(row, proposal):
        match = match_quote(row["raw_text"], proposal)
        if isinstance(match, Rejection):
            return match.payload()
        return {
            "verified": True,
            "document_version": row["document_id"],
            "canonical_section_id": row["id"],
            "canonical_label": row["canonical_label"],
            "section_sha256": row["raw_sha256"],
            "corpus_sha256": row["corpus_sha256"],
            "celex": row["celex"],
            "edition_type": row["edition_type"],
            "publication_date": row["publication_date"].isoformat(),
            "language": row["language"],
            "source_url": row["source_url"],
            "source_anchor": row["source_anchor"],
            "source_locator": list(row["source_locator"]),
            "root_id": row["root_id"],
            "root_start": row["root_start"] + match.start,
            "root_end": row["root_start"] + match.end,
            "quote": match.quote,
            "start": match.start,
            "end": match.end,
        }

    def verify_hit(self, hit: dict, proposal: object) -> dict:
        """Accept a G3 SQL-backed result. Retrieve authoritative text independently."""
        if not isinstance(hit, dict) or not isinstance(hit.get("section"), dict):
            return Rejection(Reason.MALFORMED).payload()
        row = self._section(hit.get("section_id"))
        if isinstance(row, Rejection):
            return row.payload()
        expected = self.sections[row["id"]]
        for key in expected.keys() - {"parser_metadata"}:
            if key not in hit["section"] or not _same_fields(hit["section"][key], row[key]):
                return Rejection(Reason.SOURCE_MISMATCH).payload()
        return self._verify(row, proposal)

    def serialize(self, citation: object) -> dict:
        """Treat stored/transported evidence as untrusted. Rebuild every public field."""
        if not isinstance(citation, dict) or citation.get("verified") is not True:
            return Rejection(Reason.STALE_CITATION).payload()
        current = self.verify_quote(
            citation.get("canonical_section_id"),
            {key: citation.get(key) for key in ("start", "end", "quote")},
        )
        if not current["verified"] or not _same_fields(citation, current):
            return Rejection(Reason.STALE_CITATION).payload()
        return current
