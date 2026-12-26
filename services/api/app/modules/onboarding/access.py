"""One session, tenant scope and transaction per HR request."""

import hmac
from dataclasses import dataclass
from uuid import UUID

from fastapi import Request
from psycopg import AsyncCursor
from psycopg.rows import dict_row
from pydantic import BaseModel

from app.db.session import connect
from app.modules.auth.router import COOKIE, failure
from app.modules.auth.sessions import authenticated
from app.modules.auth.tokens import digest


class Rejected(Exception):
    def __init__(
        self, status=404, code="not_found", message="Không tìm thấy dữ liệu trong phạm vi của bạn."
    ):
        self.status, self.code, self.message = status, code, message


async def reject(request: Request, exc: Rejected):
    return failure(request, exc.status, exc.code, exc.message)


@dataclass
class HR:
    cur: AsyncCursor
    request: Request
    tenant: UUID
    actor: UUID
    offices: list[UUID]
    key: UUID | None

    def check(self, office: UUID):
        if office not in self.offices:
            raise Rejected()

    async def one(self, sql, params):
        await self.cur.execute(sql, params)
        row = await self.cur.fetchone()
        if not row:
            raise Rejected()
        return row

    async def begin(self, action: str, target: UUID, data: BaseModel):
        # Check target scope before replay. Never persist form fields or mail addresses.
        fingerprint = digest(
            self.request.app.state.settings, action, f"{target}:{data.model_dump_json()}"
        )
        args = (self.tenant, self.actor, action, self.key)
        await self.cur.execute(
            """
            INSERT INTO operations (tenant_id,actor_id,action,client_key,request_digest)
            VALUES (%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING RETURNING id
        """,
            (*args, fingerprint),
        )
        new = await self.cur.fetchone()
        if new:
            return new["id"], None
        old = await self.one(
            """
            SELECT id,request_digest,result_ref FROM operations
            WHERE tenant_id=%s AND actor_id=%s AND action=%s AND client_key=%s
        """,
            args,
        )
        if old["request_digest"] != fingerprint:
            raise Rejected(409, "key_reused", "Mã yêu cầu đã được sử dụng.")
        return old["id"], old["result_ref"]

    async def complete(self, operation: UUID, kind: str, row: dict, status: int):
        correlation = self.request.state.request_id
        await self.cur.execute(
            """
            UPDATE operations SET result_code=%s,result_ref=%s,completed_at=now()
            WHERE tenant_id=%s AND id=%s RETURNING action
        """,
            (str(status), row["id"], self.tenant, operation),
        )
        action = (await self.cur.fetchone())["action"]
        await self.cur.execute(
            """
            INSERT INTO audit_log (tenant_id,actor_id,actor_kind,operation_id,action,object_type,
                                   object_id,object_version,decision,correlation_id)
            VALUES (%s,%s,'account',%s,%s,%s,%s,%s,'ALLOW',%s)
        """,
            (
                self.tenant,
                self.actor,
                operation,
                action,
                kind,
                row["id"],
                row.get("version"),
                correlation,
            ),
        )
        await self.cur.execute(
            """
            INSERT INTO outbox_events (tenant_id,event_type,aggregate_type,aggregate_id,
                aggregate_version,schema_version,correlation_id)
            VALUES (%s,%s,%s,%s,%s,1,%s)
        """,
            (self.tenant, action, kind, row["id"], row.get("version", 2), correlation),
        )


async def authorize(request: Request):
    settings = request.app.state.settings
    async with (
        await connect(settings) as conn,
        authenticated(conn, settings, request.cookies.get(COOKIE, "")) as identity,
        conn.cursor(row_factory=dict_row) as cur,
    ):
        if "manage_onboarding" not in identity["capabilities"]:
            raise Rejected(403, "forbidden", "Bạn không có quyền quản lý hồ sơ.")
        key = None
        if request.method != "GET":
            csrf = request.headers.get("x-csrf-token", "")
            if not csrf.isascii() or not hmac.compare_digest(csrf, identity["csrf_token"]):
                raise Rejected(403, "invalid_csrf", "Vui lòng tải lại trang.")
            try:
                key = UUID(request.headers.get("idempotency-key", ""))
            except ValueError:
                raise Rejected(400, "invalid_key", "Thiếu mã yêu cầu.") from None
        tenant, actor = identity["tenant_id"], identity["employee_id"]
        await cur.execute(
            """
            SELECT DISTINCT o.id FROM offices o JOIN role_grants g ON g.tenant_id=o.tenant_id
            AND (g.office_id IS NULL OR g.office_id=o.id)
            WHERE o.tenant_id=%s AND g.employee_id=%s AND g.role_code='HR_OPERATIONS'
            AND g.granted_at<=now() AND g.revoked_at IS NULL
        """,
            (tenant, actor),
        )
        offices = [row["id"] for row in await cur.fetchall()]
        if not offices:
            raise Rejected(403, "forbidden", "Bạn không có quyền quản lý hồ sơ.")
        if key:
            await cur.execute("SELECT set_config('app.hr_actor',%s,true)", (str(actor),))
        yield HR(cur, request, tenant, actor, offices, key)
