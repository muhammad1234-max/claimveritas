from concurrent.futures import ThreadPoolExecutor

import pytest

from app.core.budget import BudgetDenied, CallBudget
from app.core.config import Settings


def enabled_settings(**overrides):
    values = dict(
        live_llm_enabled=True,
        llm_provider="synthetic-test-provider",
        llm_model="mock-only",
        llm_api_key="not-a-real-key",
        llm_max_calls=2,
        llm_max_total_tokens=100,
        llm_max_tokens_per_call=60,
    )
    values.update(overrides)
    return Settings(_env_file=None, **values)


def test_live_disabled_by_default():
    with pytest.raises(BudgetDenied, match="disabled"):
        CallBudget(Settings(_env_file=None, live_llm_enabled=False)).reserve(1)


@pytest.mark.parametrize("tokens", [0, -1, 61])
def test_per_call_cap(tokens):
    guard = CallBudget(enabled_settings())
    with pytest.raises(BudgetDenied):
        guard.reserve(tokens)
    assert guard.calls == guard.reserved_tokens == 0


def test_reservations_count_attempts_and_total_tokens():
    guard = CallBudget(enabled_settings())
    guard.reserve(60)
    with pytest.raises(BudgetDenied, match="Total token"):
        guard.reserve(41)
    guard.reserve(40)
    assert (guard.calls, guard.reserved_tokens) == (2, 100)
    with pytest.raises(BudgetDenied, match="Call budget"):
        guard.reserve(1)


def test_missing_provider_configuration():
    with pytest.raises(BudgetDenied, match="configured"):
        CallBudget(enabled_settings(llm_provider="")).reserve(1)


def test_reservations_are_atomic():
    guard = CallBudget(enabled_settings(llm_max_calls=1))

    def attempt(_):
        try:
            guard.reserve(1)
            return True
        except BudgetDenied:
            return False

    with ThreadPoolExecutor(max_workers=8) as executor:
        assert sum(executor.map(attempt, range(20))) == 1
    assert guard.calls == 1


def test_settings_redact_secrets():
    settings = enabled_settings()
    assert "not-a-real-key" not in repr(settings)
