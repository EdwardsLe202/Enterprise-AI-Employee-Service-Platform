"""Exercise the HTTP boundary with the restricted login in the disposable check database."""

import asyncio
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from threading import Barrier
from uuid import uuid4

import psycopg
import pytest

from app.db.session import connect, tenant_transaction
from app.main import app
from app.modules.auth import router
from app.modules.auth.invitations import issue
from fixtures.employee_data import fixture_id

BASE = "/api/v1"
ORIGIN = "https://portal.example.test"
CHALLENGE = BASE + "/auth/invitations/challenge"
VERIFY = BASE + "/auth/invitations/verify"
SCHEDULE = BASE + "/me/schedule"
SESSION = BASE + "/auth/session"


def invite(inbox, company="A"):
    async def create():
        settings = app.state.settings
        async with await connect(settings) as conn, tenant_transaction(conn, fixture_id(company)):
            return await issue(
                conn,
                settings,
                fixture_id(company),
                fixture_id("EMP001"),
                "new@example.test",
                datetime.now(UTC) + timedelta(days=1),
            )

    invitation = asyncio.run(create())
    return invitation, inbox[-1][1].split("#token=")[1].split()[0]


def code(client, inbox, token):
    response = client.post(CHALLENGE, json={"token": token})
    assert response.status_code == 202
    assert inbox[-1][0] == "new@example.test"
    otp = re.search(r"\b[0-9]{6}\b", inbox[-1][1]).group()
    return {"challenge_id": response.json()["challenge_id"], "otp": otp}


def change(sql, values):
    with psycopg.connect() as conn:
        conn.execute(sql, values)


def test_identity_schedule_and_logout(browser):
    client, inbox = browser
    invitation, token = invite(inbox)
    assert client.get(SCHEDULE).status_code == 401
    assert (
        client.post(
            CHALLENGE, json={"token": token}, headers={"Origin": "https://other.example.test"}
        ).status_code
        == 403
    )
    invalid = client.post(CHALLENGE, json={"token": token, "recipient": "other@example.test"})
    assert invalid.status_code == 422 and token not in invalid.text
    payload = code(client, inbox, token)
    signed = client.post(VERIFY, json=payload)
    assert signed.status_code == 200
    cookie = signed.headers["set-cookie"].lower()
    assert all(flag in cookie for flag in ["secure", "httponly", "samesite=lax"])
    me = client.get(BASE + "/me")
    assert me.json() == signed.json()
    assert me.json()["display_name"] == "An"
    assert me.json()["capabilities"] == ["view_own_schedule", "view_own_tasks"]
    assert client.get(SCHEDULE, headers={"X-CSRF-Token": "stale"}).status_code == 401
    assert client.get(SCHEDULE).json()["date"] == me.json()["today"]
    result = client.get(SCHEDULE + "?date=2027-01-04")
    assert result.headers["cache-control"] == "no-store"
    data = result.json()
    assert data["manager"] == {"display_name": "Hà"}
    (meeting,) = data["appointments"]
    assert meeting["starts_at"].endswith("09:00:00+07:00")
    assert meeting["location"] == "First-floor reception"
    assert client.get(SCHEDULE + "?date=2027-01-05").json()["appointments"] == []
    assert client.get(BASE + "/me/tasks").json()["tasks"][0]["responsible_role"] == "LINE_MANAGER"
    for path in [SCHEDULE, BASE + "/me/tasks", BASE + "/me"]:
        assert client.get(path + "?employee_id=" + str(fixture_id("EMP002"))).status_code == 400
    assert client.post(VERIFY, json=payload).status_code == 401
    assert client.delete(SESSION).status_code == 403
    original = client.cookies["portal_session"]
    assert (
        client.delete(SESSION, headers={"X-CSRF-Token": me.json()["csrf_token"]}).status_code == 204
    )
    assert "portal_session" not in client.cookies
    assert client.get(SCHEDULE, headers={"cookie": f"portal_session={original}"}).status_code == 401
    with psycopg.connect() as conn:
        records = conn.execute(
            "SELECT action,decision FROM audit_log WHERE object_id=%s", (invitation,)
        ).fetchall()
        assert ("verify", "DENY") in records and ("sign_out", "ALLOW") in records


def test_resend_limits_and_failed_attempts(browser):
    client, inbox = browser
    _, token = invite(inbox)
    first = code(client, inbox, token)
    latest = code(client, inbox, token)
    assert client.post(VERIFY, json=first).status_code == 401
    blocked = client.post(CHALLENGE, json={"token": token})
    assert blocked.status_code == 202 and len(inbox) == 3
    wrong = dict(latest, otp=f"{(int(latest['otp']) + 1) % 1_000_000:06d}")
    for payload in [wrong, wrong, latest]:
        assert client.post(VERIFY, json=payload).status_code == 401


