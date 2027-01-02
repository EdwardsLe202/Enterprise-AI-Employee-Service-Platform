"""HR administration, versioned originals and scoped reader endpoints."""

from datetime import date
from typing import Annotated
from urllib.parse import quote
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, Query, Request, Response, UploadFile
from fastapi.routing import APIRoute
from pydantic import Json, SkipValidation
from starlette.exceptions import HTTPException

from app.contracts import SESSION, TRY, WRITE, errors
from app.modules.onboarding.access import Access, require_scope

from . import drafts, publication
from . import files as formats
from . import queries as q
from .schemas import (
    MAX_FILE,
    Answer,
    Approval,
    Batch,
    Citation,
    Decision,
    Document,
    Edit,
    FileRow,
    ImportResults,
    Metadata,
    NewDocument,
    Original,
    Preview,
    Readable,
    Revision,
    Role,
    Status,
)


class DocumentRoute(APIRoute):
    def get_route_handler(self):
        handle = super().get_route_handler()

        async def bounded(request: Request):
            if request.method != "GET":
                limit = MAX_FILE + 65536
                if request.url.path.endswith("/import"):
                    limit = 4 * 1024 * 1024
                elif request.url.path.endswith("/uploads"):
                    limit = formats.MAX_BATCH + 1024 * 1024
                elif request.url.path.endswith("/versions"):
                    limit = formats.MAX_BINARY + 65536
                size = request.headers.get("content-length", "")
                if (
                    not size.isdecimal()
                    or len(size) > 10
                    or int(size) > limit
                    or "transfer-encoding" in request.headers
                ):
                    drafts.invalid()
            try:
                return await handle(request)
            except HTTPException as e:
                if e.status_code == 400:
                    drafts.invalid()
                raise

        return bounded


router = APIRouter(prefix="/api/v1", tags=["Documents"], route_class=DocumentRoute)
HR = Annotated[Access, Depends(require_scope("manage_documents"), scope="function")]
Reader = Annotated[tuple, Depends(q.reader, scope="function")]
Limit = Annotated[int, Query(ge=1, le=100, description="Maximum rows in this page.")]
Cursor = Annotated[UUID | None, Query(description="Last next_cursor with the same filters.")]
Day = Annotated[
    date | None,
    Query(
        alias="date",
        description="Office-local question date. Defaults to today.",
        examples=["2027-01-04"],
    ),
]
READ = errors(400, 401, 404, 422, 503)
ADMIN = errors(400, 401, 403, 404, 422, 503)
WRITE_ERRORS = errors(400, 401, 403, 404, 409, 422, 503)
HR_TEXT = " HR Operations must cover every office in the document history."
WRITE_TEXT = (
    HR_TEXT
    + " Use a request with Content-Length, up to 576 KiB including framing unless specified."
    + TRY
)
READER_TEXT = (
    " Signed-in invitees and employees see only approved revisions matching their company, office, audience and date. Revocation overrides past dates. No writes."
    + TRY
)


@router.post(
    "/hr/documents",
    summary="Register a policy code",
    status_code=201,
    response_model=Document,
    description="Reserve a unique tenant code and title. Only the creator can access an empty document."
    + WRITE_TEXT,
    dependencies=WRITE,
    responses=WRITE_ERRORS,
)
async def register(hr: HR, payload: NewDocument):
    operation, replay = await hr.begin("document.create", hr.tenant, payload)
    if replay:
        return await q.document(hr, replay)
    doc = await drafts.create(hr, payload)
    await hr.complete(operation, "document", doc, 201)
    return doc


def metadata_schema(schema):
    # Swagger renders a second file picker when a JSON string declares contentMediaType.
    schema.pop("contentMediaType", None)
    schema["example"] = (
        '{"document_version":1,"revision":1,"valid_from_date":"2027-01-01","audiences":[{"office_id":"ab0a2b9c-d66d-43ed-994d-3c2b91651189","audience_code":"EMPLOYEE"}]}'
    )


