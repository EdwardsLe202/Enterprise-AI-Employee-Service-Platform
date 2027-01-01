import hmac
from datetime import date, datetime
from uuid import uuid4
from zoneinfo import ZoneInfo

import psycopg
from fastapi import APIRouter, BackgroundTasks, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from psycopg.rows import dict_row
from pydantic import BaseModel, ConfigDict, Field

from app.contracts import SESSION, TRY, SessionProfile, errors
from app.db.session import connect
from app.modules.auth.invitations import challenge
from app.modules.auth.sessions import Unauthorized, authenticated, profile, verify
from app.modules.auth.tokens import digest
from app.modules.onboarding.schedule import schedule_in_scope

router = APIRouter(prefix="/api/v1")
COOKIE = "portal_session"


def failure(request: Request, status: int, kind: str, message: str):
    return JSONResponse(
        {"error": {"type": kind, "message": message, "request_id": str(request.state.request_id)}},
        status_code=status,
    )


async def invalid_payload(request: Request, exc: RequestValidationError):
    # FastAPI validation details include input values. Never echo a code or token.
    return failure(request, 422, "invalid_request", "Vui lòng kiểm tra thông tin đã nhập.")


def valid_query(request: Request) -> bool:
    filters = {
        "/api/v1/manager/onboarding": {"date", "limit", "cursor"},
        "/api/v1/me/schedule": {"date"},
        "/api/v1/hr/employees": {"office_id", "start_date"},
    }
    page = {"limit", "cursor"}
    filters["/api/v1/hr/documents"] = page | {"search", "office_id", "audience_code", "status"}
    for name in ("documents", "document-faqs"):
        filters["/api/v1/" + name] = page | {"date"}
    path = request.url.path
    if path.startswith("/api/v1/hr/documents/") and path.endswith("/versions"):
        filters[path] = page
    if path.startswith(
        ("/api/v1/document-faqs/", "/api/v1/document-sections/", "/api/v1/document-versions/")
    ):
        filters[path] = {"date"}
    query = request.query_params
    allowed = filters.get(request.url.path, set()) if request.method == "GET" else set()
    return all(key in allowed and len(query.getlist(key)) == 1 for key in query)


async def private_requests(request: Request, call_next):
    if not request.url.path.startswith("/api/v1/"):
        return await call_next(request)
    request.state.request_id = uuid4()
    settings = request.app.state.settings
    try:
        # A tab can change accounts between /me and the parallel personal reads.
        expected = request.headers.get("x-csrf-token")
        if request.method == "GET" and expected is not None:
            current = digest(settings, "csrf", request.cookies.get(COOKIE, "")).hex()
            if not expected.isascii() or not hmac.compare_digest(expected, current):
                raise Unauthorized
        if request.method != "GET" and request.headers.get("origin") != settings.portal_origin:
            response = failure(request, 403, "invalid_origin", "Yêu cầu không hợp lệ.")
        elif not valid_query(request):
            response = failure(request, 400, "invalid_query", "Tham số không hợp lệ.")
        else:
            response = await call_next(request)
    except Unauthorized:
        response = failure(request, 401, "unauthorized", "Vui lòng mở lại thư mời để đăng nhập.")
    except (psycopg.Error, OSError):
        response = failure(request, 503, "unavailable", "Hệ thống tạm gián đoạn. Vui lòng thử lại.")
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Request-ID"] = str(request.state.request_id)
    return response


class Challenge(BaseModel):
    model_config = ConfigDict(extra="forbid")
    token: str = Field(max_length=512)


class Verification(BaseModel):
    model_config = ConfigDict(extra="forbid")
    challenge_id: str = Field(max_length=512)
    otp: str = Field(pattern=r"^[0-9]{6}$")


@router.post("/auth/invitations/challenge", status_code=202)
async def send(payload: Challenge, request: Request, background: BackgroundTasks):
    settings = request.app.state.settings
    async with await connect(settings) as conn:
        challenge_id = await challenge(
            conn, settings, payload.token, request.state.request_id, background
        )
    return {"challenge_id": challenge_id, "message": "Vui lòng kiểm tra email của bạn."}