def test_invalid_expired_and_revoked_links(browser):
    client, inbox = browser
    invitation, token = invite(inbox)
    payload = code(client, inbox, token)
    change("UPDATE otp_challenges SET expires_at=now() WHERE invitation_id=%s", (invitation,))
    assert client.post(VERIFY, json=payload).status_code == 401
    payload = code(client, inbox, token)
    change("UPDATE invitations SET expires_at=now() WHERE id=%s", (invitation,))
    assert client.post(VERIFY, json=payload).status_code == 401
    _, fresh = invite(inbox)
    invite(inbox)
    count = len(inbox)
    for value in [token, fresh, "unknown"]:
        reply = client.post(CHALLENGE, json={"token": value})
        assert reply.status_code == 202
        assert set(reply.json()) == {"message", "challenge_id"}
        assert (
            client.post(
                VERIFY, json=dict(payload, challenge_id=reply.json()["challenge_id"])
            ).status_code
            == 401
        )
    assert len(inbox) == count


def test_only_one_concurrent_request_consumes_code(browser):
    client, inbox = browser
    invitation, token = invite(inbox)
    payload = code(client, inbox, token)
    start = Barrier(2)

    def verify(_):
        start.wait(timeout=5)
        return client.post(VERIFY, json=payload).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(verify, range(2))) == [200, 401]
    with psycopg.connect() as conn:
        assert conn.execute(
            "SELECT count(*) FROM sessions WHERE invitation_id=%s", (invitation,)
        ).fetchone() == (1,)


@pytest.mark.parametrize("reason", ["session", "invitation", "reissue", "activation"])
def test_permissions_rechecked_on_each_read(browser, reason):
    client, inbox = browser
    invitation, token = invite(inbox, "B")
    assert client.post(VERIFY, json=code(client, inbox, token)).json()["display_name"] == "David"
    assert client.get(SCHEDULE + "?date=2027-01-04").json()["manager"]["display_name"] == "Minh"
    if reason == "reissue":
        invite(inbox, "B")
    elif reason == "activation":
        change(
            "UPDATE employees SET lifecycle='ACTIVE' WHERE tenant_id=%s AND id=%s",
            (fixture_id("B"), fixture_id("EMP001")),
        )
    elif reason == "session":
        change("UPDATE sessions SET expires_at=now() WHERE invitation_id=%s", (invitation,))
    else:
        change("UPDATE invitations SET revoked_at=now() WHERE id=%s", (invitation,))
    try:
        for path in [SCHEDULE, BASE + "/me", BASE + "/me/tasks"]:
            assert client.get(path).status_code == 401
    finally:
        if reason == "activation":
            change(
                "UPDATE employees SET lifecycle='PRE_HIRE' WHERE tenant_id=%s AND id=%s",
                (fixture_id("B"), fixture_id("EMP001")),
            )


def test_schedule_failure_is_not_an_empty_day(browser, monkeypatch):
    client, inbox = browser
    _, token = invite(inbox)
    assert client.post(VERIFY, json=code(client, inbox, token)).status_code == 200

    async def unavailable(*args, **kwargs):
        raise psycopg.OperationalError("internal details")

    monkeypatch.setattr(router, "schedule_in_scope", unavailable)
    response = client.get(SCHEDULE)
    assert (
        response.status_code == 503
        and "appointments" not in response.text
        and "internal details" not in response.text
    )


def test_hr_issuance_is_authorized_and_idempotent(browser):
    from app.modules.auth.tokens import digest, handle

    client, inbox = browser
    tenant = fixture_id("A")
    settings = app.state.settings
    path = BASE + f"/hr/employees/{fixture_id('EMP001')}/invitations"
    body = {
        "recipient": "an@example.test",
        "expires_at": (datetime.now(UTC) + timedelta(days=1)).isoformat(),
    }
    assert client.post(path, json=body).status_code == 401
    for number in ["MGR01", "HR01"]:
        token = handle(settings, "session", tenant)
        change(
            """INSERT INTO sessions (tenant_id,employee_id,account_id,token_digest,expires_at)
            VALUES (%s,%s,%s,%s,now()+interval '1 minute')""",
            (
                tenant,
                fixture_id(number),
                fixture_id("account/" + number),
                digest(settings, "lookup", token),
            ),
        )
        headers = {
            "Cookie": f"portal_session={token}",
            "Idempotency-Key": str(uuid4()),
            "X-CSRF-Token": digest(settings, "csrf", token).hex(),
        }
        response = client.post(path, json=body, headers=headers)
        if number == "MGR01":
            assert response.status_code == 404 and not inbox
            continue
        assert response.status_code == 201 and set(response.json()) == {"id", "expires_at"}
        assert client.post(path, json=body, headers=headers).json() == response.json()
        assert (
            client.post(
                path, json=dict(body, recipient="alt@example.test"), headers=headers
            ).status_code
            == 409
        )
        assert len(inbox) == 1
        with psycopg.connect() as conn:
            assert conn.execute(
                "SELECT payload FROM outbox_events WHERE aggregate_id=%s", (response.json()["id"],)
            ).fetchall() == [({},)]


