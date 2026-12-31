"""Create a single-use handoff for the seeded HR and manager accounts in local Mailpit."""

import asyncio
import sys

from app.core.config import load_settings
from app.db.session import connect, tenant_transaction
from app.modules.auth import mail
from app.modules.auth.tokens import digest, handle
from fixtures.employee_data import fixture_id

ACCOUNTS = {
    "hr": ("HR01", "hr", "HR · Linh", "linh@example.test"),
    "ha": ("MGR01", "manager", "Quản lý · Hà", "ha@example.test"),
    "mai": ("MGR03", "manager", "Quản lý · Mai", "mai@example.test"),
}


async def main(person="hr"):
    number, kind, label, recipient = ACCOUNTS[person]
    settings = load_settings()
    if settings.app_env != "local":
        raise RuntimeError("Requires the local stack")
    tenant = fixture_id("A")
    link = handle(settings, "local-" + kind, tenant)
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
                fixture_id("account/" + number),
                fixture_id(number),
            ),
        )
        if not await result.fetchone():
            raise RuntimeError("Run make seed first")
    mail.deliver(
        settings,
        recipient,
        f"Đăng nhập {label}",
        f"Đăng nhập trên máy này. Liên kết dùng một lần trong 15 phút.\n\n{settings.portal_origin}/invitation#{kind}={link}\n",
    )
    print("Open the newest account sign-in message in local Mailpit.")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "hr"))
