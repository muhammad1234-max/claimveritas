"""Public, read-only routes for the domain list and the Karachi zoning lookup.

Lookups are not stored or logged, and use no language model.
"""

import logging
import math
import re
import time
from collections import deque
from collections.abc import Callable
from threading import Lock

from fastapi import APIRouter, HTTPException, Response
from sqlalchemy.exc import SQLAlchemyError

from app.api.schemas import ErrorResponse, StatusResponse
from app.domains.karachi_property.schemas import (
    DomainsResponse,
    DomainView,
    LookupRequest,
    LookupResponse,
    OptionsResponse,
    RuleView,
    SourceResponse,
    SourcesResponse,
)
from app.domains.karachi_property.zoning.repository import ZoningDataUnavailable
from app.domains.registry import list_domains

logger = logging.getLogger(__name__)
IDENTIFIER = re.compile(r"[a-z0-9.-]{1,80}")
LOOKUPS_PER_MINUTE = 240


class LookupLimit:
    """One limit for the whole process. The web proxy hides client addresses, and the
    forwarded ones can be forged, so a per-visitor limit would not be reliable here."""

    def __init__(self, limit: int = LOOKUPS_PER_MINUTE, window: float = 60, clock=time.monotonic):
        self.limit, self.window, self.clock = limit, window, clock
        self._times: deque[float] = deque()
        self._lock = Lock()

    def take(self) -> None:
        with self._lock:
            now = self.clock()
            while self._times and now - self._times[0] >= self.window:
                self._times.popleft()
            if len(self._times) >= self.limit:
                wait = max(1, math.ceil(self.window - (now - self._times[0])))
                raise HTTPException(
                    429, detail="ZONING_RATE_LIMIT", headers={"Retry-After": str(wait)}
                )
            self._times.append(now)


def domain_router(zoning_factory: Callable, limit: LookupLimit | None = None) -> APIRouter:
    router = APIRouter(prefix="/api/v1")
    limit = limit or LookupLimit()
    errors = {status: {"model": ErrorResponse} for status in (404, 422, 429, 500, 503)}

    def call(action):
        try:
            return action(zoning_factory())
        except (SQLAlchemyError, ZoningDataUnavailable) as error:
            logger.warning("Zoning data unavailable: %s", type(error).__name__)
            raise HTTPException(503, detail="ZONING_DATA_UNAVAILABLE") from None

    def found(identifier, action):
        result = call(action) if IDENTIFIER.fullmatch(identifier) else None
        if result is None:
            raise HTTPException(404, detail="ZONING_RECORD_NOT_FOUND")
        return result

    @router.get("/ready", response_model=StatusResponse, responses={503: {"model": ErrorResponse}})
    def ready() -> StatusResponse:
        """Ready once the database answers and a dataset is active."""
        call(lambda service: service.dataset())
        return StatusResponse()

    @router.get("/domains", response_model=DomainsResponse, tags=["domains"])
    def domains() -> DomainsResponse:
        return DomainsResponse(
            domains=[
                DomainView(
                    identifier=item.identifier,
                    display_name=item.display_name,
                    jurisdiction=item.jurisdiction,
                    description=item.description,
                    source_types=list(item.source_types),
                    capabilities=list(item.capabilities),
                    sources=[vars(source) for source in item.sources],
                )
                for item in list_domains()
            ]
        )

    @router.get(
        "/karachi/zoning/options",
        response_model=OptionsResponse,
        responses=errors,
        tags=["karachi zoning"],
    )
    def options() -> OptionsResponse:
        return call(lambda service: service.options())

    @router.post(
        "/karachi/zoning/lookup",
        response_model=LookupResponse,
        responses=errors,
        tags=["karachi zoning"],
    )
    def lookup(body: LookupRequest, response: Response) -> LookupResponse:
        """Match printed rules to the answers given. This never approves a plot or a plan."""
        limit.take()
        response.headers["Cache-Control"] = "no-store"
        return call(lambda service: service.lookup(body))

    @router.get(
        "/karachi/zoning/rules/{rule_id}",
        response_model=RuleView,
        responses=errors,
        tags=["karachi zoning"],
    )
    def rule(rule_id: str) -> RuleView:
        return found(rule_id, lambda service: service.rule(rule_id))

    @router.get(
        "/karachi/zoning/sources",
        response_model=SourcesResponse,
        responses=errors,
        tags=["karachi zoning"],
    )
    def sources() -> SourcesResponse:
        """What the rules come from, and what is still unclear or missing."""
        return call(lambda service: service.sources())

    @router.get(
        "/karachi/zoning/sources/{source_id}",
        response_model=SourceResponse,
        responses=errors,
        tags=["karachi zoning"],
    )
    def source(source_id: str) -> SourceResponse:
        return found(source_id, lambda service: service.source(source_id))

    return router
