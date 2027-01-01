"""Exercise the real private bucket in a disposable Compose project."""

from urllib.error import HTTPError
from urllib.request import urlopen
from uuid import uuid4

import psycopg
import pytest
from botocore.exceptions import ClientError

from app.main import app
from app.modules.documents.files import MARKDOWN
from tests.integration.accounts import account
from tests.integration.test_documents import (
    DAY,
    HR,
    READ,
    TENANT,
    VERSIONS,
    action,
    batch,
    key,
    row,
)


@pytest.fixture
def client(browser):
    http, _ = browser
    http.headers.update(account())
    return http


def stored(vid):
    with psycopg.connect() as db:
        return db.execute(
            """SELECT f.id,f.object_key,f.content,f.original_name,f.media_type,f.byte_count
               FROM document_files f JOIN document_versions v
               ON (v.tenant_id,v.file_key)=(f.tenant_id,f.id)
               WHERE v.tenant_id=%s AND v.id=%s""",
            (TENANT, vid),
        ).fetchone()


def test_seaweedfs_roundtrip_and_permissions(client):
    data = row() | {"filename": "Nội quy.md"}
    vid = batch(client, data)[0]["version_id"]
    file_id, path, inline, name, media, size = stored(vid)
    assert inline is None and path == f"originals/{TENANT}/{file_id}"
    raw = data["markdown"].encode()
    assert (name, media, size) == (data["filename"], MARKDOWN, len(raw))
    storage = app.state.originals.storage
    assert storage.read(path, size) == raw
    with pytest.raises(HTTPError) as denied:
        urlopen(f"http://seaweedfs:8333/{storage.bucket}/{path}", timeout=3)
    assert denied.value.code == 403
    with pytest.raises(ClientError):
        storage.client.list_objects_v2(Bucket=storage.bucket)
    with pytest.raises(ClientError):
        storage.client.put_object(Bucket=storage.bucket, Key="outside", Body=raw)
    with pytest.raises(ClientError) as denied:
        storage.client.delete_object(Bucket=storage.bucket, Key=path)
    assert denied.value.response["Error"]["Code"] == "AccessDenied"
    with pytest.raises(OSError) as collision:
        storage.create(path, b"different", MARKDOWN)
    assert collision.value.__cause__.response["ResponseMetadata"]["HTTPStatusCode"] == 412
    preview = client.get(VERSIONS + vid).json()
    assert preview["markdown"] == data["markdown"]
    assert not {"content", "object_key"} & preview.keys()
    assert batch(client, data)[0]["version_id"] == vid
    assert stored(vid)[1] == path
    assert action(client, vid, "approve", 2).status_code == 200
    assert client.get(READ + vid + DAY).json()["markdown"] == data["markdown"]


def test_legacy_inline_original(client, monkeypatch):
    data = row()
    vid = batch(client, data)[0]["version_id"]
    # Reproduce an existing row from migration 009 without touching a developer volume.
    with psycopg.connect() as db:
        db.execute(
            """UPDATE document_files SET content=%s, object_key=NULL, original_name=NULL,
               media_type=NULL, byte_count=NULL WHERE tenant_id=%s AND id=%s""",
            (data["markdown"].encode(), TENANT, stored(vid)[0]),
        )
    monkeypatch.setattr(
        app.state.originals.storage, "read", lambda *_: pytest.fail("unexpected S3 read")
    )
    assert client.get(VERSIONS + vid).json()["markdown"] == data["markdown"]
    assert action(client, vid, "approve", 2).status_code == 200
    assert client.get(READ + vid + DAY).json()["markdown"] == data["markdown"]


def test_outage_aborts_batch_and_allows_same_key_retry(client, monkeypatch):
    docs, headers = [row(), row()], key()
    storage = app.state.originals.storage
    write = storage.create
    keys = []

    def interrupted(path, raw, media):
        if keys:
            raise OSError("seaweedfs")
        write(path, raw, media)
        keys.append(path)

    with monkeypatch.context() as patch:
        patch.setattr(storage, "create", interrupted)
        failed = client.post(HR + "/import", json={"items": docs}, headers=headers)
        assert failed.status_code == 503 and "seaweedfs" not in failed.text
    with psycopg.connect() as db:
        assert not db.execute(
            "SELECT FROM document_files WHERE object_key=%s", (keys[0],)
        ).fetchone()
        assert not db.execute(
            "SELECT FROM documents WHERE code=ANY(%s)", ([d["code"] for d in docs],)
        ).fetchone()
    result = batch(client, *docs, headers=headers)
    assert [item["outcome"] for item in result] == ["created", "created"]
    assert batch(client, *docs, headers=headers) == result


def test_missing_or_corrupt_bytes_fail_closed(client, monkeypatch):
    data = row()
    vid = batch(client, data)[0]["version_id"]
    assert action(client, vid, "approve", 2).status_code == 200
    storage = app.state.originals.storage
    with monkeypatch.context() as patch:
        patch.setattr(storage, "read", lambda *_: b"x" * len(data["markdown"].encode()))
        assert client.get(VERSIONS + vid).status_code == 503
        assert client.get(READ + vid + DAY).status_code == 503
        assert client.get(VERSIONS + vid + "/file").status_code == 503
        assert client.get(READ + vid + "/file" + DAY).status_code == 503
    read = storage.read
    monkeypatch.setattr(storage, "read", lambda path, size: read(path + str(uuid4()), size))
    assert client.get(VERSIONS + vid).status_code == 503
    assert client.get(READ + vid + DAY).status_code == 503
    assert action(client, vid, "revoke", 3).status_code == 200
    monkeypatch.setattr(storage, "read", lambda *_: pytest.fail("revoked original requested"))
    assert client.get(READ + vid + DAY).status_code == 404
