"""Exchange only an unspent local CLI handoff for an ordinary account session."""

from datetime import timedelta

from fastapi import APIRouter, Request, Response

from app.contracts import LocalHandoff, errors
from app.db.session import connect, tenant_transaction
from app.modules.auth.router import COOKIE, failure
from app.modules.auth.sessions import Unauthorized
from app.modules.auth.tokens import digest, handle, unpack

router = APIRouter()


LOCAL_DOC = (
    "Local development only. Open the single-use link from Mailpit in the portal. "
    "Requires the portal origin and the corresponding active account grant. "
    "Spends the handoff and sets a secure HttpOnly portal_session cookie. "
    "Try it out requires a fresh local handoff on that origin. The example is intentionally invalid."
)


@router.post(
    "/api/v1/auth/local-hr",
    status_code=204,
    tags=["Authentication"],
    summary="Exchange a local HR handoff",
    description=LOCAL_DOC,
    responses=errors(400, 401, 403, 404, 422, 503),
)
async def exchange(request: Request, payload: LocalHandoff):
    return await exchange_account(request, payload, "local-hr", "HR_OPERATIONS")


@router.post(
    "/api/v1/auth/local-manager",
    status_code=204,
    tags=["Authentication"],
    summary="Exchange a local line manager handoff",
    description=LOCAL_DOC,
    responses=errors(400, 401, 403, 404, 422, 503),
)
async def manager(request: Request, payload: LocalHandoff):
    return await exchange_account(request, payload, "local-manager", "LINE_MANAGER")


async def exchange_account(request: Request, payload: LocalHandoff, purpose: str, role: str):
    settings = request.app.state.settings
    if settings.app_env != "local":
        return failure(request, 404, "not_found", "Không tìm thấy trang.")
    parsed = unpack(settings, purpose, payload.token)
    if not parsed:
        raise Unauthorized
    tenant, _ = parsed
    token = handle(settings, "session", tenant)
    async with await connect(settings) as conn, tenant_transaction(conn, tenant):
        created = await conn.execute(
            """
            WITH spent AS (
                UPDATE sessions SET revoked_at=clock_timestamp()
                WHERE tenant_id=%s AND token_digest=%s AND revoked_at IS NULL
                AND account_id IS NOT NULL AND expires_at>clock_timestamp()
                RETURNING tenant_id,employee_id,account_id
            )
            INSERT INTO sessions (tenant_id,employee_id,account_id,token_digest,expires_at)
            SELECT s.tenant_id,s.employee_id,s.account_id,%s,now()+%s
            FROM spent s JOIN accounts a ON (a.tenant_id,a.id)=(s.tenant_id,s.account_id)
            JOIN employees e ON (e.tenant_id,e.id)=(s.tenant_id,s.employee_id)
            WHERE a.disabled_at IS NULL AND a.activated_at<=now() AND e.lifecycle='ACTIVE'
            AND EXISTS (SELECT FROM role_grants g WHERE (g.tenant_id,g.employee_id)=(s.tenant_id,s.employee_id)
                AND g.role_code=%s AND g.granted_at<=now() AND g.revoked_at IS NULL)
            RETURNING id
        """,
            (
                tenant,
                digest(settings, "handoff", payload.token),
                digest(settings, "lookup", token),
                timedelta(seconds=settings.session_ttl_seconds),
                role,
            ),
        )
        if not await created.fetchone():
            raise Unauthorized
    response = Response(status_code=204)
    response.set_cookie(
        COOKIE,
        token,
        secure=True,
        httponly=True,
        samesite="lax",
        max_age=settings.session_ttl_seconds,
    )
    return response
