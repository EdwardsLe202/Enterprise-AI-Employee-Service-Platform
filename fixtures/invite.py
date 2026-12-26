"""Use a short-lived local test HR session to call the normal invitation API."""

import argparse
import asyncio
import json
from datetime import UTC, datetime, timedelta
from urllib.request import Request, urlopen
from uuid import uuid4

from app.core.config import load_settings
from app.db.session import connect, tenant_transaction
from app.modules.auth.tokens import digest, handle
from fixtures.employee_data import fixture_id

RECIPIENTS = {"an": "EMP001", "binh": "EMP002"}


async def main(person: str):
    settings = load_settings()
    if settings.app_env != "local":
        raise RuntimeError("Sample invitations require a local stack")
    tenant = fixture_id("A")
    employee = fixture_id(RECIPIENTS[person])
    token = handle(settings, "session", tenant)
    async with await connect(settings) as conn:
        async with tenant_transaction(conn, tenant):
            result = await conn.execute(
                """
                INSERT INTO sessions (tenant_id, employee_id, account_id, token_digest, expires_at)
                SELECT tenant_id,employee_id,id,%s,now()+interval '1 minute'
                FROM accounts WHERE tenant_id=%s AND id=%s AND disabled_at IS NULL
                RETURNING id
            """,
                (digest(settings, "lookup", token), tenant, fixture_id("account/HR01")),
            )
            row = await result.fetchone()
            if not row:
                raise RuntimeError("Missing local HR account. Run make seed first.")
        try:
            expiry = datetime.now(UTC) + timedelta(hours=settings.invitation_ttl_hours)
            request = Request(
                f"http://127.0.0.1:8000/api/v1/hr/employees/{employee}/invitations",
                data=json.dumps(
                    {"recipient": f"{person}@example.test", "expires_at": expiry.isoformat()}
                ).encode(),
                headers={
                    "Origin": settings.portal_origin,
                    "Content-Type": "application/json",
                    "Cookie": f"portal_session={token}",
                    "Idempotency-Key": str(uuid4()),
                    "X-CSRF-Token": digest(settings, "csrf", token).hex(),
                },
            )
            with await asyncio.to_thread(urlopen, request, timeout=10) as response:
                if response.status != 201:
                    raise RuntimeError("Invitation was not created")
        finally:
            async with tenant_transaction(conn, tenant):
                await conn.execute(
                    "UPDATE sessions SET revoked_at=now() WHERE tenant_id=%s AND id=%s",
                    (tenant, row[0]),
                )
    print("Invitation delivered to the local Mailpit inbox.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("person", choices=RECIPIENTS)
    asyncio.run(main(parser.parse_args().person))
