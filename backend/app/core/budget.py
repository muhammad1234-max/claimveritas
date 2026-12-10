"""Process-local reservation guard; no hosted transport is implemented in G0.

Reserve the input + maximum output token bound before a call, including attempts
that fail. A future live adapter must use a persistent project-wide ledger as well.
This guard is not a dollar-spend meter or authorization to enable paid usage.
"""

import logging
from threading import Lock

from app.core.config import Settings

logger = logging.getLogger(__name__)


class BudgetDenied(RuntimeError):
    """A hosted request is disabled, unconfigured or beyond its allocation."""


class CallBudget:
    def __init__(self, settings: Settings, *, offline: bool = False) -> None:
        self.settings = settings
        self.offline = offline
        self.calls = 0
        self.reserved_tokens = 0
        self._lock = Lock()
        self.request_lock = Lock()

    def reserve(self, token_bound: int) -> None:
        settings = self.settings
        with self._lock:
            if not self.offline and not settings.live_llm_enabled:
                raise BudgetDenied("Live model calls are disabled.")
            if not (
                settings.llm_provider
                and settings.llm_model
                and (self.offline or settings.provider_key().get_secret_value())
            ):
                raise BudgetDenied("Provider, model and credentials must be configured.")
            if not 0 < token_bound <= settings.llm_max_tokens_per_call:
                raise BudgetDenied("Per-call token limit exceeded.")
            if self.calls >= settings.llm_max_calls:
                raise BudgetDenied("Call budget exhausted.")
            if self.reserved_tokens + token_bound > settings.llm_max_total_tokens:
                raise BudgetDenied("Total token budget exhausted.")
            self.calls += 1
            self.reserved_tokens += token_bound
            logger.info(
                "llm_budget_reserved calls=%d reserved_tokens=%d",
                self.calls,
                self.reserved_tokens,
            )
