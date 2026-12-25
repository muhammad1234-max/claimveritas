"""What each provision may be used for. Six separate questions, answered without any score.

A strong match never lifts a limit: a weak scan stays out of the evidence however close it is.
"""

from dataclasses import asdict, dataclass

from ..legal_corpus import citations, validation
from ..legal_corpus.provenance import Corpus
from ..legal_corpus.schemas import AiUse, TextStatus

READ_WELL = {TextStatus.NATIVE_TEXT, TextStatus.VISUALLY_VERIFIED}
# Tables and whole pages can lose the link between a figure and its row or column.
NO_FIGURES = {"SCHEDULE", "SCHEDULE_ITEM", "PAGE"}


@dataclass(frozen=True)
class Eligibility:
    indexable: bool  # The words are in the search index.
    candidate: bool  # It may appear in a ranked result.
    context: bool  # It may support another provision.
    quotable: bool  # Its exact words may be quoted, outside any editor's note.
    numerical: bool  # Its figures may be used.
    user_evidence: bool  # It may be shown to a user as evidence, with its warnings.

    def as_dict(self) -> dict:
        return asdict(self)


NOTHING = Eligibility(False, False, False, False, False, False)


def assess(corpus: Corpus, provision) -> tuple[Eligibility, AiUse, TextStatus]:
    status = citations.text_status(corpus, provision)
    use = validation.ai_use(corpus, provision, status)
    if status == TextStatus.UNREADABLE or not corpus.original(provision.id).strip():
        return NOTHING, use, status
    mixed = "COLUMNS_MIXED" in provision.flags
    weak = status == TextStatus.REQUIRES_REVIEW or mixed
    elsewhere = use == AiUse.REFERENCE_ONLY  # Another territory, or not an official copy.
    well_read = status in READ_WELL
    return (
        Eligibility(
            indexable=True,
            candidate=not elsewhere,
            context=not weak and not elsewhere,
            quotable=well_read and not mixed and not elsewhere,
            numerical=well_read
            and not mixed
            and not elsewhere
            and provision.kind not in NO_FIGURES,
            user_evidence=not weak and not elsewhere,
        ),
        use,
        status,
    )


def citation_key(corpus: Corpus, provision) -> str:
    """One name for the same provision in every copy of a law, such as `srpo-1979:s15`.

    The part after "~" marks a second print of the same number in one file.
    """
    return f"{provision.instrument_id}:{provision.id.split(':', 1)[1].split('~')[0]}"
