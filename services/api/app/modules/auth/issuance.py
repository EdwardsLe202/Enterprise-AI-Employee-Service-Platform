"""Restrict invitation issuance to an active HR account within office scope."""

import hmac
from datetime import UTC, datetime, timedelta
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Request
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

from app.db.session import connect, tenant_transaction
from app.modules.auth.invitations import issue
from app.modules.auth.router import COOKIE, failure
from app.modules.auth.sessions import Unauthorized
from app.modules.auth.tokens import digest, unpack
from app.modules.onboarding.access import Access, Rejected, authorize

router = APIRouter(prefix="/api/v1/hr")


class Invitation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    recipient: str = Field(
        pattern=r"^[a-zA-Z0-9._+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", max_length=254
    )
    expires_at: AwareDatetime


@router.post("/employees/{employee_id}/invitations", status_code=201)
async def create(employee_id: UUID, payload: Invitation, request: Request):
    settings = request.app.state.settings
    token = request.cookies.get(COOKIE, "")
    parsed = unpack(settings, "session", token)
    if not parsed:
        raise Unauthorized
    tenant, _ = parsed
    csrf = request.headers.get("x-csrf-token", "")
    if not csrf.isascii() or not hmac.compare_digest(csrf, digest(settings, "csrf", token).hex()):
        return failure(request, 403, "invalid_csrf", "Yêu cầu không hợp lệ.")
    try:
        key = UUID(request.headers.get("idempotency-key", ""))
    except ValueError:
        return failure(request, 400, "invalid_key", "Thiếu mã yêu cầu.")
    async with await connect(settings) as conn, tenant_transaction(conn, tenant):
        result = await conn.execute(
            """
            SELECT s.employee_id FROM sessions s
            JOIN accounts a ON (s.tenant_id,s.account_id)=(a.tenant_id,a.id)
            JOIN employees hr ON (hr.tenant_id,hr.id)=(s.tenant_id,s.employee_id)
            JOIN role_grants g ON (g.tenant_id,g.employee_id)=(s.tenant_id,s.employee_id)
            JOIN employees target ON target.tenant_id=s.tenant_id AND target.id=%s
            WHERE s.tenant_id=%s AND s.token_digest=%s AND s.revoked_at IS NULL
            AND s.expires_at>clock_timestamp() AND a.disabled_at IS NULL
            AND a.activated_at<=now() AND hr.lifecycle='ACTIVE'
            AND g.role_code='HR_OPERATIONS' AND g.granted_at<=now() AND g.revoked_at IS NULL
            AND (g.office_id IS NULL OR g.office_id=target.office_id) FOR SHARE OF s
        """,
            (employee_id, tenant, digest(settings, "lookup", token)),
        )
        row = await result.fetchone()
        if not row:
            return failure(request, 404, "not_found", "Không tìm thấy hồ sơ.")
        actor = row[0]
        fingerprint = digest(settings, "issue", f"{employee_id}:{payload.model_dump_json()}")
        result = await conn.execute(
            """
            INSERT INTO operations (tenant_id,actor_id,action,client_key,request_digest)
            VALUES (%s,%s,'issue',%s,%s) ON CONFLICT DO NOTHING RETURNING id
        """,
            (tenant, actor, key, fingerprint),
        )
        operation = await result.fetchone()
        if not operation:
            previous = await conn.execute(
                """
                SELECT request_digest,result_ref FROM operations
                WHERE tenant_id=%s AND actor_id=%s AND action='issue' AND client_key=%s
            """,
                (tenant, actor, key),
            )
            saved, ref = await previous.fetchone()
            if saved != fingerprint:
                return failure(request, 409, "key_conflict", "Mã yêu cầu đã được sử dụng.")
            return {"id": ref, "expires_at": payload.expires_at}

        now = datetime.now(UTC)
        if not now < payload.expires_at <= now + timedelta(hours=settings.invitation_ttl_hours):
            raise InvalidInvitation
        try:
            ref = await issue(
                conn, settings, tenant, employee_id, payload.recipient, payload.expires_at
            )
        except ValueError:
            raise InvalidInvitation from None
        await conn.execute(
            """
            UPDATE operations SET result_code='201', result_ref=%s, completed_at=now()
            WHERE tenant_id=%s AND id=%s
        """,
            (ref, tenant, operation[0]),
        )
        await conn.execute(
            """
            INSERT INTO audit_log (tenant_id,actor_id,actor_kind,operation_id,action,object_type,
                                   object_id,decision,correlation_id)
            VALUES (%s,%s,'account',%s,'issue','invitation',%s,'ALLOW',%s)
        """,
            (tenant, actor, operation[0], ref, request.state.request_id),
        )
        await conn.execute(
            """
            INSERT INTO outbox_events (tenant_id,event_type,aggregate_type,aggregate_id,
                aggregate_version,schema_version,correlation_id)
            VALUES (%s,'invitation.issued','invitation',%s,1,1,%s)
        """,
            (tenant, ref, request.state.request_id),
        )
        return {"id": ref, "expires_at": payload.expires_at}


class InvalidInvitation(Exception):
    pass


async def reject_invitation(request: Request, exc: InvalidInvitation):
    return failure(request, 422, "invalid_invitation", "Kiểm tra hồ sơ và hạn thư mời.")


class Revocation(BaseModel):
    model_config = ConfigDict(extra="forbid")


@router.post("/invitations/{invitation_id}/revoke")
async def revoke(
    invitation_id: UUID,
    payload: Revocation,
    hr: Annotated[Access, Depends(authorize, scope="function")],
):
    invitation = await hr.one(
        """
        SELECT i.id,i.revoked_at FROM invitations i
        JOIN employees e ON (e.tenant_id,e.id)=(i.tenant_id,i.employee_id)
        WHERE i.tenant_id=%s AND i.id=%s AND e.office_id=ANY(%s)
        FOR UPDATE OF i
    """,
        (hr.tenant, invitation_id, hr.offices),
    )
    operation, ref = await hr.begin("invitation.revoked", invitation_id, payload)
    if ref:
        return invitation
    if invitation["revoked_at"]:
        raise Rejected(409, "invalid_state", "Thư mời đã được thu hồi. Vui lòng tải lại hồ sơ.")
    row = await hr.one(
        """UPDATE invitations SET revoked_at=clock_timestamp()
                        WHERE tenant_id=%s AND id=%s RETURNING id,revoked_at""",
        (hr.tenant, invitation_id),
    )
    await hr.cur.execute(
        """UPDATE sessions SET revoked_at=now()
                            WHERE tenant_id=%s AND invitation_id=%s AND revoked_at IS NULL""",
        (hr.tenant, invitation_id),
    )
    await hr.complete(operation, "invitation", row, 200)
    return row
