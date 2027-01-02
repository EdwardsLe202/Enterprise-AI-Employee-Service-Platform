"""Validate originals before storing them. Extraction belongs to the indexing worker."""

import asyncio
import re
import struct
import zipfile
import zlib
from io import BytesIO
from pathlib import PurePosixPath
from xml.etree.ElementTree import ParseError

import pikepdf
from defusedxml import ElementTree
from defusedxml.common import DefusedXmlException

from app.modules.onboarding.access import Rejected

from .schemas import MAX_FILE

MARKDOWN = "text/markdown"
PDF = "application/pdf"
DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
TYPES = {".md": MARKDOWN, ".pdf": PDF, ".docx": DOCX}
MAX_BINARY = 10 * 1024 * 1024
MAX_BATCH = 2 * MAX_BINARY


def reject(code="invalid_file"):
    raise Rejected(
        422,
        code,
        {
            "invalid_file": "Tệp hỏng hoặc sai định dạng. Hãy xuất lại đúng loại tệp.",
            "unsafe_file": "Tệp có nội dung không an toàn. Hãy kiểm tra và gửi bản sạch.",
            "encrypted_file": "Hãy gửi tệp không có mật khẩu hoặc mã hóa.",
            "file_too_large": "Giới hạn 512 KiB cho Markdown và 10 MiB cho PDF hoặc DOCX.",
        }[code],
    )


def identify(name, raw, declared):
    media = TYPES.get(PurePosixPath(name or "").suffix.lower())
    if (
        not media
        or not raw
        or len(name) > 160
        or re.search(r"[/\\\x00-\x1f\x7f\u202a-\u202e\u2066-\u2069]", name)
    ):
        reject()
    if len(raw) > (MAX_FILE if media == MARKDOWN else MAX_BINARY):
        reject("file_too_large")
    mime = (declared or "").partition(";")[0].strip().lower()
    if mime not in ("", "application/octet-stream", media) and not (
        media == MARKDOWN and mime in ("text/plain", "text/x-markdown")
    ):
        reject()
    if media == MARKDOWN and raw.lstrip().lower().startswith(
        (b"%pdf-", b"pk\x03\x04", b"<!doctype html", b"<html")
    ):
        reject()
    return media


async def scan(raw):
    try:
        async with asyncio.timeout(30):
            reader, writer = await asyncio.open_connection("clamav", 3310)
            try:
                writer.write(b"zINSTREAM\0")
                for offset in range(0, len(raw), 65536):
                    chunk = raw[offset : offset + 65536]
                    writer.write(struct.pack("!I", len(chunk)) + chunk)
                    await writer.drain()
                writer.write(bytes(4))
                await writer.drain()
                result = await reader.readuntil(b"\0")
            finally:
                writer.close()
                await writer.wait_closed()
    except (asyncio.IncompleteReadError, asyncio.LimitOverrunError) as exc:
        raise OSError("Incomplete virus scan") from exc
    if result.endswith(b" FOUND\0"):
        reject("unsafe_file")
    if result != b"stream: OK\0":
        raise OSError("Virus scanner unavailable")


def check_pdf(raw):
    if not raw.startswith(b"%PDF-") or not raw.rstrip().endswith(b"%%EOF"):
        reject()
    forbidden = {
        "/JS",
        "/JavaScript",
        "/AA",
        "/OpenAction",
        "/EmbeddedFiles",
        "/EF",
        "/XFA",
        "/RichMediaContent",
    }
    try:
        with pikepdf.open(BytesIO(raw), attempt_recovery=False) as pdf:
            if pdf.is_encrypted:
                reject("encrypted_file")
            if not len(pdf.pages) or len(pdf.objects) > 100000:
                reject()
            pending = list(pdf.objects)
            while pending:
                obj = pending.pop()
                if isinstance(obj, (pikepdf.Dictionary, pikepdf.Stream)):
                    if forbidden.intersection(obj.keys()) or str(obj.get("/S", "")) in {
                        "/JavaScript",
                        "/Launch",
                        "/SubmitForm",
                        "/ImportData",
                        "/GoToR",
                        "/GoToE",
                        "/Rendition",
                    }:
                        reject("unsafe_file")
                    children = (value for _, value in obj.items())
                elif isinstance(obj, pikepdf.Array):
                    children = iter(obj)
                else:
                    continue
                pending.extend(
                    child
                    for child in children
                    if isinstance(child, pikepdf.Object) and not child.is_indirect
                )
            if pdf.get_warnings():
                reject()
    except pikepdf.PasswordError:
        reject("encrypted_file")
    except (pikepdf.PdfError, ValueError, TypeError, RuntimeError, RecursionError):
        reject()


def check_docx(raw):
    if raw.startswith(b"\xd0\xcf\x11\xe0"):
        reject("encrypted_file")
    if not raw.startswith(b"PK\x03\x04"):
        reject()
    try:
        with zipfile.ZipFile(BytesIO(raw)) as archive:
            files = archive.infolist()
            names = {entry.filename.casefold() for entry in files}
            if (
                len(files) > 1000
                or len(names) != len(files)
                or sum(e.file_size for e in files) > 50 * 1024 * 1024
            ):
                reject("unsafe_file")
            required = {"[Content_Types].xml", "_rels/.rels", "word/document.xml"}
            for entry in files:
                name = entry.filename
                lower = name.casefold()
                if entry.flag_bits & 1:
                    reject("encrypted_file")
                if (
                    name.startswith("/")
                    or "\\" in name
                    or ".." in PurePosixPath(name).parts
                    or entry.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
                    or entry.file_size > 200 * entry.compress_size
                    or lower.endswith((".bin", ".exe", ".dll", ".vbs", ".js", ".html"))
                    or lower.startswith(("word/embeddings/", "word/activex/"))
                ):
                    reject("unsafe_file")
                contents = archive.read(entry)
                if not lower.endswith((".xml", ".rels")):
                    continue
                root = ElementTree.fromstring(contents, forbid_dtd=True)
                if lower.endswith(".rels") and any(
                    r.get("TargetMode", "").lower() == "external"
                    or re.match(r"^[\w+.-]+:|^//", r.get("Target", ""))
                    for r in root
                ):
                    reject("unsafe_file")
                if name == "[Content_Types].xml":
                    if not any(
                        e.get("PartName") == "/word/document.xml"
                        and e.get("ContentType") == DOCX + ".main+xml"
                        for e in root
                    ):
                        reject()
                elif name == "_rels/.rels":
                    if not any(
                        e.get("Type", "").endswith("/officeDocument")
                        and e.get("Target", "").lstrip("/") == "word/document.xml"
                        for e in root
                    ):
                        reject()
                elif name == "word/document.xml":
                    ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
                    if root.tag != ns + "document" or root.find(ns + "body") is None:
                        reject()
                if any(
                    e.tag.rsplit("}", 1)[-1] in {"altChunk", "object", "control"}
                    or re.search(
                        r"\b(DDEAUTO|DDE|INCLUDETEXT|INCLUDEPICTURE)\b", e.text or "", re.IGNORECASE
                    )
                    and e.tag.endswith("}instrText")
                    for e in root.iter()
                ):
                    reject("unsafe_file")
                required.discard(name)
            if required:
                reject()
    except (
        zipfile.BadZipFile,
        zlib.error,
        LookupError,
        struct.error,
        ParseError,
        DefusedXmlException,
        ValueError,
        EOFError,
        NotImplementedError,
    ):
        reject()


async def verify(raw, media):
    if media == PDF:
        await asyncio.to_thread(check_pdf, raw)
    elif media == DOCX:
        await asyncio.to_thread(check_docx, raw)
    await scan(raw)