def test_account_capabilities_follow_live_grants_and_account_status(browser):
    from app.modules.auth.tokens import digest, handle

    client, _ = browser
    tenant = fixture_id("A")
    account = fixture_id("account/HR01")
    token = handle(app.state.settings, "session", tenant)
    change(
        """INSERT INTO sessions (tenant_id,employee_id,account_id,token_digest,expires_at)
              VALUES (%s,%s,%s,%s,now()+interval '1 minute')""",
        (tenant, fixture_id("HR01"), account, digest(app.state.settings, "lookup", token)),
    )
    headers = {"Cookie": f"portal_session={token}"}
    profile = client.get(BASE + "/me", headers=headers).json()
    assert profile["session_type"] == "account"
    assert profile["capabilities"] == [
        "view_own_schedule",
        "view_own_tasks",
        "issue_invitations",
        "manage_onboarding",
        "manage_documents",
    ]
    assert client.get(SCHEDULE + "?date=2027-01-04", headers=headers).json()["appointments"] == []
    assert client.get(BASE + "/me/tasks", headers=headers).json() == {"tasks": []}
    grant = fixture_id("role/HR01")
    try:
        change(
            "UPDATE role_grants SET revoked_at=now() WHERE tenant_id=%s AND id=%s", (tenant, grant)
        )
        reduced = client.get(BASE + "/me", headers=headers).json()
        assert reduced["capabilities"] == ["view_own_schedule", "view_own_tasks"]
        denied = client.post(
            BASE + f"/hr/employees/{fixture_id('EMP001')}/invitations",
            headers={
                **headers,
                "X-CSRF-Token": profile["csrf_token"],
                "Idempotency-Key": str(uuid4()),
            },
            json={
                "recipient": "an@example.test",
                "expires_at": (datetime.now(UTC) + timedelta(days=1)).isoformat(),
            },
        )
        assert denied.status_code == 404
        change(
            "UPDATE accounts SET disabled_at=now() WHERE tenant_id=%s AND id=%s", (tenant, account)
        )
        for endpoint in [BASE + "/me", SCHEDULE, BASE + "/me/tasks"]:
            assert client.get(endpoint, headers=headers).status_code == 401
    finally:
        change(
            "UPDATE accounts SET disabled_at=NULL WHERE tenant_id=%s AND id=%s", (tenant, account)
        )
        change(
            "UPDATE role_grants SET revoked_at=NULL WHERE tenant_id=%s AND id=%s", (tenant, grant)
        )
    assert (
        client.delete(
            SESSION, headers={**headers, "X-CSRF-Token": profile["csrf_token"]}
        ).status_code
        == 204
    )
    assert client.get(BASE + "/me", headers=headers).status_code == 401


def test_revocation_closes_session_and_blocks_pending_otp(browser):
    client, inbox = browser
    invitation, token = invite(inbox)
    assert client.post(VERIFY, json=code(client, inbox, token)).is_success
    pending = code(client, inbox, token)
    assert client.get(SCHEDULE).is_success
    from app.modules.auth.tokens import digest, handle

    tenant = fixture_id("A")
    credential = handle(app.state.settings, "session", tenant)
    change(
        """INSERT INTO sessions (tenant_id,employee_id,account_id,token_digest,expires_at)
            VALUES (%s,%s,%s,%s,now()+interval '1 minute')""",
        (
            tenant,
            fixture_id("HR01"),
            fixture_id("account/HR01"),
            digest(app.state.settings, "lookup", credential),
        ),
    )
    headers = {
        "Cookie": f"portal_session={credential}",
        "Idempotency-Key": str(uuid4()),
        "X-CSRF-Token": digest(app.state.settings, "csrf", credential).hex(),
    }
    path = f"{BASE}/hr/invitations/{invitation}/revoke"
    assert client.post(path, json={}, headers={"Idempotency-Key": str(uuid4())}).status_code == 403
    result = client.post(path, json={}, headers=headers)
    assert result.is_success and result.json()["revoked_at"]
    assert client.post(path, json={}, headers=headers).json() == result.json()
    assert client.get(SCHEDULE).status_code == 401
    assert client.post(VERIFY, json=pending).status_code == 401
