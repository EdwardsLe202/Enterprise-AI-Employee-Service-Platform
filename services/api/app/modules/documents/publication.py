"""Serialize all publication changes on the document and commit jobs with the decision."""

from app.modules.onboarding.access import Rejected

from . import queries as q
from .drafts import bump, check_version, conflict, grants


async def enqueue(hr, vid, action):
    await hr.cur.execute(
        """INSERT INTO document_jobs(tenant_id,document_version_id,action)
        VALUES(%s,%s,%s)""",
        (hr.tenant, vid, action),
    )


async def revoke(hr, vid, replacement=None):
    await hr.cur.execute(
        """UPDATE document_versions SET status='REVOKED',revoked_by=%s,
        revoked_at=statement_timestamp(),replaced_by=%s
        WHERE tenant_id=%s AND id=%s AND status='APPROVED'""",
        (hr.actor, replacement, hr.tenant, vid),
    )
    if not hr.cur.rowcount:
        conflict()
    await enqueue(hr, vid, "REMOVE")


async def approve(hr, row, replace_id):
    if row["extraction_status"] != "NOT_REQUIRED":
        raise Rejected(
            409, "extraction_pending", "Chờ trích xuất và kiểm tra nội dung trước khi duyệt."
        )
    if replace_id:
        old = await q.revision(hr, replace_id)
        if old["document_id"] != row["document_id"]:
            raise Rejected()
        if old["revision"] >= row["revision"]:
            conflict()
        await revoke(hr, replace_id, row["id"])
    await hr.cur.execute(
        """
        SELECT 1 FROM document_versions other JOIN document_audiences a
        ON (a.tenant_id,a.document_version_id)=(other.tenant_id,other.id)
        JOIN document_audiences b ON (b.tenant_id,b.office_id,b.audience_code)=
                                      (a.tenant_id,a.office_id,a.audience_code)
        WHERE other.tenant_id=%s AND other.document_id=%s AND b.document_version_id=%s
          AND other.status='APPROVED'
          AND daterange(other.valid_from_date,other.valid_to_date,'[)') &&
              daterange(%s,%s,'[)') LIMIT 1""",
        (hr.tenant, row["document_id"], row["id"], row["valid_from_date"], row["valid_to_date"]),
    )
    if await hr.cur.fetchone():
        conflict()
    await hr.cur.execute(
        """UPDATE document_versions SET status='APPROVED',approved_by=%s,
        approved_at=statement_timestamp() WHERE tenant_id=%s AND id=%s""",
        (hr.actor, hr.tenant, row["id"]),
    )
    await enqueue(hr, row["id"], "INDEX")


async def transition(hr, vid, payload, action):
    doc = await q.parent(hr, vid)
    op, replay = await hr.begin("document." + action, vid, payload)
    row = await q.revision(hr, vid)
    if replay:
        return row
    check_version(doc, payload)
    if action == "revoke":
        await revoke(hr, vid)
    elif row["status"] != "DRAFT":
        conflict()
    elif action == "approve":
        await approve(hr, row, payload.replace_version_id)
    elif action == "edit":
        for a in payload.audiences:
            hr.check(a.office_id)
        await hr.cur.execute(
            """UPDATE document_versions SET valid_from_date=%s,valid_to_date=%s
            WHERE tenant_id=%s AND id=%s""",
            (payload.valid_from_date, payload.valid_to_date, hr.tenant, vid),
        )
        await hr.cur.execute(
            "DELETE FROM document_audiences WHERE tenant_id=%s AND document_version_id=%s",
            (hr.tenant, vid),
        )
        await grants(hr, vid, payload)
    else:
        raise ValueError("Unknown transition")
    updated = await bump(hr, doc)
    await hr.complete(op, "document", updated, 200, result_ref=vid)
    return await q.revision(hr, vid)
