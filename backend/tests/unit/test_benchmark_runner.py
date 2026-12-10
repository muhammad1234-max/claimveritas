"""Gold gates, model-input projection and interruption without provider access."""

import json
from copy import deepcopy

import pytest

from app.core.budget import BudgetDenied
from app.core.groq_diagnostic_trial import _write_exclusive
from app.core.openai_session import SessionStore
from app.evaluation.runner import LocalAPI, execute_batch, prepare_batch
from tests.application_support import authorize_fake
from tests.evaluation_support import candidates
from tests.g2_support import ROOT


def prepared():
    dataset = candidates()
    policy = prepare_batch(
        ROOT,
        dataset,
        ["CV-11"],
        mode="offline_fake_application",
        max_micro_usd=200000,
        max_run_micro_usd=200000,
        max_requests=26,
        max_tokens=100000,
        max_run_tokens=100000,
    )
    store = SessionStore(ROOT, policy.session_id)
    authorize_fake(store)
    return dataset, store


def test_real_benchmark_blocks_unfrozen_gold():
    with pytest.raises(ValueError, match="human-adjudicated"):
        prepare_batch(
            ROOT,
            candidates(),
            ["CV-01"],
            max_micro_usd=1000000,
            max_run_micro_usd=300000,
            max_requests=26,
            max_tokens=100000,
            max_run_tokens=100000,
        )


@pytest.mark.parametrize(
    "base",
    [
        "https://api.openai.com",
        "http://example.com",
        "http://user:pass@localhost:8000",
        "http://localhost:8000/verify",
    ],
)
def test_benchmark_client_is_local_only(base):
    with pytest.raises(ValueError):
        LocalAPI(base)


def test_interrupted_post_is_never_repeated_and_gold_never_sent():
    dataset, store = prepared()
    posts = []

    def api(method, path, body=None):
        if path == "mode":
            return dict(inference_mode="openai", transport="fake_https")
        if method == "POST":
            posts.append(body)
            assert set(body) == {"text", "request_id", "inference_mode"}
            assert body["text"] == dataset["cases"][10]["claim"]
            raise TimeoutError()
        raise ValueError("Run not admitted")

    def probe(claim):
        return dict(query=claim, source_sha256=dataset["source_sha256"], initial_top5=[])

    with pytest.raises(BudgetDenied, match="read back only"):
        execute_batch(ROOT, dataset, store, api, probe, lambda e: False)
    with pytest.raises(ValueError, match="not admitted"):
        execute_batch(ROOT, dataset, store, api, probe, lambda e: False)
    assert len(posts) == 1
    failure = store.directory / "benchmark-records/CV-11-client-failure.json"
    assert json.loads(failure.read_text())["error"] == "submission_unknown_do_not_redispatch"


def test_dataset_or_batch_mutation_rejected_before_dispatch():
    dataset, store = prepared()
    changed = deepcopy(dataset)
    changed["cases"][0]["claim"] += " changed"
    with pytest.raises(BudgetDenied):
        execute_batch(ROOT, changed, store, lambda *a: pytest.fail("API called"), None, None)
    _write_exclusive(store.directory / "stopped.json", dict(category="provider_timeout"))
    with pytest.raises(BudgetDenied):
        store.verify()
