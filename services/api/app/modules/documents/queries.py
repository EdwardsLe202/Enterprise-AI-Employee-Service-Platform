"""Current PostgreSQL access predicates for every revision, FAQ and citation lookup."""

from uuid import UUID

from fastapi import Request
from psycopg.rows import dict_row
from pydantic import BaseModel

from app.db.session import connect
from app.modules.auth.router import COOKIE
from app.modules.auth.sessions import authenticated
from app.modules.onboarding.access import Rejected


class Page[T](BaseModel):
    items: list[T]
    next_cursor: UUID | None


async def page(cur, sql, args, limit, cursor, alias="v"):
    await cur.execute(
        sql + f" AND (%s::uuid IS NULL OR {alias}.id>%s) ORDER BY {alias}.id LIMIT %s",
        (*args, cursor, cursor, limit + 1),
    )
    rows = await cur.fetchall()
    return {
        "items": rows[:limit],
        "next_cursor": rows[limit - 1]["id"] if len(rows) > limit else None,
    }


async def single(cur, sql, args):
    await cur.execute(sql, args)
    row = await cur.fetchone()
    if not row:
        raise Rejected()
    return row


# The complete history is a single editable aggregate. Partial office access cannot
# expose a title, an earlier version or the existence of a restricted audience.
HR_DOCUMENT = """d.tenant_id=%s AND
 (d.created_by=%s OR EXISTS (SELECT FROM document_versions v0
   WHERE (v0.tenant_id,v0.document_id)=(d.tenant_id,d.id)))
 AND NOT EXISTS (SELECT FROM document_versions v0 JOIN document_audiences a0
   ON (a0.tenant_id,a0.document_version_id)=(v0.tenant_id,v0.id)
   WHERE (v0.tenant_id,v0.document_id)=(d.tenant_id,d.id) AND NOT (a0.office_id=ANY(%s)))"""


def scope(hr):
    return hr.tenant, hr.actor, hr.offices


async def document(hr, doc_id, lock=False):
    suffix = " FOR UPDATE OF d" if lock else ""
    doc = await hr.one(
        "SELECT d.id,d.version,d.code,d.title FROM documents d WHERE d.id=%s AND "
        + HR_DOCUMENT
        + suffix,
        (doc_id, *scope(hr)),
    )
    if lock:
        # Re-evaluate all audience rows after waiting on a concurrent writer.
        return await document(hr, doc_id)
    return doc


async def parent(hr, version_id):
    row = await hr.one(
        "SELECT document_id FROM document_versions WHERE tenant_id=%s AND id=%s",
        (hr.tenant, version_id),
    )
    return await document(hr, row["document_id"], lock=True)


HR_SELECT = """SELECT v.id,v.document_id,d.version AS document_version,d.code,d.title,
 v.extraction_status,COALESCE(f.original_name,d.code||'.md') AS filename,
 COALESCE(f.media_type,'text/markdown') AS media_type,
 COALESCE(f.byte_count,octet_length(f.content)) AS byte_count,
 v.revision,v.status,v.content_digest,v.valid_from_date,v.valid_to_date,
 v.approved_at,v.approved_by,v.revoked_at,v.revoked_by,v.replaced_by,
 j.action AS job_action,j.status AS job_status,
 (SELECT jsonb_agg(jsonb_build_object('office_id',a.office_id,'audience_code',a.audience_code)
    ORDER BY a.office_id,a.audience_code)
    FROM document_audiences a WHERE (a.tenant_id,a.document_version_id)=(v.tenant_id,v.id)) AS audiences"""
HR_FROM = """ FROM document_versions v JOIN documents d ON (d.tenant_id,d.id)=(v.tenant_id,v.document_id)
 JOIN document_files f ON (f.tenant_id,f.id)=(v.tenant_id,v.file_key)
 LEFT JOIN document_jobs j ON (j.tenant_id,j.document_version_id)=(v.tenant_id,v.id)
 AND j.action=CASE WHEN v.status='REVOKED' THEN 'REMOVE' ELSE 'INDEX' END """
EXTRA = """, v.evidence,f.content,f.object_key,
 COALESCE((SELECT jsonb_agg(jsonb_build_object('clause',q.clause,'question',q.question,'answer',q.answer)
 ORDER BY q.clause) FROM document_faqs q WHERE (q.tenant_id,q.document_version_id)=(v.tenant_id,v.id)),'[]') AS faqs"""
FILES = " JOIN document_files f ON (f.tenant_id,f.id)=(v.tenant_id,v.file_key) "


async def revision(hr, version_id, preview=False):
    query = HR_SELECT + (EXTRA if preview else "") + HR_FROM
    return await hr.one(query + " WHERE v.id=%s AND " + HR_DOCUMENT, (version_id, *scope(hr)))


async def reader(request: Request):
    settings = request.app.state.settings
    async with (
        await connect(settings) as conn,
        authenticated(conn, settings, request.cookies.get(COOKIE, "")) as user,
        conn.cursor(row_factory=dict_row) as cur,
    ):
        yield cur, user


def reader_scope(session, day):
    _, user = session
    return (
        user["tenant_id"],
        user["office_id"],
        "INVITEE" if user["invitation_id"] else "EMPLOYEE",
        day or user["today"],
    )


READ_FROM = """ FROM document_versions v JOIN documents d ON (d.tenant_id,d.id)=(v.tenant_id,v.document_id)
 JOIN document_audiences a ON (a.tenant_id,a.document_version_id)=(v.tenant_id,v.id) """
VISIBLE = """ WHERE v.tenant_id=%s AND a.office_id=%s AND a.audience_code=%s
 AND v.status='APPROVED' AND v.revoked_at IS NULL
 AND daterange(v.valid_from_date,v.valid_to_date,'[)') @> %s::date """
READ_LIST = (
    """SELECT v.id,d.code,d.title,v.revision,
 COALESCE((SELECT jsonb_agg(jsonb_build_object('id',s.id,'heading',s.heading) ORDER BY s.section_code)
 FROM document_sections s WHERE (s.tenant_id,s.document_version_id)=(v.tenant_id,v.id)),'[]') AS sections
 """
    + READ_FROM
    + VISIBLE
)
READ_FILE = (
    """SELECT v.id,d.title,v.revision,v.content_digest,f.content,f.object_key,f.byte_count,
    COALESCE(f.original_name,d.code||'.md') AS filename,
    COALESCE(f.media_type,'text/markdown') AS media_type """
    + READ_FROM
    + FILES
    + VISIBLE
    + " AND v.id=%s"
)
READ_SECTION = (
    """SELECT s.id,d.title,v.revision,s.heading,s.body AS text,s.source_locator """
    + READ_FROM
    + """
 JOIN document_sections s ON (s.tenant_id,s.document_version_id)=(v.tenant_id,v.id) """
    + VISIBLE
    + " AND s.id=%s"
)
READ_FAQ = (
    """SELECT q.id,d.code,d.title,v.id AS version_id,v.revision,q.clause,q.question,q.answer """
    + READ_FROM
    + """
 JOIN document_faqs q ON (q.tenant_id,q.document_version_id)=(v.tenant_id,v.id) """
    + VISIBLE
)
