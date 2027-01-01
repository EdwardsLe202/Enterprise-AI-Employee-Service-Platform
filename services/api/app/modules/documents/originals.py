"""Private revision bytes. Only pass file references from authorized database reads."""

import asyncio
import hashlib
from contextlib import closing
from uuid import uuid4

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError

from app.core.config import Settings

from .schemas import MAX_FILE

BUCKET = "policy-originals"
MEDIA_TYPE = "text/markdown"


def s3_client(endpoint, access_key, secret_key):
    return boto3.session.Session().client(
        "s3",
        endpoint_url=endpoint,
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_key,
        region_name="us-east-1",
        config=Config(
            signature_version="s3v4",
            s3={"addressing_style": "path"},
            connect_timeout=2,
            read_timeout=3,
            retries={"total_max_attempts": 1},
        ),
    )


class Originals:
    def __init__(self, settings: Settings):
        self.client = s3_client(
            settings.minio_endpoint,
            settings.minio_access_key,
            settings.minio_secret_key.get_secret_value(),
        )

    def _read(self, key, size):
        response = self.client.get_object(Bucket=BUCKET, Key=key)
        with closing(response["Body"]) as stream:
            if response["ContentLength"] != size or not 0 < size <= MAX_FILE:
                raise OSError("Unexpected original size")
            return stream.read()

    def _write(self, key, raw):
        self.client.put_object(
            Bucket=BUCKET, Key=key, Body=raw, ContentType=MEDIA_TYPE, IfNoneMatch="*"
        )
        if self._read(key, len(raw)) != raw:
            raise OSError("Original verification failed")

    async def store(self, hr, name, raw):
        file_id = uuid4()
        key = f"originals/{hr.tenant}/{file_id}"
        # Insert first so maintenance cannot race a write holding a table lock.
        await hr.cur.execute(
            """INSERT INTO document_files
               (tenant_id,id,object_key,original_name,media_type,byte_count)
               VALUES (%s,%s,%s,%s,%s,%s)""",
            (hr.tenant, file_id, key, name, MEDIA_TYPE, len(raw)),
        )
        try:
            await asyncio.to_thread(self._write, key, raw)
        except (BotoCoreError, ClientError) as exc:
            # Propagate out of the entire transaction, including a batch savepoint.
            raise OSError("Original storage unavailable") from exc
        return file_id

    async def markdown(self, row):
        raw = row["content"]
        if raw is None:
            try:
                raw = await asyncio.to_thread(self._read, row["object_key"], row["byte_count"])
            except (BotoCoreError, ClientError) as exc:
                raise OSError("Original storage unavailable") from exc
        if hashlib.sha256(raw).hexdigest() != row["content_digest"]:
            raise OSError("Original digest mismatch")
        return raw.decode("utf-8")
