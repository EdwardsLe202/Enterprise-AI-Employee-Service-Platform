"""Only explicitly requested, sufficiently old and unreferenced objects are removable."""

import hashlib
from datetime import UTC, datetime, timedelta
from io import BytesIO
from unittest.mock import Mock

import pytest

from app.modules.documents.originals import BUCKET
from services.api.migrations.check_originals import check

PREFIX = "originals/aaaa1111-1234-1234-1234-aaaa11111111/"
KNOWN = PREFIX + "bbbb2222-1234-1234-1234-bbbb22222222"
ORPHAN = PREFIX + "cccc3333-1234-1234-1234-cccc33333333"
RECENT = PREFIX + "dddd4444-1234-1234-1234-dddd44444444"


@pytest.mark.parametrize("delete", [False, True])
def test_respects_grace_period_and_file_references(delete):
    client, db = Mock(), Mock()
    db.execute.return_value = [(KNOWN, 1, hashlib.sha256(b"x").hexdigest())]
    client.get_object.return_value = {"Body": BytesIO(b"x"), "ContentLength": 1}
    now = datetime.now(UTC)
    old = now - timedelta(days=2)
    client.get_paginator.return_value.paginate.return_value = [
        {"Contents": [{"Key": key, "LastModified": old} for key in (KNOWN, ORPHAN, "other")]},
        {"Contents": [{"Key": RECENT, "LastModified": now}]},
    ]
    check(db, client, delete=delete)
    if delete:
        client.delete_object.assert_called_once_with(Bucket=BUCKET, Key=ORPHAN)
    else:
        client.delete_object.assert_not_called()


def test_maintenance_stops_on_mismatch():
    client, db = Mock(), Mock()
    db.execute.return_value = [(KNOWN, 1, hashlib.sha256(b"x").hexdigest())]
    client.get_object.return_value = {"Body": BytesIO(b"y"), "ContentLength": 1}
    with pytest.raises(RuntimeError, match="Restore"):
        check(db, client, delete=True)
    client.delete_object.assert_not_called()
