"""Run only in make check on the disposable store after restarting SeaweedFS."""

import os
from contextlib import closing
from datetime import UTC, datetime, timedelta
from unittest.mock import patch
from uuid import uuid4

import psycopg
from botocore.exceptions import ClientError

from app.infrastructure.storage.s3 import configured_client
from services.api.migrations import check_originals as maintenance

if __name__ == "__main__":
    if os.environ.get("APP_ENV") != "test" or os.environ.get("PGHOST") != "db":
        raise RuntimeError("Disposable storage tests only")
    with psycopg.connect() as db, closing(configured_client()) as client:
        orphan = {"Bucket": maintenance.BUCKET, "Key": f"originals/{uuid4()}/{uuid4()}"}
        client.put_object(**orphan, Body=b"abandoned", IfNoneMatch="*")
        maintenance.check(db, client, delete=True)
        client.head_object(**orphan)
        with patch.object(maintenance, "datetime") as clock:
            clock.now.return_value = datetime.now(UTC) + timedelta(days=2)
            maintenance.check(db, client, delete=True)
        try:
            client.head_object(**orphan)
        except ClientError as err:
            assert err.response["ResponseMetadata"]["HTTPStatusCode"] == 404
        else:
            raise AssertionError("Orphan was not collected")
        maintenance.check(db, client)
