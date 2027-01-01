"""Immutable Markdown uploads and row-isolated imports."""

import hashlib
import json
import re
from uuid import UUID

from psycopg.types.json import Jsonb
from pydantic import BaseModel, ValidationError

from app.modules.onboarding.access import Rejected

from . import queries as q
from .schemas import MAX_FILE, ImportRow, RowResult


def conflict():
    raise Rejected(409, "stale_version", "Phiên bản hoặc nội dung đã thay đổi. Vui lòng tải lại.")


def invalid():
    raise Rejected(422, "invalid_request", "Kiểm tra tệp Markdown và thông tin áp dụng.")


def check_version(doc, payload):
    if doc["version"] != payload.document_version:
        conflict()


def validate(filename, raw, faqs):
    if (
        not filename
        or not filename.lower().endswith(".md")
        or re.search(r"[/\\\x00]", filename)
        or len(filename) > 160
        or len(raw) > MAX_FILE
    ):
        invalid()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        invalid()
    if not text.strip() or re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", text):
        invalid()
    seen = set()
    for item in faqs:
        if item.clause in seen:
            invalid()
        seen.add(item.clause)
        heading = f"## Điều {item.clause[1:]}"
        lines = text.splitlines()
        if lines.count(heading) != 1:
            invalid()
        start = lines.index(heading) + 1
        end = next(
            (
                n
                for n in range(start, len(lines))
                if lines[n].startswith("## ") or lines[n] == "---"
            ),
            len(lines),
        )
        if "\n".join(lines[start:end]).strip() != item.answer:
            invalid()
    return hashlib.sha256(raw).hexdigest()


async def bump(hr, doc):
    return await hr.one(
        """UPDATE documents SET version=version+1
        WHERE tenant_id=%s AND id=%s RETURNING id,version""",
        (hr.tenant, doc["id"]),
    )


async def create(hr, payload):
    await hr.cur.execute(
        """INSERT INTO documents(tenant_id,code,title,created_by)
        VALUES (%s,%s,%s,%s) ON CONFLICT DO NOTHING RETURNING id,code,title,version""",
        (hr.tenant, payload.code, payload.title.strip(), hr.actor),
    )
    doc = await hr.cur.fetchone()
    if doc is None:
        conflict()
    return doc


async def grants(hr, vid, payload):
    await hr.cur.executemany(
        """INSERT INTO document_audiences
        (tenant_id,document_version_id,office_id,audience_code) VALUES (%s,%s,%s,%s)""",
        [(hr.tenant, vid, a.office_id, a.audience_code) for a in payload.audiences],
    )


async def save(hr, doc, payload, raw, digest, faqs, proof):
    for a in payload.audiences:
        hr.check(a.office_id)
    await hr.cur.execute(
        """SELECT id,revision FROM document_versions
        WHERE tenant_id=%s AND document_id=%s AND revision>=%s ORDER BY revision LIMIT 1""",
        (hr.tenant, doc["id"], payload.revision),
    )
    previous = await hr.cur.fetchone()
    if previous:
        if previous["revision"] != payload.revision:
            conflict()
        old = await q.revision(hr, previous["id"], True)
        if (
            old["content_digest"] != digest
            or old["evidence"] != proof
            or old["valid_from_date"] != payload.valid_from_date
            or old["valid_to_date"] != payload.valid_to_date
            or old["audiences"] != [a.model_dump(mode="json") for a in payload.audiences]
            or old["faqs"] != [a.model_dump() for a in sorted(faqs, key=lambda a: a.clause)]
        ):
            conflict()
        return previous["id"], False
    check_version(doc, payload)
    file = await hr.one(
        "INSERT INTO document_files(tenant_id,content) VALUES(%s,%s) RETURNING id", (hr.tenant, raw)
    )
    version = await hr.one(
        """INSERT INTO document_versions
        (tenant_id,document_id,revision,file_key,content_digest,valid_from_date,valid_to_date,created_by,evidence)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id""",
        (
            hr.tenant,
            doc["id"],
            payload.revision,
            file["id"],
            digest,
            payload.valid_from_date,
            payload.valid_to_date,
            hr.actor,
            Jsonb(proof),
        ),
    )
    vid = version["id"]
    await grants(hr, vid, payload)
    if faqs:
        await hr.cur.executemany(
            """INSERT INTO document_faqs
            (tenant_id,document_version_id,clause,question,answer) VALUES(%s,%s,%s,%s,%s)""",
            [(hr.tenant, vid, f.clause, f.question, f.answer) for f in faqs],
        )
    await bump(hr, doc)
    return vid, True


