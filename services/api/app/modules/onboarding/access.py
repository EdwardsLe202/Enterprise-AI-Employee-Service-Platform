"""One authenticated account and tenant transaction per onboarding request."""

import hmac
from contextlib import asynccontextmanager
from dataclasses import dataclass
from uuid import UUID

from fastapi import Request
from psycopg import AsyncCursor
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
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
class Access:
    cur: AsyncCursor
    request: Request
    tenant: UUID
    actor: UUID
    offices: list[UUID]
    key: UUID | None
    manager_offices: list[UUID]

    async def lock_employee(self, employee_id: UUID):
        # Serialize transfers and completion, then re-read access after any wait.
        await self.cur.execute(
            "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
            (f"{self.tenant}/{employee_id}",),
        )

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

    async def complete(
        self, operation: UUID, kind: str, row: dict, status: int, *, result_ref: UUID | None = None
    ):
        correlation = self.request.state.request_id
        await self.cur.execute(
            """
            UPDATE operations SET result_code=%s,result_ref=%s,completed_at=now()
            WHERE tenant_id=%s AND id=%s RETURNING action
        """,
            (str(status), result_ref or row["id"], self.tenant, operation),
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
                aggregate_version,schema_version,correlation_id,payload)
            VALUES (%s,%s,%s,%s,%s,1,%s,%s)
        """,
            (
                self.tenant,
                action,
                kind,
                row["id"],
                row.get("version", 2),
                correlation,
                Jsonb(
                    {"valid_from_at": row["valid_from_at"].isoformat()}
                    if "valid_from_at" in row
                    else {}
                ),
            ),
        )


def require_scope(capability: str):
    async def dependency(request: Request):
        async with account_scope(request, capability) as access:
            yield access

    return dependency


authorize = require_scope("manage_onboarding")
manager_scope = require_scope("view_reports")


@asynccontextmanager
async def account_scope(request: Request, capability: str):
    settings = request.app.state.settings
    async with (
        await connect(settings) as conn,
        authenticated(conn, settings, request.cookies.get(COOKIE, "")) as identity,
        conn.cursor(row_factory=dict_row) as cur,
    ):
        if capability not in identity["capabilities"] and not (
            capability == "read_onboarding"
            and (identity.get("hr_offices") or identity.get("manager_offices"))
        ):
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
        if key:
            setting = "app.manager_actor" if capability == "view_reports" else "app.hr_actor"
            await cur.execute("SELECT set_config(%s,%s,true)", (setting, str(actor)))
        yield Access(
            cur,
            request,
            tenant,
            actor,
            identity.get("hr_offices", []),
            key,
            identity.get("manager_offices", []),
        )
