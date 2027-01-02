"""Exercise the document lifecycle through the restricted API login."""

import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import psycopg
import pytest

from app.modules.documents import publication
from fixtures.employee_data import fixture_id
from tests.integration.accounts import account
from tests.integration.test_invitation import VERIFY, code, invite

BASE = "/api/v1"
HR = BASE + "/hr/documents"
VERSIONS = BASE + "/hr/document-versions/"
READ = BASE + "/document-versions/"
FAQ = BASE + "/document-faqs"
START = "2027-01-01"
DAY = "?date=" + START
OFFICE = str(fixture_id("HN"))
TENANT = fixture_id("A")


def key():
    return {"Idempotency-Key": str(uuid4())}


def scope(role="EMPLOYEE", office=OFFICE):
    return {"office_id": office, "audience_code": role}


def row():
    return {
        "code": "IT-" + uuid4().hex.upper(),
        "title": "Office guide",
        "filename": "test.md",
        "revision": 1,
        "markdown": "# Guide\n\n## Điều 1\n\nVisit the IT desk.\n",
        "valid_from_date": START,
        "audiences": [scope()],
        "faqs": [{"clause": "C1", "question": "Where?", "answer": "Visit the IT desk."}],
        "evidence": {"source": "private-notes"},
    }


@pytest.fixture
def hr(browser):
    client, _ = browser
    client.headers.update(account())
    return client


def batch(client, *items, headers=None):
    response = client.post(HR + "/import", json={"items": items}, headers=headers or key())
    assert response.status_code == 200, response.text
    return response.json()["items"]


def action(client, vid, verb, num, headers=None, **extra):
    return client.post(
        VERSIONS + vid + "/" + verb,
        json={"document_version": num, **extra},
        headers=headers or key(),
    )


def test_upload_and_draft_history(hr):
    data = row()
    payload = {k: data[k] for k in ("code", "title")}
    headers = key()
    assert hr.post(HR, json=payload).status_code == 400
    assert hr.post(HR, json=payload, headers=headers | {"X-CSRF-Token": "bad"}).status_code == 403
    result = hr.post(HR, json=payload, headers=headers)
    assert result.status_code == 201, result.text
    assert hr.post(HR, json=payload, headers=headers).json() == result.json()
    url = HR + "/" + result.json()["id"] + "/versions"
    metadata = {
        "document_version": 1,
        "revision": 1,
        "valid_from_date": START,
        "audiences": [scope()],
    }

    def send(raw=b"# Policy", name="policy.md", **changes):
        return hr.post(
            url,
            files={"file": (name, raw, "text/markdown")},
            data={"metadata": json.dumps(metadata | changes)},
            headers=key(),
        )

    for bad in (b"", b"  ", b"\xff", b"\x00", b"x" * 524289):
        assert send(bad).status_code == 422
    assert send(name="a.pdf").status_code == 422
    assert send(valid_to_date=START).status_code == 422
    assert send(audiences=[scope(office=str(fixture_id("A/HCM")))]).status_code == 404
    assert hr.get(url).json()["items"] == []
    new = send()
    assert new.status_code == 201, new.text
    assert new.json()["content_digest"] == hashlib.sha256(b"# Policy").hexdigest()
    assert send().status_code == 200
    assert send(b"# Changed").status_code == 409
    assert send(valid_from_date="2027-01-02").status_code == 409
    vid = new.json()["id"]
    assert hr.get(READ + vid + DAY).status_code == 404
    assert hr.get(url).json()["items"] == [new.json()]
    assert hr.get(
        HR, params={"office_id": OFFICE, "status": "DRAFT", "search": data["code"]}
    ).json()["items"] == [new.json()]
    assert hr.get(HR + "?status=DRAFT&status=APPROVED").status_code == 400
    edit = {"document_version": 2, "valid_from_date": START, "audiences": [scope("INVITEE")]}
    assert hr.patch(VERSIONS + vid, json=edit, headers=key()).json()["document_version"] == 3
    assert hr.patch(VERSIONS + vid, json=edit, headers=key()).status_code == 409
    assert action(hr, vid, "approve", 2).status_code == 409
    assert action(hr, vid, "approve", 3).status_code == 200
    assert (
        hr.patch(VERSIONS + vid, json=edit | {"document_version": 4}, headers=key()).status_code
        == 409
    )
    assert hr.get(READ + vid + DAY).status_code == 404


def test_mixed_batch_and_scoped_replay(hr):
    data = row()
    headers = key()
    invalid = row() | {"audiences": [scope(office=str(fixture_id("HCM")))]}
    unsupported = row() | {"markdown": "# Missing clause"}
    items = [data, invalid, unsupported, {}, data | {"markdown": data["markdown"] + "\n"}, data]
    results = batch(hr, *items, headers=headers)
    assert [r["outcome"] for r in results] == [
        "created",
        "invalid",
        "invalid",
        "invalid",
        "conflicting",
        "unchanged",
    ]
    assert results == batch(hr, *items, headers=headers)
    assert hr.post(HR + "/import", json={"items": [data]}, headers=headers).status_code == 409
    assert batch(hr, invalid | {"audiences": [scope()]})[0]["outcome"] == "created"
    vid = results[0]["version_id"]
    assert hr.get(VERSIONS + vid).json()["evidence"] == data["evidence"]
    manager = account("MGR01")
    assert hr.get(VERSIONS + vid, headers=manager).status_code == 403
    assert (
        hr.post(HR + "/import", headers=manager | key(), json={"items": [data]}).status_code == 403
    )


