"""Integrated offline ClaimVeritas HTTP application with source-checked evidence."""

import logging
from functools import lru_cache
from uuid import UUID

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import create_engine
from starlette.exceptions import HTTPException

from app.api.application import ApplicationService
from app.api.presentation import PresentationResponse, load_presentation
from app.api.schemas import (
    ErrorResponse,
    EvidenceSpan,
    HealthResponse,
    ReviewDecision,
    ReviewRequest,
    RunResponse,
    VerifyRequest,
)
from app.core.config import Settings

logger = logging.getLogger(__name__)


@lru_cache
def demo_service():
    engine = create_engine(
        Settings().database_url.get_secret_value(),
        connect_args={"connect_timeout": 5},
        hide_parameters=True,
    )
    return ApplicationService(engine)


def create_app(service_factory=demo_service) -> FastAPI:
    application_logger = logging.getLogger("app")
    if not application_logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(levelname)s %(name)s %(message)s"))
        application_logger.addHandler(handler)
    application_logger.setLevel(logging.INFO)
    app = FastAPI(title="ClaimVeritas", version="0.1.0", debug=False)

    @app.exception_handler(RequestValidationError)
    async def invalid_input(_request: Request, _exc: RequestValidationError) -> JSONResponse:
        # Pydantic errors may contain submitted text. Do not echo them.
        return JSONResponse(
            status_code=422,
            content={
                "error": {
                    "code": "INVALID_INPUT",
                    "message": "Check input type, length and required fields.",
                }
            },
        )

    @app.exception_handler(HTTPException)
    async def http_error(_request: Request, exc: HTTPException) -> JSONResponse:
        code, message = {
            404: ("NOT_FOUND", "Route not found."),
            405: ("METHOD_NOT_ALLOWED", "Method not allowed."),
            501: ("NOT_IMPLEMENTED", "Available in a later goal."),
            503: ("INTERNAL_ERROR", "Local data is unavailable. Check database readiness."),
            403: ("INVALID_INPUT", "This write is disabled or lacks local owner authorization."),
            422: ("INVALID_INPUT", "Use at most five nonempty lines."),
            409: ("INVALID_INPUT", "Request ID already belongs to a different submission."),
        }.get(exc.status_code, ("INTERNAL_ERROR", "The request could not be completed."))
        remedies = {
            "ACCOUNTING_UNAVAILABLE": "Accounting unavailable in this deployment.",
            "CORPUS_UNAVAILABLE": (
                "Pinned source unavailable. Check data/ and run scripts/ingest.py --check."
            ),
            "MODEL_CACHE_UNAVAILABLE": (
                "Embedding cache unavailable. Restore the pinned .cache/fastembed files."
            ),
            "DATABASE_UNAVAILABLE": (
                "Database unavailable or unprepared. Start Docker, apply migrations "
                "and run scripts/corpus_db.py check."
            ),
            "PROVIDER_DISABLED": (
                "Hosted calls are disabled. Set LIVE_LLM_ENABLED=false. "
                "Offline mode needs no API key."
            ),
        }
        if exc.status_code == 503 and exc.detail in remedies:
            message = remedies[exc.detail]
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": {
                    "code": code,
                    "message": message,
                }
            },
        )

    @app.exception_handler(Exception)
    async def internal_error(_request: Request, exc: Exception) -> JSONResponse:
        # Do not log payloads, exception messages, credentials or model reasoning.
        logger.error("Unhandled application error: %s", type(exc).__name__)
        return JSONResponse(
            status_code=500,
            content={
                "error": {
                    "code": "INTERNAL_ERROR",
                    "message": "The request could not be completed.",
                }
            },
        )

    errors = {status: {"model": ErrorResponse} for status in (403, 404, 409, 422, 500, 503)}

    @app.get("/api/v1/health", response_model=HealthResponse)
    def health() -> HealthResponse:
        """Liveness only; does not claim DB, corpus or provider readiness."""
        return HealthResponse()

    @app.post(
        "/api/v1/verify",
        response_model=RunResponse,
        responses={**errors, 202: {"model": RunResponse}},
    )
    def verify(_body: VerifyRequest, request: Request, response: Response) -> RunResponse:
        origin = request.headers.get("origin")
        if origin and origin not in {
            "http://localhost:3000",
            "http://127.0.0.1:3000",
            "http://localhost:8000",
            "http://127.0.0.1:8000",
        }:
            raise HTTPException(403)
        result = service_factory().submit_request(_body)
        if result.status == "running":
            response.status_code = 202
        return result

    @app.get("/api/v1/mode")
    def mode():
        service = service_factory()
        return (
            service.mode_info()
            if hasattr(service, "mode_info")
            else {
                "inference_mode": "mock",
                "model_id": "offline-scripted-mock",
                "admission_ready": True,
                "transport": "scripted",
                "worker_seconds": 90,
            }
        )

    @app.get("/api/v1/runs/{run_id}/accounting", responses=errors)
    def accounting(run_id: UUID):
        service = service_factory()
        if not hasattr(service, "accounting"):
            raise HTTPException(404)
        return service.accounting(run_id)

    @app.get("/api/v1/runs/{run_id}", response_model=RunResponse, responses=errors)
    def get_run(run_id: UUID) -> RunResponse:
        return service_factory().get(run_id)

    @app.get("/api/v1/runs/{run_id}/evidence", response_model=list[EvidenceSpan])
    def evidence(run_id: UUID):
        return [
            e for result in service_factory().get(run_id).atomic_results for e in result.evidence
        ]

    @app.get("/api/v1/ready")
    def readiness():
        return service_factory().ready()

    @app.get("/api/v1/presentation/art11", response_model=PresentationResponse, responses=errors)
    def presentation() -> PresentationResponse:
        """Read one accepted historical hosted result; never authorizes inference."""
        return load_presentation(service_factory().engine)

    @app.post(
        "/api/v1/results/{result_id}/reviews", response_model=ReviewDecision, responses=errors
    )
    def review(result_id: UUID, _body: ReviewRequest, request: Request) -> ReviewDecision:
        if not Settings().local_review_enabled:
            raise HTTPException(403)
        origin = request.headers.get("origin")
        if origin and origin not in {
            "http://localhost:3000",
            "http://127.0.0.1:3000",
            "http://localhost:8000",
            "http://127.0.0.1:8000",
        }:
            raise HTTPException(403)
        return service_factory().review(result_id, _body)

    return app


app = create_app()
