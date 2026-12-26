"""Separate routing handles, stored verifiers and CSRF tokens by purpose."""

import hmac
from uuid import UUID, uuid4

from app.core.config import Settings


def digest(settings: Settings, purpose: str, value: str) -> bytes:
    return hmac.digest(
        settings.auth_secret.get_secret_value().encode(), f"{purpose}:{value}".encode(), "sha256"
    )


def handle(settings: Settings, purpose: str, tenant: UUID, nonce: UUID | None = None) -> str:
    payload = f"{tenant.hex}.{(nonce or uuid4()).hex}"
    return f"{payload}.{digest(settings, purpose, payload).hex()}"


def unpack(settings: Settings, purpose: str, value: str) -> tuple[UUID, UUID] | None:
    if len(value) != 130 or not value.isascii():
        return None
    payload, _, signature = value.rpartition(".")
    if not hmac.compare_digest(signature, digest(settings, purpose, payload).hex()):
        return None
    tenant, nonce = payload.split(".")
    return UUID(tenant), UUID(nonce)