def test_replacement_revocation_and_faq(hr):
    data = row()
    first = batch(hr, data)[0]["version_id"]
    assert action(hr, first, "approve", 2).json()["job_action"] == "INDEX"
    faq = next(
        q for q in hr.get(FAQ + DAY + "&limit=100").json()["items"] if q["version_id"] == first
    )
    link = FAQ + "/" + faq["id"]
    assert hr.get(link + DAY).json()["answer"] == "Visit the IT desk."
    assert "private-notes" not in hr.get(READ + first + DAY).text
    other = account("MGR02", fixture_id("B"))
    for path in [link, READ + first]:
        assert hr.get(path + DAY, headers=other).status_code == 404
    second = batch(hr, data | {"revision": 2, "document_version": 3})[0]["version_id"]
    assert action(hr, second, "approve", 4).status_code == 409
    headers = key()
    for _ in range(2):
        response = action(hr, second, "approve", 4, headers, replace_version_id=first)
        assert response.status_code == 200, response.text
        assert response.json()["document_version"] == 5
    old = hr.get(VERSIONS + first).json()
    assert old["replaced_by"] == second and old["job_action"] == "REMOVE"
    assert hr.get(link + DAY).status_code == 404
    assert hr.get(READ + first + DAY).status_code == 404
    assert hr.get(READ + first + "/file" + DAY).status_code == 404
    new = next(
        q for q in hr.get(FAQ + DAY + "&limit=100").json()["items"] if q["version_id"] == second
    )
    assert action(hr, second, "revoke", 5).json()["job_status"] == "PENDING"
    assert hr.get(FAQ + "/" + new["id"] + DAY).status_code == 404
    assert not any(q["version_id"] in (first, second) for q in hr.get(FAQ + DAY).json()["items"])


def test_pickup_dates_and_revoked_citation(browser):
    client, inbox = browser
    _, token = invite(inbox)
    assert client.post(VERIFY, json=code(client, inbox, token)).is_success
    headers = account()
    data = row() | {"code": "IT-001", "valid_from_date": "2026-01-01", "valid_to_date": START}

    def draft(item):
        return batch(client, item, headers=headers | key())[0]["version_id"]

    first = draft(data)
    assert action(client, first, "approve", 2, headers | key()).is_success
    second = draft(
        data
        | {
            "revision": 2,
            "document_version": 3,
            "audiences": [scope("INVITEE"), scope()],
            "valid_from_date": START,
            "valid_to_date": "2027-02-01",
        }
    )
    assert action(client, second, "approve", 4, headers | key()).is_success
    past = "?date=2026-12-31"
    assert client.get(READ + first + past, headers=headers).status_code == 200
    assert client.get(READ + first + past).status_code == 404
    assert client.get(READ + first + DAY, headers=headers).status_code == 404
    assert client.get(READ + second + past).status_code == 404
    assert client.get(READ + second + DAY).status_code == 200
    assert client.get(READ + second + "?date=2027-02-01").status_code == 404
    with psycopg.connect() as conn:
        section = conn.execute(
            """INSERT INTO document_sections
            (tenant_id,document_version_id,section_code,heading,source_locator,body)
            VALUES(%s,%s,'S1','Pickup','L5','Visit the IT desk.') RETURNING id""",
            (TENANT, second),
        ).fetchone()[0]
    path = BASE + "/document-sections/" + str(section) + DAY
    assert client.get(path).json()["heading"] == "Pickup"
    assert client.get(path, headers=account("MGR02", fixture_id("B"))).status_code == 404
    assert str(section) in client.get(BASE + "/documents" + DAY).text
    assert action(client, second, "revoke", 5, headers | key()).is_success
    assert client.get(path).status_code == 404
    assert str(section) not in client.get(BASE + "/documents" + DAY).text


def test_atomic_rollback_and_racing_reviewers(hr, monkeypatch):
    vid = batch(hr, row())[0]["version_id"]

    async def fail(*args):
        await enqueue(*args)
        raise psycopg.OperationalError("simulated job failure")

    enqueue = publication.enqueue
    headers = key()
    with monkeypatch.context() as patch:
        patch.setattr(publication, "enqueue", fail)
        assert action(hr, vid, "approve", 2, headers).status_code == 503
    before = hr.get(VERSIONS + vid).json()
    assert before["status"] == "DRAFT" and before["job_action"] is None
    with ThreadPoolExecutor(2) as pool:
        codes = list(
            pool.map(lambda k: action(hr, vid, "approve", 2, k).status_code, [headers, key()])
        )
    assert sorted(codes) == [200, 409]
    assert hr.get(VERSIONS + vid).json()["document_version"] == 3
    with psycopg.connect() as conn:
        assert conn.execute(
            "SELECT count(*) FROM document_jobs WHERE document_version_id=%s", (vid,)
        ).fetchone() == (1,)


