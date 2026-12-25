"""The real corpus with the real model. Skipped where the private corpus or the model is absent.

It only reads. The other database tests build their own small corpus in a disposable database.
"""

import pytest
from sqlalchemy.exc import SQLAlchemyError

from app.core.database import DatabaseConfigError, database_engine
from app.domains.karachi_property.legal_corpus.sources import CorpusError
from app.domains.karachi_property.retrieval.evidence import PackageBuilder
from app.domains.karachi_property.retrieval.search import RetrievalConfig, open_retriever

pytestmark = [pytest.mark.database, pytest.mark.allow_hosts(["127.0.0.1", "::1"])]


@pytest.fixture(scope="module")
def builder():
    try:
        retriever = open_retriever(database_engine())
    except (CorpusError, DatabaseConfigError, SQLAlchemyError) as error:
        pytest.skip(f"No local index of the corpus: {type(error).__name__}")
    if retriever.embedder is None:
        pytest.skip("The embedding model is not on this computer")
    return PackageBuilder(retriever)


@pytest.mark.parametrize(
    ("question", "expected"),
    [
        ("section 15 Sindh Rented Premises Ordinance", "srpo-1979:s15"),
        ("How much can a landlord raise the rent each year?", "srpo-1979:s9"),
        ("kiraya har saal kitna barh sakta hai", "srpo-1979:s9"),
    ],
)
def test_known_questions_find_their_provision_with_a_checked_citation(builder, question, expected):
    package = builder.build(question, RetrievalConfig())
    keys = [p.citation_key for p in package.primary_provisions]
    assert expected in keys[:5]
    assert package.citation_records and all(p.citation.valid for p in package.primary_provisions)


def test_the_same_question_gives_the_same_order(builder):
    found = [
        [
            c.key
            for c in builder.retriever.search("Who pays for repairs?", RetrievalConfig()).candidates
        ]
        for _ in range(2)
    ]
    assert found[0] == found[1]