@router.post("/auth/invitations/verify")
async def sign_in(payload: Verification, request: Request, response: Response):
    settings = request.app.state.settings
    async with await connect(settings) as conn:
        token = await verify(
            conn, settings, payload.challenge_id, payload.otp, request.state.request_id
        )
        if not token:
            return failure(
                request,
                401,
                "invalid_code",
                "Mã không hợp lệ hoặc đã hết hạn. Liên hệ Nhân sự để nhận thư mời mới.",
            )
        async with authenticated(conn, settings, token) as identity:
            response.set_cookie(
                COOKIE,
                token,
                secure=True,
                httponly=True,
                samesite="lax",
                max_age=settings.session_ttl_seconds,
            )
            return profile(identity)


@router.get(
    "/me",
    tags=["Authentication"],
    summary="Read the current session and navigation grants",
    description="Any signed-in user can read their own profile, current office grants and CSRF token. No writes."
    + TRY,
    response_model=SessionProfile,
    response_model_exclude_none=True,
    dependencies=SESSION,
    responses=errors(400, 401, 422, 503),
)
async def me(request: Request):
    settings = request.app.state.settings
    async with (
        await connect(settings) as conn,
        authenticated(conn, settings, request.cookies.get(COOKIE, "")) as identity,
    ):
        return profile(identity)


@router.delete("/auth/session", status_code=204)
async def sign_out(request: Request):
    settings = request.app.state.settings
    async with (
        await connect(settings) as conn,
        authenticated(conn, settings, request.cookies.get(COOKIE, "")) as identity,
    ):
        csrf = request.headers.get("x-csrf-token", "")
        if not csrf.isascii() or not hmac.compare_digest(csrf, identity["csrf_token"]):
            return failure(request, 403, "invalid_csrf", "Vui lòng tải lại trang.")
        await conn.execute(
            "UPDATE sessions SET revoked_at=now() WHERE tenant_id=%s AND id=%s",
            (identity["tenant_id"], identity["id"]),
        )
        await conn.execute(
            """
            INSERT INTO audit_log (tenant_id, actor_id, actor_kind, action, object_type,
                                   object_id, decision, correlation_id)
            VALUES (%s,%s,%s,'sign_out',%s,%s,'ALLOW',%s)
            """,
            (
                identity["tenant_id"],
                identity["employee_id"],
                "invitee" if identity["invitation_id"] else "account",
                "invitation" if identity["invitation_id"] else "session",
                identity["invitation_id"] or identity["id"],
                request.state.request_id,
            ),
        )
    response = Response(status_code=204)
    response.delete_cookie(COOKIE, secure=True, httponly=True, samesite="lax")
    return response


@router.get("/me/schedule")
async def schedule(request: Request, date: date | None = None):
    settings = request.app.state.settings
    async with (
        await connect(settings) as conn,
        authenticated(conn, settings, request.cookies.get(COOKIE, "")) as identity,
    ):
        if "view_own_schedule" not in identity["capabilities"]:
            return failure(request, 403, "forbidden", "Bạn không có quyền xem lịch.")
        day = date or identity["today"]
        if day.year in (1, 9999):
            return failure(request, 422, "invalid_date", "Ngày không hợp lệ.")
        data = await schedule_in_scope(
            conn, tenant_id=identity["tenant_id"], actor_id=identity["employee_id"], day=day
        )
        if not data:
            raise Unauthorized
        zone = ZoneInfo(identity["timezone"])
        manager = next((a.manager for a in data.appointments if a.kind == "WELCOME"), None)
        return {
            "date": day,
            "timezone": identity["timezone"],
            "as_of_at": datetime.now(zone),
            "manager": {"display_name": manager} if manager else None,
            "bookings": [],
            "appointments": [
                {
                    "id": a.id,
                    "kind": a.kind,
                    "starts_at": a.starts_at.astimezone(zone),
                    "ends_at": a.ends_at.astimezone(zone),
                    "location": a.location,
                    "version": a.version,
                    "manager": a.manager,
                }
                for a in data.appointments
            ],
        }


@router.get("/me/tasks")
async def tasks(request: Request):
    settings = request.app.state.settings
    async with (
        await connect(settings) as conn,
        authenticated(conn, settings, request.cookies.get(COOKIE, "")) as identity,
        conn.cursor(row_factory=dict_row) as cur,
    ):
        if "view_own_tasks" not in identity["capabilities"]:
            return failure(request, 403, "forbidden", "Bạn không có quyền xem công việc.")
        await cur.execute(
            """
                SELECT id,label,responsible_role,due_at,completed_at FROM onboarding_tasks
                WHERE tenant_id=%s AND employee_id=%s ORDER BY due_at,id
            """,
            (identity["tenant_id"], identity["employee_id"]),
        )
        return {"tasks": await cur.fetchall()}
