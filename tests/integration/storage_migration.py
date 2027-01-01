"""Called only by the disposable migration rehearsal."""

import os

import psycopg

from tests.integration.accounts import account
from tests.integration.test_documents import VERSIONS, batch, row


def test_source_or_target(browser):
    client, _ = browser
    client.headers.update(account())
    data = row() | {"code": "MIGRATION-001", "filename": "Công tác.md"}
    with psycopg.connect() as db:
        saved = db.execute("SELECT id FROM document_versions").fetchall()
    if not saved:
        assert os.environ["S3_ENDPOINT"] == "http://minio:9000"
        vid = batch(client, data)[0]["version_id"]
    else:
        [(vid,)] = saved
    response = client.get(f"{VERSIONS}{vid}/file")
    assert response.status_code == 200 and response.content == data["markdown"].encode()
