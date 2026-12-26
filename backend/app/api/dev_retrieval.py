"""Routes for the local retrieval explorer. They exist only on a developer's own computer.

The corpus holds source files whose terms do not allow a copy for everybody, so these routes are
added only when `CLAIMVERITAS_DEV_RETRIEVAL=1` is set, the database is a local one, and they
answer only to the same computer. There is no listing and no export: a provision can be opened
only after a search found it.
"""

import ipaddress
import logging
import os
from collections import OrderedDict
from collections.abc import Callable, Mapping
from threading import Lock
from typing import Literal

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.exc import SQLAlchemyError

from app.api.schemas import ErrorResponse
from app.core.database import DatabaseConfigError, database_target
from app.domains.karachi_property.legal_corpus.sources import CorpusError

logger = logging.getLogger(__name__)
SWITCH = "CLAIMVERITAS_DEV_RETRIEVAL"
REMEMBERED = 500


def explorer_enabled(environ: Mapping[str, str] | None = None) -> bool:
    environ = os.environ if environ is None else environ
    if environ.get(SWITCH, "").strip() != "1":
        return False
    try:
        return not database_target(environ).hosted
    except DatabaseConfigError:
        return False


class SearchRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    query: str = Field(min_length=1, max_length=1000)
    system: Literal["phase_2a", "improved", "signals", "laws_in_parallel", "planner"] = "phase_2a"
    mode: Literal["exact", "lexical", "semantic", "hybrid"] = "hybrid"
    top_k: int = Field(10, ge=1, le=20)
    lexical_limit: int = Field(50, ge=5, le=100)
    semantic_limit: int = Field(50, ge=5, le=100)
    rerank: bool = False
    references: bool = True
    reference_hops: int = Field(1, ge=1, le=2)


def local_only(request: Request) -> None:
    """Refuse other computers, also when a proxy on this computer forwards them."""
    try:
        loopback = ipaddress.ip_address(request.client.host).is_loopback
    except (AttributeError, ValueError):
        loopback = False
    if not loopback:
        raise HTTPException(404)


def dev_retrieval_router(builder_factory: Callable) -> APIRouter:
    router = APIRouter(
        prefix="/api/v1/dev/retrieval",
        include_in_schema=False,
        responses={503: {"model": ErrorResponse}},
    )
    seen: OrderedDict[str, None] = OrderedDict()
    lock = Lock()  # One model, one search at a time.

    def builder():
        try:
            return builder_factory()
        except (CorpusError, SQLAlchemyError) as error:
            logger.warning("Retrieval index unavailable: %s", type(error).__name__)
            raise HTTPException(503, detail="RETRIEVAL_UNAVAILABLE") from None

    @router.get("/status")
    def status(request: Request) -> dict:
        local_only(request)
        return builder().status()

    @router.post("/search")
    def search(body: SearchRequest, request: Request) -> dict:
        local_only(request)
        explorer = builder()
        with lock:
            try:
                package = explorer.search(body.query, body.model_dump(exclude={"query"}))
            except (CorpusError, SQLAlchemyError) as error:
                logger.warning("Retrieval search failed: %s", type(error).__name__)
                raise HTTPException(503, detail="RETRIEVAL_UNAVAILABLE") from None
            for record in package["citation_records"]:
                seen[record["provision_id"]] = None
                seen.move_to_end(record["provision_id"])
            while len(seen) > REMEMBERED:
                seen.popitem(last=False)
        return package

    @router.get("/provisions/{provision_id:path}")
    def provision(provision_id: str, request: Request) -> dict:
        local_only(request)
        if provision_id not in seen:
            raise HTTPException(404)
        found = builder().inspect(provision_id)
        if found is None:
            raise HTTPException(404)
        return found

    return router
