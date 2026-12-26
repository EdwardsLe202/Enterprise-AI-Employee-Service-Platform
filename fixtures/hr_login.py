"""Create a single-use handoff for the seeded HR account in local Mailpit."""

import asyncio

from app.core.config import load_settings
from app.db.session import connect, tenant_transaction
from app.modules.auth import mail
from app.modules.auth.tokens import digest, handle
from fixtures.employee_data import fixture_id


async def main():
    settings = load_settings()
    if settings.app_env != "local":
        raise RuntimeError("Requires the local stack")
    tenant = fixture_id("A")
    link = handle(settings, "local-hr", tenant)
    async with await connect(settings) as conn, tenant_transaction(conn, tenant):
        result = await conn.execute(
            """
            INSERT INTO sessions (tenant_id,employee_id,account_id,token_digest,expires_at)
            SELECT tenant_id,employee_id,id,%s,now()+interval '15 minutes' FROM accounts
            WHERE tenant_id=%s AND id=%s AND employee_id=%s AND disabled_at IS NULL
            RETURNING id
        """,
            (
                digest(settings, "handoff", link),
                tenant,
                fixture_id("account/HR01"),
                fixture_id("HR01"),
            ),
        )
        if not await result.fetchone():
            raise RuntimeError("Run make seed first")
    mail.deliver(
        settings,
        "linh@example.test",
        "Đăng nhập HR · Linh",
        f"Mở trang quản lý nhân sự trên máy này. Liên kết dùng một lần trong 15 phút.\n\n{settings.portal_origin}/invitation#hr={link}\n",
    )
    print("Open the newest HR sign-in message in local Mailpit.")


if __name__ == "__main__":
    asyncio.run(main())
