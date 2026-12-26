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


async def call(settings, token, path, body=None):
    request = Request(
        "http://127.0.0.1:8000/api/v1/hr/" + path,
        data=json.dumps(body).encode() if body is not None else None,
        headers={
            "Origin": settings.portal_origin,
            "Content-Type": "application/json",
            "Cookie": f"portal_session={token}",
            "Idempotency-Key": str(uuid4()),
            "X-CSRF-Token": digest(settings, "csrf", token).hex(),
        },
    )
    with await asyncio.to_thread(urlopen, request, timeout=10) as response:
        return json.load(response)


async def send(settings, token, employee, person):
    expiry = datetime.now(UTC) + timedelta(hours=settings.invitation_ttl_hours)
    await call(
        settings,
        token,
        f"employees/{employee}/invitations",
        {"recipient": f"{person}@example.test", "expires_at": expiry.isoformat()},
    )


async def sample(settings, token):
    names = [
        "Nguyễn Minh Anh",
        "Lê Gia Bảo",
        "Phạm Thu Hà",
        "Trần Hoàng Nam",
        "Đặng Khánh Linh",
        "Vũ Quốc Huy",
        "Đỗ Như Quỳnh",
        "Bùi Đức Anh",
        "Hoàng Yến Nhi",
        "Lý Việt Phong",
        "Hồ Bảo Ngọc",
        "Lâm Mai Chi",
        "Trịnh Nhật Minh",
        "Phan Thùy Trang",
        "Ngô Quang Hải",
        "Lê Tú Anh",
        "Tạ Anh Thư",
        "Lưu Trung Kiên",
        "Trần Minh Khoa",
        "Võ Hồng Nhung",
        "Nguyễn Thành Long",
        "Cao Thảo Vy",
        "Lê Phương Uyên",
        "Hà Tuấn Đạt",
        "Đỗ Trọng Nghĩa",
        "Trần Mai Hương",
        "Phạm Trúc Linh",
        "Vũ Đức Duy",
        "Dương Lan Anh",
        "Đinh Thanh Tùng",
    ]
    profiles = {
        row["employee_no"]: row for row in (await call(settings, token, "employees"))["employees"]
    }
    sent = 0
    for index, name in enumerate(names):
        number = f"DEMO{index + 1:02}"
        row = profiles.get(number)
        if row is None:
            row = await call(
                settings,
                token,
                "employees",
                {
                    "employee_no": number,
                    "display_name": name,
                    "office_id": str(fixture_id("HN")),
                    "department_id": str(fixture_id("ENG")),
                    "manager_id": str(fixture_id("MGR01")),
                    "start_date": f"2027-01-{5 + index // 8:02}",
                },
            )
        if row["display_name"] != name:
            raise RuntimeError("Conflicting sample employee number")
        if row["invitation_status"] != "sent":
            await send(settings, token, row["id"], number.lower())
            sent += 1
    print(f"30 sample profiles ready. Sent {sent} new invitations to Mailpit.")


async def main(person: str):
    settings = load_settings()
    if settings.app_env != "local":
        raise RuntimeError("Sample invitations require a local stack")
    tenant = fixture_id("A")
    token = handle(settings, "session", tenant)
    async with await connect(settings) as conn:
        async with tenant_transaction(conn, tenant):
            result = await conn.execute(
                """
                INSERT INTO sessions (tenant_id, employee_id, account_id, token_digest, expires_at)
                SELECT tenant_id,employee_id,id,%s,now()+interval '5 minutes'
                FROM accounts WHERE tenant_id=%s AND id=%s AND disabled_at IS NULL
                RETURNING id
            """,
                (digest(settings, "lookup", token), tenant, fixture_id("account/HR01")),
            )
            row = await result.fetchone()
            if not row:
                raise RuntimeError("Missing local HR account. Run make seed first.")
        try:
            if person == "sample":
                await sample(settings, token)
            else:
                await send(settings, token, fixture_id(RECIPIENTS[person]), person)
                print("Invitation delivered to the local Mailpit inbox.")
        finally:
            async with tenant_transaction(conn, tenant):
                await conn.execute(
                    "UPDATE sessions SET revoked_at=now() WHERE tenant_id=%s AND id=%s",
                    (tenant, row[0]),
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("person", choices=[*RECIPIENTS, "sample"])
    asyncio.run(main(parser.parse_args().person))
