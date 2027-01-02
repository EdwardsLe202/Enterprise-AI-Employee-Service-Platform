from typing import Protocol

from app.core.config import Settings

from .s3 import S3Storage, s3_client


class Storage(Protocol):
    def read(self, key: str, size: int) -> bytes: ...
    def create(self, key: str, raw: bytes, media: str) -> None: ...
    def close(self) -> None: ...


def storage(settings: Settings) -> Storage:
    if settings.storage_provider == "s3":
        return S3Storage(
            s3_client(
                settings.s3_endpoint,
                settings.s3_access_key,
                settings.s3_secret_key.get_secret_value(),
            ),
            settings.storage_bucket,
        )
    raise ValueError("Unsupported storage provider")
