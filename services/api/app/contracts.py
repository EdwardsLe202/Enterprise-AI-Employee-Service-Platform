"""Shared OpenAPI descriptions for private portal operations."""

from datetime import date
from typing import Annotated
from uuid import UUID

from fastapi import Depends, Header
from fastapi.security import APIKeyCookie
from pydantic import BaseModel, ConfigDict, Field

session_cookie = APIKeyCookie(
    name="portal_session",
    scheme_name="PortalSession",
    auto_error=False,
    description="Sign in to the local portal first. The browser sends this HttpOnly cookie automatically. Never paste session cookies into Swagger UI.",
)


def read_headers(
    csrf: Annotated[
        str | None,
        Header(
            alias="X-CSRF-Token",
            description="Optional on reads. Bind this read to the session verified by GET /me.",
        ),
    ] = None,
):
    """The private request middleware rejects mismatched session tokens."""


SESSION = [Depends(session_cookie), Depends(read_headers)]


def write_headers(
    csrf: Annotated[
        str,
        Header(
            alias="X-CSRF-Token", description="Use csrf_token from GET /me in this browser session."
        ),
    ],
    key: Annotated[
        UUID,
        Header(
            alias="Idempotency-Key",
            description="Generate one UUID per confirmed action. Reuse it only for an identical retry.",
        ),
    ],
):
    """The account dependency validates both values before the handler runs."""


WRITE = [Depends(session_cookie), Depends(write_headers)]
TRY = (
    " In Try it out, sign in with a local fixture on the same localhost hostname. "
    "For writes use the configured portal origin, the current /me CSRF token and a fresh UUID. "
    "Replace example IDs with IDs returned by a scoped read."
)


class ErrorDetail(BaseModel):
    type: str
    message: str
    request_id: UUID


class ErrorBody(BaseModel):
    error: ErrorDetail


ERRORS = {
    400: (
        "invalid_query",
        "Correct unsupported or duplicate filters or a missing or malformed idempotency key.",
    ),
    401: ("unauthorized", "The session or handoff expired or changed. Sign in again."),
    403: ("forbidden", "Check the current grant, origin and CSRF token. Reload before retrying."),
    404: ("not_found", "The resource is missing or outside your scope. Discard the stale view."),
    409: (
        "stale_version",
        "The version, state, effective time or retry payload conflicts. Reload and confirm a new action.",
    ),
    422: (
        "invalid_request",
        "Check the path, query or body format before submitting again.",
    ),
    503: (
        "unavailable",
        "Service unavailable. Retry later with the original key and body for writes.",
    ),
}


def errors(*statuses: int):
    return {
        status: {
            "model": ErrorBody,
            "description": ERRORS[status][1],
            "content": {
                "application/json": {
                    "example": {
                        "error": {
                            "type": ERRORS[status][0],
                            "message": "Vui lòng kiểm tra lại yêu cầu.",
                            "request_id": "997c3015-480a-4296-9e2b-28ebc1480bee",
                        }
                    }
                }
            },
        }
        for status in statuses
    }


class Office(BaseModel):
    id: UUID
    name: str
    timezone: str


class SessionProfile(BaseModel):
    display_name: str = Field(examples=["Hà"])
    session_type: str = Field(examples=["account"])
    start_date: date = Field(examples=["2026-01-01"])
    today: date = Field(examples=["2026-12-31"])
    office: Office
    capabilities: list[str] = Field(
        examples=[["view_own_schedule", "view_own_tasks", "view_reports"]]
    )
    hr_offices: list[UUID] | None = None
    manager_offices: list[UUID] | None = None
    csrf_token: str


class LocalHandoff(BaseModel):
    model_config = ConfigDict(extra="forbid")
    token: str = Field(
        max_length=512,
        description="Single-use link issued by the local fixture command.",
        examples=["synthetic-invalid-handoff"],
    )
