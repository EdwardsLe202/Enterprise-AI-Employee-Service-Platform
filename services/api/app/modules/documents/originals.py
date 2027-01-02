"""Private revision bytes. Only pass file references from authorized database reads."""

import asyncio
import hashlib
from uuid import uuid4

from app.infrastructure.storage import Storage


class Originals:
    def __init__(self, storage: Storage):
        self.storage = storage

    def _write(self, key, raw, media):
        self.storage.create(key, raw, media)
        if self.storage.read(key, len(raw)) != raw:
            raise OSError("Original verification failed")

    async def store(self, hr, name, raw, media):
        file_id = uuid4()
        key = f"originals/{hr.tenant}/{file_id}"
        # Insert first so maintenance cannot race a write holding a table lock.
        await hr.cur.execute(
            """INSERT INTO document_files
               (tenant_id,id,object_key,original_name,media_type,byte_count)
               VALUES (%s,%s,%s,%s,%s,%s)""",
            (hr.tenant, file_id, key, name, media, len(raw)),
        )
        await asyncio.to_thread(self._write, key, raw, media)
        return file_id

    async def read(self, row):
        raw = row["content"]
        if raw is None:
            raw = await asyncio.to_thread(self.storage.read, row["object_key"], row["byte_count"])
        if hashlib.sha256(raw).hexdigest() != row["content_digest"]:
            raise OSError("Original digest mismatch")
        return raw

    async def markdown(self, row):
        return (await self.read(row)).decode("utf-8")