@router.post(
    "/hr/documents/{document_id}/versions",
    summary="Upload a policy revision",
    description="Submit a UTF-8 .md (512 KiB), PDF or DOCX (10 MiB) and a metadata JSON string. Maximum request size is 10 MiB plus 64 KiB. Encrypted, unsafe or malformed files return 422. A failed scan service returns 503. PDF and DOCX await extraction and review. Store a private original and verify its bytes before committing the draft. No publication. Repeating an identical revision returns 200. Changed bytes or scope under the same number return 409."
    + WRITE_TEXT,
    response_model=Revision,
    status_code=201,
    dependencies=WRITE,
    responses={
        **WRITE_ERRORS,
        200: {"model": Revision, "description": "Existing identical revision."},
    },
)
async def upload(
    hr: HR,
    document_id: UUID,
    request: Request,
    response: Response,
    file: Annotated[UploadFile, File(description="One nonempty Markdown, PDF or DOCX file.")],
    metadata: Annotated[
        Json[Metadata],
        Form(
            description="JSON string. Replace office_id with a UUID from /hr/directory. Use INVITEE or EMPLOYEE. Optional valid_to_date is exclusive.",
            json_schema_extra=metadata_schema,
        ),
    ],
):
    form = await request.form()
    if len(form.multi_items()) != 2:
        drafts.invalid()
    row, created = await drafts.upload(
        hr,
        document_id,
        metadata,
        file.filename,
        await file.read(formats.MAX_BINARY + 1),
        file.content_type,
    )
    if not created:
        response.status_code = 200
    return row


@router.post(
    "/hr/documents/import",
    summary="Import a batch of Markdown drafts",
    description="Submit up to 100 rows and 4 MiB total. New codes are created with their first draft. Each file must be UTF-8 .md up to 512 KiB. Rows use one-based positions. Retry invalid or conflicting rows in a corrected batch with a new key. An answer must equal its entire numbered clause. The server computes each digest. Storage failure rolls back the batch. Retry a 503 with the same key and body."
    + HR_TEXT
    + TRY,
    response_model=ImportResults,
    dependencies=WRITE,
    responses=WRITE_ERRORS,
)
async def batch(hr: HR, payload: Batch):
    return await drafts.bulk(hr, payload)


def batch_schema(schema):
    schema.pop("contentMediaType", None)
    schema["example"] = (
        '[{"code":"HR-001","title":"Leave","revision":1,"valid_from_date":"2027-01-01","audiences":[{"office_id":"ab0a2b9c-d66d-43ed-994d-3c2b91651189","audience_code":"EMPLOYEE"}]}]'
    )


@router.post(
    "/hr/documents/uploads",
    summary="Upload mixed policy drafts",
    description="Send 1–100 files and a JSON array of metadata in matching order. Each entry requires code, title, revision, valid_from_date and audiences. Use document_version for new revisions of existing codes. Optional valid_to_date is exclusive. Use Content-Length, up to 21 MiB including framing, 20 MiB combined file bytes. UTF-8 Markdown up to 512 KiB, PDF and DOCX up to 10 MiB each. Scanned and verified originals become private drafts. PDF and DOCX await extraction. Results use one-based row numbers. Correct invalid or conflicting rows and retry with a new key. A scan service or storage failure rolls back the batch. Retry 503 with the same key."
    + HR_TEXT
    + TRY,
    response_model=ImportResults,
    dependencies=WRITE,
    responses=WRITE_ERRORS,
)
async def mixed(
    hr: HR,
    request: Request,
    metadata: Annotated[
        Json[list[SkipValidation[FileRow]]],
        Form(
            description="JSON array, one entry per file. Replace office_id with a scoped office from /hr/directory.",
            json_schema_extra=batch_schema,
        ),
    ],
    files: Annotated[list[UploadFile], File(description="Original files in metadata order.")],
):
    form = await request.form()
    if (
        len(form.multi_items()) != len(files) + 1
        or not 1 <= len(files) <= 100
        or len(metadata) != len(files)
        or sum(file.size or 0 for file in files) > formats.MAX_BATCH
    ):
        drafts.invalid()
    originals = [
        (file.filename, await file.read(formats.MAX_BINARY + 1), file.content_type)
        for file in files
    ]
    return await drafts.bulk(hr, Batch(items=metadata), originals)


