"""The Phase 1B corpus with what retrieval needs on top: notes and eligibility."""

from dataclasses import dataclass
from functools import cached_property

from ..legal_corpus.provenance import Corpus
from ..legal_corpus.sources import read_json, rows_of
from .eligibility import assess


@dataclass
class RetrievalCorpus(Corpus):
    def _table(self, *path) -> list[dict]:
        file = self.data.joinpath(*path)
        return rows_of(read_json(file)) if file.exists() else []

    @cached_property
    def note_rows(self) -> list[dict]:
        return self._table("amendments", "footnotes.json")

    @cached_property
    def operations(self) -> list[dict]:
        return self._table("amendments", "operations.json")

    @cached_property
    def edges(self) -> list[dict]:
        return self._table("references", "cross_references.json")

    @cached_property
    def notes(self) -> dict[str, list[tuple[int, int]]]:
        """Editors' notes by document, as spans of the stored text."""
        found: dict[str, list[tuple[int, int]]] = {}
        for row in self.note_rows:
            document = row["id"].split(">")[0]
            found.setdefault(document, []).append((row["start"], row["end"]))
        return found

    @cached_property
    def assessed(self) -> dict:
        return {name: assess(self, item) for name, item in self.provisions.items()}

    @cached_property
    def eligibility(self) -> dict:
        return {name: row[0] for name, row in self.assessed.items()}
