"""Authenticate the credential and recheck its owner in every request transaction."""

import hmac
from contextlib import asynccontextmanager
from datetime import timedelta
from uuid import UUID

from psycopg import AsyncConnection
from psycopg.rows import dict_row

from app.core.config import Settings
from app.db.session import tenant_transaction
from app.modules.auth.invitations import audit
from app.modules.auth.tokens import digest, handle, unpack


class Unauthorized(Exception):
    pass


async def verify(
    conn: AsyncConnection, settings: Settings, challenge_id: str, otp: str, request_id: UUID
) -> str | None:
    parsed = unpack(settings, "challenge", challenge_id)
    if not parsed:
        return None
    tenant, nonce = parsed
    async with tenant_transaction(conn, tenant):
        # Lock invitation first, just as resend does. Re-read challenge after any lock wait.
        result = await conn.execute(
            """
            SELECT i.id, i.employee_id FROM invitations i
            JOIN otp_challenges c ON (c.tenant_id,c.invitation_id)=(i.tenant_id,i.id)
            WHERE c.tenant_id=%s AND c.id=%s FOR UPDATE OF i
        """,
            (tenant, nonce),
        )
        row = await result.fetchone()
        if not row:
            return None
        invitation, actor = row
        challenge = await conn.execute(
            """
            SELECT c.verifier FROM otp_challenges c
            JOIN invitations i ON (c.tenant_id,c.invitation_id)=(i.tenant_id,i.id)
            JOIN employees e ON (e.tenant_id,e.id)=(i.tenant_id,i.employee_id)
            WHERE c.tenant_id=%s AND c.id=%s AND c.consumed_at IS NULL
              AND c.failed_count<%s AND c.expires_at>clock_timestamp()
              AND i.revoked_at IS NULL AND i.expires_at>clock_timestamp()
              AND e.lifecycle IN ('PRE_HIRE','ONBOARDING')
              AND NOT EXISTS (SELECT FROM accounts WHERE tenant_id=e.tenant_id AND employee_id=e.id)
            FOR UPDATE OF c
        """,
            (tenant, nonce, settings.otp_max_failures),
        )
        valid = await challenge.fetchone()
        if not valid or not hmac.compare_digest(
            valid[0], digest(settings, "otp", f"{nonce}:{otp}")
        ):
            if valid:
                await conn.execute(
                    """
                    UPDATE otp_challenges SET failed_count=failed_count+1 WHERE tenant_id=%s AND id=%s
                """,
                    (tenant, nonce),
                )
            await audit(conn, tenant, invitation, "verify", request_id, denial="invalid_code")
            # Commit failure counts before emitting the HTTP error.
            return None
        await conn.execute(
            """
            UPDATE otp_challenges SET consumed_at=clock_timestamp() WHERE tenant_id=%s AND id=%s
        """,
            (tenant, nonce),
        )
        token = handle(settings, "session", tenant)
        await conn.execute(
            """
            INSERT INTO sessions (tenant_id,employee_id,invitation_id,token_digest,expires_at)
            SELECT tenant_id,employee_id,id,%s,least(expires_at,clock_timestamp()+%s)
            FROM invitations WHERE tenant_id=%s AND id=%s
        """,
            (
                digest(settings, "lookup", token),
                timedelta(seconds=settings.session_ttl_seconds),
                tenant,
                invitation,
            ),
        )
        await audit(conn, tenant, invitation, "verify", request_id, actor=actor)
        return token


