"""Explicit acceptance run on a fresh disposable database. Requires a read-only bundle."""

import os
from pathlib import Path

import psycopg

from fixtures.employee_data import fixture_id, insert
from scripts.documents.import_rows import rows
from tests.integration.accounts import account
from tests.integration.test_documents import DAY, FAQ, HR, TENANT, VERSIONS, action, batch


def test_isolated_import(browser):
    client, _ = browser
    mode = os.environ["POLICY_DATASET"]
    assert mode in {"library", "volume"}
    volume = mode == "volume"
    with psycopg.connect() as db:
        assert db.execute("SELECT count(*) FROM documents").fetchone() == (0,)
        offices = dict(
            db.execute("SELECT code,id FROM offices WHERE tenant_id=%s", (TENANT,)).fetchall()
        )
        assert offices["HCM"] != fixture_id("HCM")
        insert(
            db,
            "role_grants",
            "import/HR01",
            tenant_id=TENANT,
            employee_id=fixture_id("HR01"),
            role_code="HR_OPERATIONS",
            office_id=offices["HCM"],
            granted_at="2026-01-01",
        )
    client.headers.update(account())
    data = list(rows(Path("/bundle"), offices, volume=volume))
    expected = 500 if volume else 34
    assert len(data) == expected
    for outcome in ("created", "unchanged"):
        results = []
        for start in range(0, len(data), 100):
            results.extend(batch(client, *data[start : start + 100]))
        assert all(r["outcome"] == outcome for r in results), [
            r for r in results if r["outcome"] != outcome
        ][:3]
        assert len({r["version_id"] for r in results}) == expected
    with psycopg.connect() as db:
        assert db.execute("SELECT count(*) FROM document_versions").fetchone() == (expected,)
        assert db.execute("SELECT count(*) FROM document_files").fetchone() == (expected,)
        assert db.execute("SELECT count(*) FROM document_jobs").fetchone() == (0,)
        assert db.execute("SELECT count(*) FROM document_faqs").fetchone() == (
            0 if volume else 108,
        )
    print(mode, expected, "drafts imported twice")
    if volume:
        return
    first = results[0]["version_id"]
    preview = client.get(VERSIONS + first).json()
    assert preview["evidence"] == data[0]["evidence"]
    assert action(client, first, "approve", 2).is_success
    url = FAQ + DAY
    linked = client.get(url).json()["items"]
    assert len(linked) == len(data[0]["faqs"]) > 0
    assert action(client, first, "revoke", 3).is_success
    assert client.get(url).json()["items"] == []
    assert client.get(FAQ + "/" + linked[0]["id"] + DAY).status_code == 404
    with psycopg.connect() as db:
        db.execute(
            "UPDATE role_grants SET revoked_at=now() WHERE id=%s", (fixture_id("import/HR01"),)
        )
    assert client.get(VERSIONS + first).status_code == 404
    assert client.get(HR).json()["items"] == []
