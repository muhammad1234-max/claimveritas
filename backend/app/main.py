"""ClaimVeritas HTTP application: printed Karachi property rules, with their sources."""

import logging
from contextlib import asynccontextmanager
from functools import lru_cache

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from app.api.dev_retrieval import dev_retrieval_router, explorer_enabled
from app.api.domain_routes import domain_router
from app.api.schemas import StatusResponse
from app.core.database import database_engine, database_target
from app.domains.registry import get_domain

logger = logging.getLogger(__name__)
ERRORS = {
    404: ("NOT_FOUND", "Route not found."),
    405: ("METHOD_NOT_ALLOWED", "Method not allowed."),
    422: ("INVALID_INPUT", "Check input type, length and required fields."),
    429: ("CAPACITY_LIMIT", "Too many checks right now. Wait a minute, then try again."),
}
DETAILS = {
    "ZONING_RECORD_NOT_FOUND": "No zoning record has that identifier.",
    "ZONING_DATA_UNAVAILABLE": (
        "Zoning data unavailable. Start the database, apply migrations "
        "and run scripts/zoning_db.py import."
    ),
    "RETRIEVAL_UNAVAILABLE": (
        "The local search index is unavailable. Run scripts/legal_index.py build, "
        "or choose a search that needs no model."
    ),
}


@lru_cache
def zoning_service():
    return get_domain("karachi_property").service("zoning", database_engine())


@lru_cache
def retrieval_explorer():
    """Loaded on the first request of the local explorer, because the models are large."""
    from app.domains.karachi_property.retrieval.explorer import Explorer

    return Explorer(database_engine())


def error(status, code, message, headers=None) -> JSONResponse:
    return JSONResponse(
        status_code=status,
        headers=headers,
        content={"error": {"code": code, "message": message}},
    )


def create_app(zoning_factory=zoning_service, check_config=None, explorer_factory=None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        # A missing or unsafe database setting stops the server here, with a plain message.
        if check_config:
            logger.info("Using %s", check_config())
        yield

    app = FastAPI(title="ClaimVeritas", version="0.3.0", debug=False, lifespan=lifespan)

    @app.exception_handler(RequestValidationError)
    async def invalid_input(_request: Request, _exc: RequestValidationError) -> JSONResponse:
        # Pydantic errors may contain submitted text. Do not echo them.
        return error(422, *ERRORS[422])

    @app.exception_handler(HTTPException)
    async def http_error(_request: Request, exc: HTTPException) -> JSONResponse:
        code, message = ERRORS.get(
            exc.status_code, ("INTERNAL_ERROR", "The request could not be completed.")
        )
        return error(exc.status_code, code, DETAILS.get(exc.detail, message), exc.headers)

    @app.exception_handler(Exception)
    async def internal_error(_request: Request, exc: Exception) -> JSONResponse:
        # Do not log payloads or exception messages.
        logger.error("Unhandled application error: %s", type(exc).__name__)
        return error(500, "INTERNAL_ERROR", "The request could not be completed.")

    @app.get("/api/v1/health", response_model=StatusResponse)
    def health() -> StatusResponse:
        """Liveness only. /ready also checks the database and the dataset."""
        return StatusResponse()

    app.include_router(domain_router(zoning_factory))
    if explorer_factory:
        app.include_router(dev_retrieval_router(explorer_factory))
    return app


app = create_app(
    check_config=database_target,
    explorer_factory=retrieval_explorer if explorer_enabled() else None,
)
