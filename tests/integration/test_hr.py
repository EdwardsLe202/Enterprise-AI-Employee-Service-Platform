"""Use disposable accounts and the normal restricted API connection."""

from uuid import uuid4

import psycopg
import pytest

from app.main import app
from app.modules.auth.tokens import digest, handle
from fixtures.employee_data import fixture_id

TENANT = fixture_id("A")
OFFICE = str(fixture_id("HN"))
HR = "/api/v1/hr"
EMPLOYEES = HR + "/employees"
AN = EMPLOYEES + "/" + str(fixture_id("EMP001"))


def account(number="HR01"):
    settings = app.state.settings
    token = handle(settings, "session", TENANT)
    with psycopg.connect() as conn:
        conn.execute(
            """INSERT INTO sessions (tenant_id,employee_id,account_id,token_digest,expires_at)
            VALUES (%s,%s,%s,%s,now()+interval '1 minute')""",
            (
                TENANT,
                fixture_id(number),
                fixture_id("account/" + number),
                digest(settings, "lookup", token),
            ),
        )
    return {
        "Cookie": f"portal_session={token}",
        "X-CSRF-Token": digest(settings, "csrf", token).hex(),
    }


@pytest.fixture
def hr(browser):
    client, _ = browser
    client.headers.update(account())
    return client


def key():
    return {"Idempotency-Key": str(uuid4())}


def data():
    return {
        "employee_no": uuid4().hex,
        "display_name": "Lan",
        "office_id": OFFICE,
        "department_id": str(fixture_id("ENG")),
        "manager_id": str(fixture_id("MGR01")),
        "start_date": "2027-02-04",
    }


def test_directory_and_profile_scope(browser):
    client, _ = browser
    for path in [HR + "/directory", EMPLOYEES, AN]:
        assert client.get(path).status_code == 401
        assert client.get(path, headers=account("MGR01")).status_code == 403
    client.headers.update(account())
    directory = client.get(HR + "/directory").json()
    assert [m["name"] for m in directory["managers"]] == ["Hà"]
    assert [o["id"] for o in directory["offices"]] == [OFFICE]
    assert client.get(AN).json()["display_name"] == "An"
    assert client.get(EMPLOYEES + "?office_id=" + str(fixture_id("HCM"))).status_code == 404
    assert client.get(EMPLOYEES + "?start_date=2027-01-01&start_date=2027-01-02").status_code == 400
    assert client.get(EMPLOYEES + "?tenant=A").status_code == 400


def test_initial_assignment_and_replay(hr):
    payload, headers = data(), key()
    assert hr.post(EMPLOYEES, json=payload).status_code == 400
    assert (
        hr.post(EMPLOYEES, json=payload, headers={**headers, "X-CSRF-Token": "wrong"}).status_code
        == 403
    )
    for field, number in [
        ("manager_id", "MGR02"),
        ("manager_id", "HR01"),
        ("office_id", "HCM"),
        ("department_id", "unknown"),
    ]:
        assert (
            hr.post(
                EMPLOYEES, json={**payload, field: str(fixture_id(number))}, headers=headers
            ).status_code
            == 404
        )
    result = hr.post(EMPLOYEES, json=payload, headers=headers)
    assert result.status_code == 201
    assert result.json()["manager"] == "Hà"
    assert hr.post(EMPLOYEES, json=payload, headers=headers).json() == result.json()
    assert hr.post(EMPLOYEES, json=payload, headers=key()).status_code == 409
    assert (
        hr.post(EMPLOYEES, json=dict(payload, display_name="Y"), headers=headers).status_code == 409
    )
    assert (
        result.json()
        in hr.get(
            EMPLOYEES, params={"office_id": OFFICE, "start_date": payload["start_date"]}
        ).json()["employees"]
    )


def test_office_grant_rechecked_on_save(hr):
    assert hr.get(AN).is_success
    with psycopg.connect(autocommit=True) as conn:
        try:
            conn.execute(
                "UPDATE role_grants SET revoked_at=now() WHERE tenant_id=%s AND employee_id=%s",
                (TENANT, fixture_id("HR01")),
            )
            assert hr.get(AN).status_code == 403
            assert hr.post(EMPLOYEES, json=data(), headers=key()).status_code == 403
        finally:
            conn.execute(
                "UPDATE role_grants SET revoked_at=NULL WHERE tenant_id=%s AND employee_id=%s",
                (TENANT, fixture_id("HR01")),
            )


