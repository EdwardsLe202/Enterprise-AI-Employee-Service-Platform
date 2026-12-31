"""Exercise manager access using normal HTTP sessions against the restricted database role."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import psycopg
import pytest

from fixtures.employee_data import fixture_id
from tests.integration.accounts import account

BASE = "/api/v1"
LIST = BASE + "/manager/onboarding"
HR = BASE + "/hr/employees"
AN = str(fixture_id("EMP001"))
TENANT = fixture_id("A")


def detail(employee):
    return f"{BASE}/employees/{employee}/onboarding"


def complete(task):
    return f"{BASE}/tasks/{task}/complete"


def headers(actor):
    return {**actor, "Idempotency-Key": str(uuid4())}


@pytest.fixture
def hire(browser):
    client, _ = browser
    result = client.post(
        HR,
        headers=headers(account()),
        json={
            "employee_no": uuid4().hex,
            "display_name": "Lan",
            "office_id": str(fixture_id("HN")),
            "department_id": str(fixture_id("ENG")),
            "manager_id": str(fixture_id("MGR01")),
            "start_date": "2026-01-02",
        },
    )
    assert result.status_code == 201
    employee = result.json()["id"]
    with psycopg.connect() as conn:
        conn.execute(
            """INSERT INTO onboarding_tasks (tenant_id,employee_id,task_code,label,responsible_role)
            VALUES (%s,%s,'GREET','Welcome','LINE_MANAGER'),(%s,%s,'DEVICE_PICKUP','Device','LINE_MANAGER')""",
            (TENANT, employee, TENANT, employee),
        )
    return employee


def transfer(manager="MGR03", effective="now"):
    return {
        "manager_id": str(fixture_id(manager)),
        "department_id": str(fixture_id("ENG")),
        "version": 1,
        "valid_from_at": effective,
    }


def test_manager_scope_filters_and_minimal_fields(browser):
    client, _ = browser
    ha = account("MGR01")
    assert client.get(LIST).status_code == 401
    assert client.get(LIST, headers=account()).status_code == 403
    assert "view_reports" in client.get(BASE + "/me", headers=ha).json()["capabilities"]
    for query in ["?date=2027-01-01&date=2027-01-02", "?manager_id=other", "?as_of_at=2026-01-01"]:
        assert client.get(LIST + query, headers=ha).status_code == 400
    assert client.get(LIST + "?limit=101", headers=ha).status_code == 422
    first = client.get(LIST + "?limit=1", headers=ha).json()
    assert len(first["items"]) == 1 and first["next_cursor"]
    rest = client.get(LIST + "?cursor=" + first["next_cursor"], headers=ha).json()["items"]
    assert rest and first["items"][0]["id"] not in [row["id"] for row in rest]
    for day, count in [("2027-01-04", 1), ("2027-01-05", 0)]:
        rows = client.get(LIST + "?date=" + day, headers=ha).json()["items"]
        an = next(row for row in rows if row["id"] == AN)
        assert set(an) == {
            "id",
            "employee_no",
            "display_name",
            "office",
            "timezone",
            "start_date",
            "manager",
            "appointments",
            "tasks",
        }
        assert len(an["appointments"]) == count
        assert [t["responsible_role"] for t in an["tasks"] if t["can_complete"]] == ["LINE_MANAGER"]
    assert client.get(detail(AN), headers=account()).is_success
    assert client.get(detail(AN), headers=account("MGR03")).status_code == 404
    # The same UUID exists in both tenants. A manager in B sees David only.
    other = account("MGR02", fixture_id("B"))
    assert client.get(detail(AN), headers=other).json()["display_name"] == "David"
    assert client.get(detail(fixture_id("EMP002")), headers=other).status_code == 404


def test_completion_checks_owner_and_replay(browser, hire):
    client, _ = browser
    ha = account("MGR01")
    tasks = client.get(detail(hire), headers=ha).json()["tasks"]
    greeting = next(task for task in tasks if task["can_complete"])
    pickup = next(task for task in tasks if not task["can_complete"])
    for task in [pickup, *client.get(detail(AN), headers=ha).json()["tasks"]]:
        if not task["can_complete"]:
            assert (
                client.post(complete(task["id"]), headers=headers(ha), json={}).status_code == 403
            )
    url = complete(greeting["id"])
    assert client.post(url, headers=headers(account("MGR03")), json={}).status_code == 404
    assert client.post(url, headers=headers(account()), json={}).status_code == 403
    assert client.post(url, headers=ha, json={}).status_code == 400
    assert (
        client.post(url, headers={**headers(ha), "X-CSRF-Token": "wrong"}, json={}).status_code
        == 403
    )
    assert client.post(url, headers=headers(ha), json={"completed_by": AN}).status_code == 422
    write = headers(ha)
    saved = client.post(url, headers=write, json={})
    assert (
        saved.status_code == 200
        and saved.json()["completed_at"]
        and not saved.json()["can_complete"]
    )
    assert client.post(url, headers=write, json={}).json() == saved.json()
    assert client.post(url, headers=headers(ha), json={}).status_code == 409
    with psycopg.connect() as conn:
        assert conn.execute(
            "SELECT completed_by FROM onboarding_tasks WHERE id=%s", (greeting["id"],)
        ).fetchone() == (fixture_id("MGR01"),)
        assert conn.execute(
            "SELECT count(*) FROM audit_log WHERE object_id=%s", (greeting["id"],)
        ).fetchone() == (1,)
    assert client.post(
        f"{HR}/{hire}/assignments", headers=headers(account()), json=transfer()
    ).is_success
    assert client.post(url, headers=write, json={}).status_code == 404


def test_transfer_exact_boundary_and_conflicts(browser, hire):
    client, _ = browser
    old, new = account("MGR01"), account("MGR03")
    url = f"{HR}/{hire}/assignments"
    hr = account()
    assert client.post(url, headers=headers(old), json=transfer()).status_code == 403
    for manager in ["MGR02", "HR01"]:
        assert client.post(url, headers=headers(hr), json=transfer(manager)).status_code == 404
    assert client.post(url, headers=headers(hr), json=transfer("MGR01")).status_code == 409
    assert (
        client.post(
            url, headers=headers(hr), json=transfer(effective="2026-10-10T00:00:00")
        ).status_code
        == 422
    )
    stamp = datetime.now(UTC) + timedelta(days=1)
    data = transfer(effective=stamp.isoformat())
    write = headers(hr)
    result = client.post(url, headers=write, json=data)
    assert result.status_code == 201 and result.json()["version"] == 2
    assert client.post(url, headers=write, json=data).json() == result.json()
    assert client.post(url, headers=write, json=transfer()).status_code == 409
    assert client.post(url, headers=headers(hr), json=data).status_code == 409
    assert client.get(detail(hire), headers=old).is_success
    assert client.get(detail(hire), headers=new).status_code == 404
    with psycopg.connect() as conn:
        for delta, manager in [(-1, "MGR01"), (0, "MGR03"), (1, "MGR03")]:
            at = stamp + timedelta(microseconds=delta)
            assert conn.execute(
                """SELECT manager_id FROM assignments WHERE tenant_id=%s AND employee_id=%s
                AND tstzrange(valid_from_at,valid_to_at,'[)') @> %s""",
                (TENANT, hire, at),
            ).fetchall() == [(fixture_id(manager),)]
        assert conn.execute(
            "SELECT count(*) FROM outbox_events WHERE aggregate_id=%s AND event_type='employee.transferred'",
            (hire,),
        ).fetchone() == (1,)


def test_immediate_transfer_blocks_previous_manager_on_next_read_and_write(browser, hire):
    client, _ = browser
    old, new = account("MGR01"), account("MGR03")
    before = client.get(detail(hire), headers=old).json()
    task = next(t for t in before["tasks"] if t["can_complete"])
    assert (
        client.post(
            f"{HR}/{hire}/assignments", headers=headers(account()), json=transfer()
        ).status_code
        == 201
    )
    assert client.get(detail(hire), headers=old).status_code == 404
    rows = client.get(LIST + "?date=2026-01-02", headers=old).json()["items"]
    assert hire not in [row["id"] for row in rows]
    assert client.post(complete(task["id"]), headers=headers(old), json={}).status_code == 404
    assert client.get(detail(hire), headers=new).json()["manager"] == "Mai"
    assert client.post(complete(task["id"]), headers=headers(new), json={}).is_success


def test_manager_grant_rechecked_after_revocation(browser):
    client, _ = browser
    ha = account("MGR01")
    assert client.get(detail(AN), headers=ha).status_code == 200
    grant = fixture_id("role/MGR01")
    with psycopg.connect(autocommit=True) as conn:
        try:
            conn.execute(
                "UPDATE role_grants SET revoked_at=now() WHERE tenant_id=%s AND id=%s",
                (TENANT, grant),
            )
            assert "view_reports" not in client.get(BASE + "/me", headers=ha).json()["capabilities"]
            assert client.get(LIST, headers=ha).status_code == 403
            assert client.get(detail(AN), headers=ha).status_code == 403
            assert (
                client.post(
                    complete(fixture_id("greet/EMP001")), headers=headers(ha), json={}
                ).status_code
                == 403
            )
        finally:
            conn.execute(
                "UPDATE role_grants SET revoked_at=NULL WHERE tenant_id=%s AND id=%s",
                (TENANT, grant),
            )


def test_local_manager_handoff_requires_its_own_purpose(browser, monkeypatch):
    import asyncio

    from app.main import app
    from fixtures.hr_login import main

    client, inbox = browser
    url = BASE + "/auth/local-manager"
    assert client.post(url, json={"token": "synthetic"}).status_code == 404
    monkeypatch.setenv("APP_ENV", "local")
    monkeypatch.setattr(app.state.settings, "app_env", "local")
    asyncio.run(main("ha"))
    body = {"token": inbox[-1][1].split("#manager=")[1].strip()}
    assert client.post(BASE + "/auth/local-hr", json=body).status_code == 401
    assert client.post(url, json=body).status_code == 204
    assert client.post(url, json=body).status_code == 401
    assert client.get(LIST).is_success
    assert client.get(HR).status_code == 403
