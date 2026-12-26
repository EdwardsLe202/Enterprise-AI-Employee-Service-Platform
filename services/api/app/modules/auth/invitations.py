"""Issue local invitations and rotate one-time codes under an invitation lock."""

import asyncio
import logging
import secrets
from datetime import timedelta
from uuid import UUID, uuid4

from psycopg import AsyncConnection

from app.core.config import Settings
from app.db.session import tenant_transaction
from app.modules.auth import mail
from app.modules.auth.tokens import digest, handle, unpack


async def audit(
    conn: AsyncConnection,
    tenant: UUID,
    invitation: UUID,
    action: str,
    request_id: UUID,
    *,
    actor: UUID | None = None,
    denial: str | None = None,
):
    await conn.execute(
        """
        INSERT INTO audit_log (tenant_id, actor_id, actor_kind, action, object_type,
                               object_id, decision, reason_code, correlation_id)
        VALUES (%s,%s,%s,%s,'invitation',%s,%s,%s,%s)
    """,
        (
            tenant,
            actor,
            "invitee" if actor else "system",
            action,
            invitation,
            "DENY" if denial else "ALLOW",
            denial,
            request_id,
        ),
    )


async def issue(
    conn: AsyncConnection, settings: Settings, tenant: UUID, employee: UUID, recipient: str
):
    token = handle(settings, "invite", tenant)
    async with tenant_transaction(conn, tenant):
        # Serialize two issuers even when this profile has no previous invitation.
        await conn.execute(
            "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", (f"{tenant}/{employee}",)
        )
        eligible = await conn.execute(
            """
            SELECT 1 FROM employees e WHERE tenant_id=%s AND id=%s
            AND lifecycle IN ('PRE_HIRE','ONBOARDING')
            AND NOT EXISTS (SELECT FROM accounts WHERE tenant_id=e.tenant_id AND employee_id=e.id)
        """,
            (tenant, employee),
        )
        if not await eligible.fetchone():
            raise ValueError("Expected an eligible, seeded profile")
        await conn.execute(
            """
            UPDATE invitations SET revoked_at=now()
            WHERE tenant_id=%s AND employee_id=%s AND revoked_at IS NULL
        """,
            (tenant, employee),
        )
        await conn.execute(
            """
            UPDATE sessions SET revoked_at=now() WHERE tenant_id=%s AND employee_id=%s
            AND invitation_id IS NOT NULL AND revoked_at IS NULL
        """,
            (tenant, employee),
        )
        result = await conn.execute(
            """
            INSERT INTO invitations (tenant_id,employee_id,recipient,token_digest,expires_at)
            VALUES (%s,%s,%s,%s,now()+%s) RETURNING id
        """,
            (
                tenant,
                employee,
                recipient,
                digest(settings, "lookup", token),
                timedelta(hours=settings.invitation_ttl_hours),
            ),
        )
        invitation = (await result.fetchone())[0]
        await audit(conn, tenant, invitation, "issue", uuid4())
        await asyncio.to_thread(
            mail.deliver,
            settings,
            recipient,
            "Thư mời nhận việc",
            f"Mở liên kết sau để xác minh email và xem lịch đón của bạn.\n\n"
            f"{settings.portal_origin}/invitation#token={token}\n\n"
            f"Thư mời có hiệu lực trong {settings.invitation_ttl_hours} giờ. "
            "Không chia sẻ liên kết này.",
        )
    return invitation


async def challenge(
    conn: AsyncConnection, settings: Settings, token: str, request_id: UUID, background
) -> str:
    parsed = unpack(settings, "invite", token)
    tenant = parsed[0] if parsed else uuid4()
    nonce = uuid4()
    challenge_id = handle(settings, "challenge", tenant, nonce)
    async with tenant_transaction(conn, tenant):
        result = await conn.execute(
            """
            SELECT i.id, i.recipient FROM invitations i
            JOIN employees e ON (e.tenant_id,e.id)=(i.tenant_id,i.employee_id)
            WHERE i.tenant_id=%s AND token_digest=%s AND revoked_at IS NULL
                AND expires_at>clock_timestamp() AND e.lifecycle IN ('PRE_HIRE','ONBOARDING')
                AND NOT EXISTS (SELECT FROM accounts WHERE tenant_id=e.tenant_id AND employee_id=e.id)
            FOR UPDATE OF i
        """,
            (tenant, digest(settings, "lookup", token)),
        )
        row = await result.fetchone()
        if not row:
            return challenge_id
        invitation, recipient = row
        attempts = await conn.execute(
            """
            SELECT count(*) FROM otp_challenges WHERE tenant_id=%s AND invitation_id=%s
            AND created_at>clock_timestamp()-%s
        """,
            (tenant, invitation, timedelta(seconds=settings.otp_window_seconds)),
        )
        if (await attempts.fetchone())[0] >= settings.otp_send_limit:
            await audit(conn, tenant, invitation, "challenge", request_id, denial="delivery_limit")
            return challenge_id
        await conn.execute(
            """
            UPDATE otp_challenges SET consumed_at=now()
            WHERE tenant_id=%s AND invitation_id=%s AND consumed_at IS NULL
        """,
            (tenant, invitation),
        )
        code = f"{secrets.randbelow(1_000_000):06d}"
        await conn.execute(
            """
            INSERT INTO otp_challenges (tenant_id,id,invitation_id,verifier,expires_at)
            VALUES (%s,%s,%s,%s,clock_timestamp()+%s)
        """,
            (
                tenant,
                nonce,
                invitation,
                digest(settings, "otp", f"{nonce}:{code}"),
                timedelta(seconds=settings.otp_ttl_seconds),
            ),
        )
        await audit(conn, tenant, invitation, "challenge", request_id)
    # SMTP must not change the public response for an unknown or expired invitation.
    background.add_task(send_code, settings, recipient, code, request_id)
    return challenge_id


def send_code(settings: Settings, recipient: str, code: str, request_id: UUID):
    try:
        mail.deliver(
            settings,
            recipient,
            "Mã xác minh đăng nhập",
            f"Mã xác minh của bạn là {code}.\nMã có hiệu lực trong {settings.otp_ttl_seconds} giây. "
            "Không chia sẻ mã này.",
        )
    except (OSError, RuntimeError):
        logging.getLogger(__name__).warning("Code delivery failed for request %s", request_id)