@router.get(
    "/hr/documents",
    summary="Browse policy revisions for HR",
    description="Filter history by title or code, status and matching office and audience. No writes."
    + HR_TEXT
    + TRY,
    response_model=q.Page[Revision],
    dependencies=SESSION,
    responses=ADMIN,
)
async def browse(
    hr: HR,
    search: Annotated[str, Query(max_length=120, pattern=r"^[^\x00]*$")] = "",
    office_id: UUID | None = None,
    audience_code: Role | None = None,
    status: Status | None = None,
    limit: Limit = 20,
    cursor: Cursor = None,
):
    if office_id:
        hr.check(office_id)
    sql = (
        q.HR_SELECT
        + q.HR_FROM
        + " WHERE "
        + q.HR_DOCUMENT
        + """
        AND (strpos(lower(d.title),lower(%s))>0 OR strpos(lower(d.code),lower(%s))>0)
        AND (%s::text IS NULL OR v.status=%s)
        AND EXISTS (SELECT FROM document_audiences a WHERE
         (a.tenant_id,a.document_version_id)=(v.tenant_id,v.id)
         AND (%s::uuid IS NULL OR a.office_id=%s) AND (%s::text IS NULL OR a.audience_code=%s))"""
    )
    return await q.page(
        hr.cur,
        sql,
        (
            *q.scope(hr),
            search,
            search,
            status,
            status,
            office_id,
            office_id,
            audience_code,
            audience_code,
        ),
        limit,
        cursor,
    )


@router.get(
    "/hr/documents/{document_id}/versions",
    summary="List a document's revision history",
    description="Read revision dates, grants, workflow version, decisions and latest job state. No writes."
    + HR_TEXT
    + TRY,
    dependencies=SESSION,
    responses=ADMIN,
    response_model=q.Page[Revision],
)
async def history(hr: HR, document_id: UUID, limit: Limit = 20, cursor: Cursor = None):
    await q.document(hr, document_id)
    return await q.page(
        hr.cur,
        q.HR_SELECT + q.HR_FROM + " WHERE " + q.HR_DOCUMENT + " AND d.id=%s",
        (*q.scope(hr), document_id),
        limit,
        cursor,
    )


@router.get(
    "/hr/document-versions/{version_id}",
    summary="Inspect an original and its evidence",
    description="Read untrusted Markdown as text (null for pending PDF or DOCX), original file metadata, private revision evidence and linked answers, including drafts and revoked history. An unreadable or damaged original returns 503. No writes."
    + HR_TEXT
    + TRY,
    dependencies=SESSION,
    responses=ADMIN,
    response_model=Preview,
)
async def preview(hr: HR, version_id: UUID):
    row = await q.revision(hr, version_id, True)
    row["markdown"] = (
        await hr.request.app.state.originals.markdown(row)
        if row["media_type"] == formats.MARKDOWN
        else None
    )
    del row["content"], row["object_key"]
    return row


@router.patch(
    "/hr/document-versions/{version_id}",
    summary="Change draft applicability",
    description="Replace dates and all audience pairs on a draft. Linked answers inherit the new scope. Advance document_version."
    + WRITE_TEXT,
    dependencies=WRITE,
    responses=WRITE_ERRORS,
    response_model=Revision,
)
async def edit(hr: HR, version_id: UUID, payload: Edit):
    return await publication.transition(hr, version_id, payload, "edit")


@router.post(
    "/hr/document-versions/{version_id}/approve",
    summary="Publish or replace a policy revision",
    description="Approve a Markdown draft and enqueue indexing. PDF and DOCX return 409 until extracted and reviewed. An explicit replace_version_id immediately revokes an older approval of this document and queues removal. Other overlapping approvals return 409. Both changes commit together."
    + WRITE_TEXT,
    dependencies=WRITE,
    responses=WRITE_ERRORS,
    response_model=Revision,
)
async def approve(hr: HR, version_id: UUID, payload: Approval):
    return await publication.transition(hr, version_id, payload, "approve")


@router.post(
    "/hr/document-versions/{version_id}/revoke",
    summary="Revoke an approved revision",
    description="Withdraw all reader access, citations and dependent FAQs immediately. Queue removal in the same transaction."
    + WRITE_TEXT,
    dependencies=WRITE,
    responses=WRITE_ERRORS,
    response_model=Revision,
)
async def revoke(hr: HR, version_id: UUID, payload: Decision):
    return await publication.transition(hr, version_id, payload, "revoke")


@router.get(
    "/documents",
    summary="List readable policies and section links",
    description="Browse available guides. Section links can be empty while indexing is pending."
    + READER_TEXT,
    dependencies=SESSION,
    responses=READ,
    response_model=q.Page[Readable],
)
async def documents(session: Reader, day: Day = None, limit: Limit = 20, cursor: Cursor = None):
    return await q.page(session[0], q.READ_LIST, q.reader_scope(session, day), limit, cursor)


