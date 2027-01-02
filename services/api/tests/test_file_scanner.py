"""The scanner must explicitly return a clean verdict before any original is stored."""

import asyncio
from unittest.mock import AsyncMock, Mock

import pytest

from app.modules.documents.files import scan
from app.modules.onboarding.access import Rejected


@pytest.mark.parametrize("response", [b"stream: Test.Signature FOUND\0", b"stream: ERROR\0"])
def test_scanner_verdict(monkeypatch, response):
    reader, writer = AsyncMock(), Mock()
    reader.readuntil.return_value = response
    writer.wait_closed = AsyncMock()
    writer.drain = AsyncMock()
    monkeypatch.setattr(asyncio, "open_connection", AsyncMock(return_value=(reader, writer)))
    with pytest.raises(Rejected if b"FOUND" in response else OSError) as error:
        asyncio.run(scan(b"demo"))
    if isinstance(error.value, Rejected):
        assert error.value.code == "unsafe_file"
    writer.close.assert_called_once()