class UploadKey(BaseModel):
    metadata: dict
    digest: str
    filename: str


async def upload(hr, doc_id, metadata, filename, raw):
    digest = validate(filename, raw, [])
    doc = await q.document(hr, doc_id, lock=True)
    op, replay = await hr.begin(
        "document.upload",
        doc_id,
        UploadKey(metadata=metadata.model_dump(mode="json"), digest=digest, filename=filename),
    )
    if replay:
        return await q.revision(hr, replay), False
    vid, created = await save(hr, doc, metadata, raw, digest, [], {})
    row = await q.revision(hr, vid)
    if created:
        await hr.complete(
            op, "document", {"id": doc_id, "version": row["document_version"]}, 201, result_ref=vid
        )
    else:
        await hr.cur.execute(
            """UPDATE operations SET result_code='200',result_ref=%s,completed_at=now()
            WHERE tenant_id=%s AND id=%s""",
            (vid, hr.tenant, op),
        )
    return row, created


async def import_one(hr, item):
    row = ImportRow.model_validate(item)
    if "\x00" in row.title or "\\u0000" in json.dumps(
        [row.evidence, [a.model_dump() for a in row.faqs]]
    ):
        invalid()
    raw = row.markdown.encode()
    digest = validate(row.filename, raw, row.faqs)
    for a in row.audiences:
        hr.check(a.office_id)
    await hr.cur.execute(
        "SELECT id FROM documents WHERE tenant_id=%s AND code=%s", (hr.tenant, row.code)
    )
    existing = await hr.cur.fetchone()
    if existing:
        doc = await q.document(hr, existing["id"], lock=True)
        if doc["title"] != row.title.strip():
            conflict()
    else:
        doc = await create(hr, row)
        if row.document_version is None:
            row.document_version = doc["version"]
    vid, created = await save(hr, doc, row, raw, digest, row.faqs, row.evidence)
    return {
        "version_id": vid,
        "outcome": "created" if created else "unchanged",
        "document_version": doc["version"] + int(created),
    }


class BatchKey(BaseModel):
    digest: str


async def bulk(hr, batch):
    fingerprint = hashlib.sha256(json.dumps(batch.items, sort_keys=True).encode()).hexdigest()
    op, replay = await hr.begin("document.import", hr.tenant, BatchKey(digest=fingerprint))
    if replay:
        old = await hr.one(
            "SELECT results FROM document_imports WHERE tenant_id=%s AND id=%s", (hr.tenant, replay)
        )
        for item in old["results"]:
            if item["version_id"]:
                await q.revision(hr, UUID(item["version_id"]))
        return {"items": old["results"]}
    # Concurrent batches can contain the same codes in opposite order.
    await hr.cur.execute(
        "SELECT pg_advisory_xact_lock(hashtextextended(%s,0))", (f"document-import/{hr.tenant}",)
    )
    results = []
    for i, item in enumerate(batch.items, 1):
        try:
            async with hr.cur.connection.transaction():
                result = await import_one(hr, item)
        except (ValidationError, UnicodeError, Rejected) as exc:
            is_conflict = isinstance(exc, Rejected) and exc.status == 409
            result = {
                "outcome": "conflicting" if is_conflict else "invalid",
                "error": exc.code if isinstance(exc, Rejected) else "invalid_request",
            }
        results.append(RowResult(row=i, **result).model_dump(mode="json"))
    stored = await hr.one(
        "INSERT INTO document_imports(tenant_id,results) VALUES(%s,%s) RETURNING id",
        (hr.tenant, Jsonb(results)),
    )
    await hr.complete(op, "document_import", stored | {"version": 1}, 200)
    return {"items": results}