def test_openapi_documents(browser):
    client, _ = browser
    doc = client.get("/openapi.json").json()
    ops = [
        op
        for path in doc["paths"].values()
        for op in path.values()
        if "Documents" in op.get("tags", [])
    ]
    assert len(ops) == 17
    mixed = next(s for k, s in doc["components"]["schemas"].items() if k.startswith("Body_mixed_"))
    props = mixed["properties"]
    assert props["files"]["items"]["format"] == "binary"
    assert "contentMediaType" not in props["metadata"]
    assert json.loads(props["metadata"]["example"])[0]["code"]
    item = props["metadata"]["contentSchema"]["items"]
    assert set(item["required"]) == {"code", "title", "revision", "valid_from_date", "audiences"}
    upload = next(
        s for k, s in doc["components"]["schemas"].items() if k.startswith("Body_upload_")
    )
    meta = upload["properties"]["metadata"]
    assert meta["type"] == "string" and "contentMediaType" not in meta
    assert meta["contentSchema"]["$ref"].endswith("/Metadata")
    assert json.loads(meta["example"])["audiences"]
    for op in ops:
        assert op["summary"] and "Try it out" in op["description"]
        assert op["security"] == [{"PortalSession": []}]
        assert {"400", "401", "404", "422", "503"} <= op["responses"].keys()
        if "requestBody" in op:
            assert {"X-CSRF-Token", "Idempotency-Key"} <= {
                p["name"] for p in op["parameters"] if p["required"]
            }


def test_same_code_different_tenant_and_office(browser):
    client, _ = browser
    b = fixture_id("B")
    grants = []
    with psycopg.connect() as db:
        for tenant, number, office in [(TENANT, "MGR03", "A/HCM"), (b, "MGR02", "HCM")]:
            inserted = db.execute(
                """INSERT INTO role_grants (tenant_id,employee_id,role_code,office_id,granted_at)
                VALUES(%s,%s,'HR_OPERATIONS',%s,now()) RETURNING id""",
                (tenant, fixture_id(number), fixture_id(office)),
            )
            grants.append((tenant, inserted.fetchone()[0]))
    try:
        data = row()
        hcm = account("MGR03")
        other = account("MGR02", b)
        hn = account()
        for headers, office in [(hcm, "A/HCM"), (other, "HCM")]:
            item = data | {"audiences": [scope(office=str(fixture_id(office)))]}
            vid = batch(client, item, headers=headers | key())[0]["version_id"]
            assert action(client, vid, "approve", 2, headers | key()).is_success
            assert client.get(VERSIONS + vid, headers=headers).status_code == 200
            assert client.get(READ + vid + DAY, headers=hn).status_code == 404
            assert client.get(READ + vid + "/file" + DAY, headers=hn).status_code == 404
            assert client.get(VERSIONS + vid + "/file", headers=hn).status_code == 404
            assert client.get(VERSIONS + vid, headers=hn).status_code == 404
            for path in [HR, BASE + "/documents" + DAY, FAQ + DAY]:
                assert data["code"] not in client.get(path, headers=hn).text
        assert client.get(READ + vid + DAY, headers=other).status_code == 200
        assert client.get(VERSIONS + vid, headers=hcm).status_code == 404
    finally:
        with psycopg.connect() as db:
            for tenant, grant in grants:
                db.execute("DELETE FROM role_grants WHERE tenant_id=%s AND id=%s", (tenant, grant))


def test_failed_replacement_restores_prior_access(hr):
    data = row()
    one = batch(hr, data | {"valid_to_date": "2027-02-01"})[0]["version_id"]
    assert action(hr, one, "approve", 2).is_success
    two = batch(hr, data | {"revision": 2, "document_version": 3, "valid_from_date": "2027-02-01"})[
        0
    ]["version_id"]
    assert action(hr, two, "approve", 4).is_success
    three = batch(hr, data | {"revision": 3, "document_version": 5})[0]["version_id"]
    assert action(hr, three, "approve", 6, replace_version_id=one).status_code == 409
    assert hr.get(READ + one + DAY).status_code == 200
    assert hr.get(VERSIONS + one).json()["job_action"] == "INDEX"
    assert hr.get(VERSIONS + three).json()["document_version"] == 6
    page = hr.get(HR, params={"limit": 1, "search": data["code"]}).json()
    assert page["next_cursor"] == page["items"][0]["id"]
    more = hr.get(
        HR, params={"limit": 2, "search": data["code"], "cursor": page["next_cursor"]}
    ).json()
    assert more["next_cursor"] is None and len(more["items"]) == 2
