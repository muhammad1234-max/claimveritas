"""Response shapes shared by every route."""

from typing import Literal

from pydantic import BaseModel, ConfigDict


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ErrorDetail(Contract):
    code: Literal[
        "INVALID_INPUT", "NOT_FOUND", "METHOD_NOT_ALLOWED", "CAPACITY_LIMIT", "INTERNAL_ERROR"
    ]
    message: str


class ErrorResponse(Contract):
    error: ErrorDetail


class StatusResponse(Contract):
    status: Literal["ok"] = "ok"
