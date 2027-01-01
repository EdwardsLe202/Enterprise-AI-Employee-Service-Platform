"""Generate synthetic originals entirely in memory on the disposable test stack."""

import hashlib
import json
from io import BytesIO
from unittest.mock import AsyncMock
from zipfile import ZIP_DEFLATED, ZipFile

import pikepdf
import psycopg
from PIL import Image, ImageDraw

from app.modules.documents import files
from tests.integration.accounts import account
from tests.integration.test_documents import DAY, HR, READ, VERSIONS, action, key, row


def pdf(*, encrypted=False, active=False, scan=False):
    out = BytesIO()
    if scan:
        image = Image.new("RGB", (480, 120), "white")
        ImageDraw.Draw(image).text((10, 10), "HR 2027", fill="black")
        image.save(out, "PDF")
    else:
        with pikepdf.new() as doc:
            page = doc.add_blank_page()
            page.Resources.Font = pikepdf.Dictionary(
                F1=pikepdf.Dictionary(
                    Type=pikepdf.Name.Font,
                    Subtype=pikepdf.Name.Type1,
                    BaseFont=pikepdf.Name.Helvetica,
                )
            )
            page.Contents = doc.make_stream(b"BT /F1 14 Tf 30 700 Td (Quy dinh HR) Tj ET")
            if active:
                doc.Root.OpenAction = pikepdf.Dictionary(S=pikepdf.Name.JavaScript, JS="void(0)")
            doc.save(
                out,
                encryption=pikepdf.Encryption(owner="test", user="test") if encrypted else False,
            )
    return out.getvalue()


def word(extra=None):
    out = BytesIO()
    with ZipFile(out, "w", compression=ZIP_DEFLATED) as doc:
        doc.writestr(
            "[Content_Types].xml",
            f'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Override PartName="/word/document.xml" ContentType="{files.DOCX}.main+xml"/></Types>',
        )
        doc.writestr(
            "_rels/.rels",
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>',
        )
        doc.writestr(
            "word/document.xml",
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:tbl><w:tr><w:tc><w:p><w:r><w:t>Chính sách công tác</w:t></w:r></w:p></w:tc></w:tr></w:tbl></w:body></w:document>',
        )
        if extra:
            doc.writestr(*extra)
    return out.getvalue()


def metadata():
    return {
        k: v
        for k, v in row().items()
        if k in {"code", "title", "revision", "audiences", "valid_from_date"}
    }


def send(client, items, originals, headers):
    return client.post(
        HR + "/uploads",
        data={"metadata": json.dumps(items)},
        files=[("files", part) for part in originals],
        headers=headers,
    )


def test_mixed_batch_and_revision(browser):
    client, _ = browser
    client.headers.update(account())
    originals = [
        ("Quy định.pdf", pdf(), files.PDF),
        ("scan.pdf", pdf(scan=True), files.PDF),
        ("Bảng.docx", word(), files.DOCX),
        ("Nội quy.md", "# Nội quy".encode(), files.MARKDOWN),
    ]
    items = [metadata() for _ in originals]
    headers = key()
    result = send(client, items, originals, headers)
    assert result.status_code == 200, result.text
    assert send(client, items, originals, headers).json() == result.json()
    assert send(client, items, originals[::-1], headers).status_code == 409
    assert [r["outcome"] for r in send(client, items, originals, key()).json()["items"]] == [
        "unchanged"
    ] * 4
    for item, (name, raw, media) in zip(result.json()["items"], originals, strict=True):
        assert item["outcome"] == "created", item
        vid = item["version_id"]
        detail = client.get(VERSIONS + vid).json()
        assert detail["filename"] == name and detail["byte_count"] == len(raw)
        assert detail["content_digest"] == hashlib.sha256(raw).hexdigest()
        assert detail["status"] == "DRAFT" and detail["job_action"] is None
        saved = client.get(VERSIONS + vid + "/file")
        assert saved.status_code == 200 and saved.content == raw
        assert saved.headers["content-type"].startswith(media)
        assert saved.headers["content-disposition"].startswith("attachment;")
        assert saved.headers["x-content-type-options"] == "nosniff"
        assert client.get(READ + vid + "/file" + DAY).status_code == 404
        if media != files.MARKDOWN:
            assert detail["extraction_status"] == "UPLOADED" and detail["markdown"] is None
            assert action(client, vid, "approve", 2).status_code == 409
            with psycopg.connect() as db:
                assert not db.execute(
                    "SELECT FROM document_jobs WHERE document_version_id=%s", (vid,)
                ).fetchone()
    assert detail["extraction_status"] == "NOT_REQUIRED"
    assert action(client, vid, "approve", 2).status_code == 200
    assert client.get(READ + vid + "/file" + DAY).content == raw
    meta = {k: v for k, v in items[-1].items() if k not in ("code", "title")}
    response = client.post(
        HR + "/" + detail["document_id"] + "/versions",
        headers=key(),
        files={"file": originals[0]},
        data={"metadata": json.dumps(meta | {"document_version": 3, "revision": 2})},
    )
    assert response.status_code == 201, response.text
    assert (
        action(client, response.json()["id"], "approve", 4, replace_version_id=vid).status_code
        == 409
    )
    assert client.get(READ + vid + "/file" + DAY).content == raw
    assert action(client, vid, "revoke", 4).is_success
    assert client.get(READ + vid + "/file" + DAY).status_code == 404


def test_hostile_inputs_are_isolated(browser):
    client, _ = browser
    client.headers.update(account())
    originals = [
        ("a.pdf", pdf(), files.DOCX),
        ("b.pdf", b"%PDF-1.7 broken%%EOF", files.PDF),
        ("c.pdf", pdf(encrypted=True), files.PDF),
        ("d.pdf", pdf(active=True), files.PDF),
        ("e.docx", word(("word/vbaProject.bin", b"x")), files.DOCX),
        ("f.docx", word(("word/media/test", b"A" * 200000)), files.DOCX),
        ("g.docx", word()[:-60], files.DOCX),
        ("h.pdf", b"x" * (files.MAX_BINARY + 1), files.PDF),
        ("i.md", b"%PDF-1.7", files.MARKDOWN),
        ("ok.md", b"# HR", files.MARKDOWN),
    ]
    items = [metadata() for _ in originals]
    result = send(client, items, originals, key())
    assert result.status_code == 200, result.text
    rows = result.json()["items"]
    assert [r["error"] for r in rows] == [
        "invalid_file",
        "invalid_file",
        "encrypted_file",
        "unsafe_file",
        "unsafe_file",
        "unsafe_file",
        "invalid_file",
        "file_too_large",
        "invalid_file",
        None,
    ]
    assert rows[-1]["outcome"] == "created"
    assert send(client, items[:1], originals[-1:], key()).json()["items"][0]["outcome"] == "created"
    assert send(client, items[:2], originals[-1:], key()).status_code == 422


def test_scanner_unavailable_fails_closed(browser, monkeypatch):
    client, _ = browser
    client.headers.update(account())
    items, originals, headers = [metadata()], [("hr.md", b"# HR", files.MARKDOWN)], key()
    with monkeypatch.context() as patch:
        patch.setattr(files, "scan", AsyncMock(side_effect=OSError()))
        assert send(client, items, originals, headers).status_code == 503
    assert send(client, items, originals, headers).json()["items"][0]["outcome"] == "created"
