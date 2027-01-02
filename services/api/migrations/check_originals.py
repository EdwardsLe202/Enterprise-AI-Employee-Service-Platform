"""Verify the private bucket and optionally collect abandoned uploads during maintenance."""

import argparse
import hashlib
import os
import re
from contextlib import ExitStack, closing
from datetime import UTC, datetime, timedelta
from uuid import UUID

import psycopg
from botocore.exceptions import ClientError

from app.infrastructure.storage.s3 import configured_client

BUCKET = os.environ.get("STORAGE_BUCKET", "policy-originals")


def eligible(key, modified, cutoff):
    if modified >= cutoff or not re.fullmatch(r"originals/[0-9a-f-]{36}/[0-9a-f-]{36}", key):
        return False
    try:
        return all(str(UUID(value)) == value for value in key.split("/")[1:])
    except ValueError:
        return False


def verified(client, key, size, digest):
    response = client.get_object(Bucket=BUCKET, Key=key)
    with closing(response["Body"]) as stream:
        if response["ContentLength"] == size:
            raw = stream.read()
            if hashlib.sha256(raw).hexdigest() == digest:
                return raw
    raise RuntimeError("Restore the missing or damaged original before cleanup")


def check(db, client, *, delete=False, source=None):
    if delete and source:
        raise ValueError("Disable cleanup during migration")
    # Maintenance needs a complete owner view. Never collect based on a tenant-filtered read.
    db.execute("SET LOCAL row_security = off")
    if delete or source:
        db.execute("LOCK TABLE document_files IN SHARE MODE NOWAIT")
    cutoff = datetime.now(UTC) - timedelta(days=1)
    rows = db.execute("""
        SELECT f.object_key,f.byte_count,v.content_digest FROM document_files f
        LEFT JOIN document_versions v ON (v.tenant_id,v.file_key)=(f.tenant_id,f.id)
        WHERE f.object_key IS NOT NULL
    """)
    known = set()
    for key, size, digest in rows:
        if source:
            raw = verified(source, key, size, digest)
            try:
                client.put_object(
                    Bucket=BUCKET, Key=key, Body=raw, ContentType="text/markdown", IfNoneMatch="*"
                )
            except ClientError as error:
                if error.response["ResponseMetadata"]["HTTPStatusCode"] != 412:
                    raise
        verified(client, key, size, digest)
        known.add(key)
    candidates = []
    for page in client.get_paginator("list_objects_v2").paginate(
        Bucket=BUCKET, Prefix="originals/"
    ):
        for item in page.get("Contents", []):
            key = item["Key"]
            if key not in known and eligible(key, item["LastModified"], cutoff):
                candidates.append(key)
    if delete:
        for key in candidates:
            client.delete_object(Bucket=BUCKET, Key=key)
    print(
        f"Verified originals: {len(known)}. Orphans older than 24h: {len(candidates)}. Delete: {delete}."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--delete-orphans", action="store_true")
    mode.add_argument("--copy-from-minio", action="store_true")
    args = parser.parse_args()
    with ExitStack() as stack:
        db = stack.enter_context(psycopg.connect())
        client = stack.enter_context(closing(configured_client()))
        source = (
            stack.enter_context(closing(configured_client("MINIO")))
            if args.copy_from_minio
            else None
        )
        check(db, client, delete=args.delete_orphans, source=source)