@pytest.mark.parametrize("kind", ["WELCOME", "ORIENTATION"])
def test_schedule_rejects_a_stale_window(hr, kind):
    new = hr.post(EMPLOYEES, json=data(), headers=key()).json()
    path = EMPLOYEES + "/" + new["id"]
    payload = {
        "kind": kind,
        "office_id": OFFICE,
        "location": "Hall",
        "starts_at": "2027-02-04T08:00:00+07:00",
        "ends_at": "2027-02-04T09:00:00+07:00",
    }
    create = path + "/appointments"
    for changed in [
        {"office_id": str(fixture_id("HCM"))},
        {"kind": "BAD"},
        {"ends_at": payload["starts_at"]},
        {"starts_at": "2027-02-04T08:00:00"},
    ]:
        assert hr.post(create, json=payload | changed, headers=key()).status_code in (404, 422)
    headers = key()
    result = hr.post(create, json=payload, headers=headers)
    assert result.status_code == 201
    assert hr.post(create, json=payload, headers=headers).json() == result.json()
    (first,) = hr.get(path).json()["appointments"]
    (second,) = hr.get(path).json()["appointments"]
    url = HR + "/appointments/" + first["id"]
    headers = key()
    update = {"version": first["version"], "starts_at": "2027-02-04T08:30:00+07:00"}
    saved = hr.patch(url, json=update, headers=headers)
    assert saved.status_code == 200 and saved.json()["version"] == 2
    assert hr.patch(url, json=update, headers=headers).json() == saved.json()
    conflict = hr.patch(
        url, json={"version": second["version"], "location": "Room B"}, headers=key()
    )
    assert conflict.status_code == 409 and conflict.json()["error"]["type"] == "stale_version"
    (latest,) = hr.get(path).json()["appointments"]
    assert latest["starts_at"] == saved.json()["starts_at"] and latest["location"] == "Hall"
    assert hr.patch(
        url, json={"version": latest["version"], "location": "Room B"}, headers=key()
    ).is_success


def test_local_handoff_is_single_use_and_unavailable_outside_local(browser, monkeypatch):
    import asyncio

    from fixtures.hr_login import main

    client, inbox = browser
    url = "/api/v1/auth/local-hr"
    assert client.post(url, json={"token": "sample"}).status_code == 404
    monkeypatch.setenv("APP_ENV", "local")
    monkeypatch.setattr(app.state.settings, "app_env", "local")
    asyncio.run(main())
    link = inbox[-1][1].split("#hr=")[1].strip()
    assert client.post(url, json={"token": "sample"}).status_code == 401
    assert client.post(url, json={"token": link}).status_code == 204
    assert client.post(url, json={"token": link}).status_code == 401
    assert client.get(AN).is_success


def test_office_transfer_changes_session_scope_and_denies_old_links(hr):
    profile = hr.get("/api/v1/me").json()
    assert profile["hr_offices"] == [OFFICE]
    meeting = hr.get(AN).json()["appointments"][0]
    other = uuid4()
    with psycopg.connect(autocommit=True) as conn:
        conn.execute(
            """INSERT INTO offices (tenant_id,id,code,name,timezone)
                        VALUES (%s,%s,'OTHER','Other','Asia/Ho_Chi_Minh')""",
            (TENANT, other),
        )
        try:
            conn.execute(
                "UPDATE role_grants SET office_id=%s WHERE tenant_id=%s AND employee_id=%s",
                (other, TENANT, fixture_id("HR01")),
            )
            next_profile = hr.get("/api/v1/me").json()
            assert next_profile["capabilities"] == profile["capabilities"]
            assert next_profile["hr_offices"] == [str(other)]
            assert hr.get(AN).status_code == 404
            assert hr.get(EMPLOYEES).json()["employees"] == []
            assert hr.get(HR + "/directory").json()["managers"] == []
            assert (
                hr.patch(
                    HR + "/appointments/" + meeting["id"],
                    headers=key(),
                    json={"version": meeting["version"], "location": "Other"},
                ).status_code
                == 404
            )
        finally:
            conn.execute(
                "UPDATE role_grants SET office_id=%s WHERE tenant_id=%s AND employee_id=%s",
                (OFFICE, TENANT, fixture_id("HR01")),
            )
            conn.execute("DELETE FROM offices WHERE tenant_id=%s AND id=%s", (TENANT, other))
