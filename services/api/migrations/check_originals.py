"""Verify the private bucket and optionally collect abandoned uploads during maintenance."""

import argparse
import hashlib
import os
import re
from contextlib import closing
from datetime import UTC, datetime, timedelta
from uuid import UUID

import psycopg

from app.modules.documents.originals import BUCKET, s3_client


def eligible(key, modified, cutoff):
    if modified >= cutoff or not re.fullmatch(r"originals/[0-9a-f-]{36}/[0-9a-f-]{36}", key):
        return False
    try:
        return all(str(UUID(value)) == value for value in key.split("/")[1:])
    except ValueError:
        return False


def check(db, client, *, delete=False):
    # Maintenance needs a complete owner view. Never collect based on a tenant-filtered read.
    db.execute("SET LOCAL row_security = off")
    if delete:
        db.execute("LOCK TABLE document_files IN SHARE MODE NOWAIT")
    cutoff = datetime.now(UTC) - timedelta(days=1)
    rows = db.execute("""
        SELECT f.object_key,f.byte_count,v.content_digest FROM document_files f
        LEFT JOIN document_versions v ON (v.tenant_id,v.file_key)=(f.tenant_id,f.id)
        WHERE f.object_key IS NOT NULL
    """)
    known = set()
    for key, size, digest in rows:
        response = client.get_object(Bucket=BUCKET, Key=key)
        with closing(response["Body"]) as stream:
            if (
                response["ContentLength"] != size
                or hashlib.sha256(stream.read()).hexdigest() != digest
            ):
                raise RuntimeError("Restore the missing or damaged original before cleanup")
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
    parser.add_argument("--delete-orphans", action="store_true")
    args = parser.parse_args()
    with (
        psycopg.connect() as db,
        closing(
            s3_client(
                "http://minio:9000",
                os.environ["MINIO_ROOT_USER"],
                os.environ["MINIO_ROOT_PASSWORD"],
            )
        ) as client,
    ):
        check(db, client, delete=args.delete_orphans)
