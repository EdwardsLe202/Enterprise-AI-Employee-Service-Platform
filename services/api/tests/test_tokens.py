from uuid import uuid4

from pydantic import SecretStr

from app.core.config import Settings
from app.modules.auth.tokens import handle, unpack


def test_handles_are_purpose_bound_and_tamper_evident():
    settings = Settings.model_construct(auth_secret=SecretStr("x" * 32))
    tenant, nonce = uuid4(), uuid4()
    value = handle(settings, "invitation", tenant, nonce)
    assert unpack(settings, "invitation", value) == (tenant, nonce)
    assert unpack(settings, "session", value) is None
    assert unpack(settings, "invitation", uuid4().hex + value[32:]) is None
    assert unpack(settings, "invitation", "x" * 130) is None
