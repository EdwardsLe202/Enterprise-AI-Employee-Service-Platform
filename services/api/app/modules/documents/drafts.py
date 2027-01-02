"""Immutable original uploads and row-isolated imports."""

import hashlib
import json
import re
from uuid import UUID

from psycopg.types.json import Jsonb
from pydantic import BaseModel, ValidationError

from app.modules.onboarding.access import Rejected

from . import files
from . import queries as q
from .schemas import FileRow, ImportRow, RowResult


def conflict():
    raise Rejected(409, "stale_version", "Phiên bản hoặc nội dung đã thay đổi. Vui lòng tải lại.")


def invalid():
    raise Rejected(422, "invalid_request", "Kiểm tra tệp và thông tin áp dụng.")


def check_version(doc, payload):
    if doc["version"] != payload.document_version:
        conflict()


def validate(filename, raw, faqs, declared=None):
    media = files.identify(filename, raw, declared)
    if media != files.MARKDOWN:
        if faqs:
            invalid()
        return media, hashlib.sha256(raw).hexdigest()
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
    return media, hashlib.sha256(raw).hexdigest()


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


async def save(hr, doc, payload, filename, raw, media, digest, faqs, proof):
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
            or old["media_type"] != media
            or old["evidence"] != proof
            or old["valid_from_date"] != payload.valid_from_date
            or old["valid_to_date"] != payload.valid_to_date
            or old["audiences"] != [a.model_dump(mode="json") for a in payload.audiences]
            or old["faqs"] != [a.model_dump() for a in sorted(faqs, key=lambda a: a.clause)]
        ):
            conflict()
        return previous["id"], False
    check_version(doc, payload)
    await files.verify(raw, media)
    file_id = await hr.request.app.state.originals.store(hr, filename, raw, media)
    version = await hr.one(
        """INSERT INTO document_versions
        (tenant_id,document_id,revision,file_key,content_digest,valid_from_date,valid_to_date,created_by,evidence,extraction_status)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id""",
        (
            hr.tenant,
            doc["id"],
            payload.revision,
            file_id,
            digest,
            payload.valid_from_date,
            payload.valid_to_date,
            hr.actor,
            Jsonb(proof),
            "NOT_REQUIRED" if media == files.MARKDOWN else "UPLOADED",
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


async def upload(hr, doc_id, metadata, filename, raw, declared):
    media, digest = validate(filename, raw, [], declared)
    doc = await q.document(hr, doc_id, lock=True)
    op, replay = await hr.begin(
        "document.upload",
        doc_id,
        UploadKey(metadata=metadata.model_dump(mode="json"), digest=digest, filename=filename),
    )
    if replay:
        return await q.revision(hr, replay), False
    vid, created = await save(hr, doc, metadata, filename, raw, media, digest, [], {})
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


async def import_one(hr, item, original=None):
    if original is None:
        row = ImportRow.model_validate(item)
        name, raw, declared = row.filename, row.markdown.encode(), files.MARKDOWN
        proof, faqs = row.evidence, row.faqs
        if "\\u0000" in json.dumps([proof, [a.model_dump() for a in faqs]]):
            invalid()
    else:
        row = FileRow.model_validate(item)
        name, raw, declared = original
        proof, faqs = {}, []
    media, digest = validate(name, raw, faqs, declared)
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
    vid, created = await save(hr, doc, row, name, raw, media, digest, faqs, proof)
    return {
        "version_id": vid,
        "outcome": "created" if created else "unchanged",
        "document_version": doc["version"] + int(created),
    }


class BatchKey(BaseModel):
    digest: str


async def bulk(hr, batch, originals=None):
    identity = batch.items
    if originals:
        identity = [
            batch.items,
            [(name, mime, hashlib.sha256(raw).hexdigest()) for name, raw, mime in originals],
        ]
    fingerprint = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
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
                result = await import_one(hr, item, originals[i - 1] if originals else None)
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