@router.get(
    "/document-versions/{version_id}",
    summary="Read an approved Markdown file",
    description="Return the verified original as untrusted text. Never render raw HTML. An unreadable or damaged original returns 503."
    + READER_TEXT,
    dependencies=SESSION,
    responses=READ,
    response_model=Original,
)
async def original(request: Request, session: Reader, version_id: UUID, day: Day = None):
    args = (*q.reader_scope(session, day), version_id)
    row = await q.single(session[0], q.READ_FILE, args)
    markdown = await request.app.state.originals.markdown(row)
    # A withdrawal may have committed while waiting for object storage.
    await q.single(session[0], "SELECT v.id " + q.READ_FROM + q.VISIBLE + " AND v.id=%s", args)
    return Original(id=row["id"], title=row["title"], revision=row["revision"], markdown=markdown)


@router.get(
    "/document-sections/{section_id}",
    summary="Open a citation",
    description="Recheck access before returning the cited passage and location." + READER_TEXT,
    dependencies=SESSION,
    responses=READ,
    response_model=Citation,
)
async def citation(session: Reader, section_id: UUID, day: Day = None):
    return await q.single(session[0], q.READ_SECTION, (*q.reader_scope(session, day), section_id))


@router.get(
    "/document-faqs",
    summary="List supported policy answers",
    description="Each answer inherits the exact supporting revision's scope." + READER_TEXT,
    dependencies=SESSION,
    responses=READ,
    response_model=q.Page[Answer],
)
async def answers(session: Reader, day: Day = None, limit: Limit = 20, cursor: Cursor = None):
    return await q.page(session[0], q.READ_FAQ, q.reader_scope(session, day), limit, cursor, "q")


@router.get(
    "/document-faqs/{faq_id}",
    summary="Open an answer with its clause reference",
    description="Recheck the supporting policy before returning an answer." + READER_TEXT,
    dependencies=SESSION,
    responses=READ,
    response_model=Answer,
)
async def answer(session: Reader, faq_id: UUID, day: Day = None):
    return await q.single(
        session[0], q.READ_FAQ + " AND q.id=%s", (*q.reader_scope(session, day), faq_id)
    )


DOWNLOAD = {
    200: {
        "description": "Verified original attachment. Save locally for inspection.",
        "headers": {
            "Content-Disposition": {
                "schema": {"type": "string"},
                "example": "attachment; filename*=UTF-8''pickup.md",
            }
        },
        "content": {
            media: {"schema": {"type": "string", "format": "binary"}}
            for media in formats.TYPES.values()
        },
    }
}


def attachment(row, raw):
    return Response(
        raw,
        media_type=row["media_type"],
        headers={
            "Content-Disposition": "attachment; filename*=UTF-8''"
            + quote(row["filename"], safe=""),
            "Cache-Control": "private, no-store",
            "X-Content-Type-Options": "nosniff",
        },
    )


@router.get(
    "/hr/document-versions/{version_id}/file",
    summary="Download a private original for HR review",
    description="Download the original bytes for a revision, including drafts or revoked history. Integrity failures return 503. No writes."
    + HR_TEXT
    + TRY,
    dependencies=SESSION,
    response_class=Response,
    responses={**ADMIN, **DOWNLOAD},
)
async def hr_file(hr: HR, version_id: UUID):
    row = await q.revision(hr, version_id, True)
    raw = await hr.request.app.state.originals.read(row)
    await q.revision(hr, version_id)
    return attachment(row, raw)


@router.get(
    "/document-versions/{version_id}/file",
    summary="Download an approved original",
    description="Return the exact original attachment after verifying its digest and rechecking reader access. Integrity failures return 503."
    + READER_TEXT,
    dependencies=SESSION,
    response_class=Response,
    responses={**READ, **DOWNLOAD},
)
async def reader_file(request: Request, session: Reader, version_id: UUID, day: Day = None):
    args = (*q.reader_scope(session, day), version_id)
    row = await q.single(session[0], q.READ_FILE, args)
    raw = await request.app.state.originals.read(row)
    await q.single(session[0], "SELECT v.id " + q.READ_FROM + q.VISIBLE + " AND v.id=%s", args)
    return attachment(row, raw)