@asynccontextmanager
async def authenticated(conn: AsyncConnection, settings: Settings, token: str):
    parsed = unpack(settings, "session", token)
    if not parsed:
        raise Unauthorized
    tenant, _ = parsed
    async with tenant_transaction(conn, tenant):
        async with conn.cursor(row_factory=dict_row) as cur:
            await cur.execute(
                """
                SELECT s.id, s.tenant_id, s.employee_id, s.invitation_id, e.display_name,
                       e.start_date, e.office_id, o.name, o.timezone,
                       (now() AT TIME ZONE o.timezone)::date AS today
                FROM sessions s
                JOIN invitations i ON (i.tenant_id,i.id,i.employee_id)=
                                      (s.tenant_id,s.invitation_id,s.employee_id)
                JOIN employees e ON (e.tenant_id,e.id)=(s.tenant_id,s.employee_id)
                JOIN offices o ON (o.tenant_id,o.id)=(e.tenant_id,e.office_id)
                WHERE s.tenant_id=%s AND s.token_digest=%s
                  AND s.revoked_at IS NULL AND s.expires_at>clock_timestamp()
                  AND i.revoked_at IS NULL AND i.expires_at>clock_timestamp()
                  AND e.lifecycle IN ('PRE_HIRE','ONBOARDING')
                  AND NOT EXISTS (SELECT FROM accounts WHERE tenant_id=e.tenant_id AND employee_id=e.id)
                FOR SHARE OF i, s
            """,
                (tenant, digest(settings, "lookup", token)),
            )
            identity = await cur.fetchone()
            if identity is None:
                # Account sessions come from a verified account link, never a profile name.
                await cur.execute(
                    """
                    SELECT s.id, s.tenant_id, s.employee_id, s.invitation_id, e.display_name,
                           e.start_date, e.office_id, o.name, o.timezone,
                           (now() AT TIME ZONE o.timezone)::date AS today,
                           ARRAY(
                               SELECT DISTINCT office.id FROM role_grants g
                               JOIN offices office ON office.tenant_id=g.tenant_id
                                 AND (g.office_id IS NULL OR g.office_id=office.id)
                               WHERE (g.tenant_id,g.employee_id)=(s.tenant_id,s.employee_id)
                                 AND g.role_code='HR_OPERATIONS'
                                 AND g.granted_at<=now() AND g.revoked_at IS NULL
                               ORDER BY office.id
                           ) AS hr_offices,
                           ARRAY(
                               SELECT DISTINCT office.id FROM role_grants g
                               JOIN offices office ON office.tenant_id=g.tenant_id
                                 AND (g.office_id IS NULL OR g.office_id=office.id)
                               WHERE (g.tenant_id,g.employee_id)=(s.tenant_id,s.employee_id)
                                 AND g.role_code='LINE_MANAGER'
                                 AND g.granted_at<=now() AND g.revoked_at IS NULL
                               ORDER BY office.id
                           ) AS manager_offices
                    FROM sessions s
                    JOIN accounts a ON (a.tenant_id,a.id,a.employee_id)=
                                       (s.tenant_id,s.account_id,s.employee_id)
                    JOIN employees e ON (e.tenant_id,e.id)=(s.tenant_id,s.employee_id)
                    JOIN offices o ON (o.tenant_id,o.id)=(e.tenant_id,e.office_id)
                    WHERE s.tenant_id=%s AND s.token_digest=%s
                      AND s.revoked_at IS NULL AND s.expires_at>clock_timestamp()
                      AND a.disabled_at IS NULL AND a.activated_at<=now() AND e.lifecycle='ACTIVE'
                    FOR SHARE OF s
                    """,
                    (tenant, digest(settings, "lookup", token)),
                )
                identity = await cur.fetchone()
        if not identity:
            raise Unauthorized
        identity["capabilities"] = ["view_own_schedule", "view_own_tasks"]
        if identity.get("hr_offices"):
            # The HR endpoint still checks the target office and grant on each write.
            identity["capabilities"].extend(
                ["issue_invitations", "manage_onboarding", "manage_documents"]
            )
        if identity.get("manager_offices"):
            identity["capabilities"].append("view_reports")
        identity["csrf_token"] = digest(settings, "csrf", token).hex()
        yield identity


def profile(identity: dict):
    return {
        "display_name": identity["display_name"],
        "session_type": "invitation" if identity["invitation_id"] else "account",
        "start_date": identity["start_date"],
        "today": identity["today"],
        "office": {
            "id": identity["office_id"],
            "name": identity["name"],
            "timezone": identity["timezone"],
        },
        "capabilities": identity["capabilities"],
        # A change of office scope invalidates a cached HR screen even if the role remains.
        **({"hr_offices": identity["hr_offices"]} if identity.get("hr_offices") else {}),
        **(
            {"manager_offices": identity["manager_offices"]}
            if identity.get("manager_offices")
            else {}
        ),
        "csrf_token": identity["csrf_token"],
    }
