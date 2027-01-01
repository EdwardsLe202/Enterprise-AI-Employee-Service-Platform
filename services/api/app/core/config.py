from pydantic import Field, SecretStr, ValidationError, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(hide_input_in_errors=True)

    app_env: str = Field(pattern=r"\S")
    postgres_db: str = Field(pattern=r"\S")
    postgres_user: str = Field(pattern=r"\S")
    postgres_password: SecretStr
    db_host: str = Field(pattern=r"\S")
    db_port: int = Field(gt=0, le=65535)
    smtp_host: str = Field(pattern=r"\S")
    smtp_port: int = Field(gt=0, le=65535)

    storage_provider: str = Field(default="s3", pattern="^s3$")
    storage_bucket: str = Field(default="policy-originals", pattern="^[a-z0-9-]{3,63}$")
    s3_endpoint: str = Field(pattern=r"^https?://[^/?#@\s]+$")
    s3_access_key: str = Field(min_length=3)
    s3_secret_key: SecretStr = Field(min_length=8)
    auth_secret: SecretStr = Field(min_length=32)
    portal_origin: str = "http://localhost:3000"
    invitation_ttl_hours: int = Field(default=72, gt=0, le=720)
    otp_ttl_seconds: int = Field(default=300, gt=0, le=900)
    otp_max_failures: int = Field(default=5, gt=0, le=10)
    otp_send_limit: int = Field(default=3, gt=0, le=10)
    otp_window_seconds: int = Field(default=600, gt=0, le=86400)
    session_ttl_seconds: int = Field(default=28800, gt=0, le=86400)

    @field_validator("postgres_password", "auth_secret", "s3_secret_key")
    @classmethod
    def require_password(cls, value: SecretStr) -> SecretStr:
        if not value.get_secret_value().strip():
            raise ValueError("empty password")
        return value


def load_settings() -> Settings:
    try:
        return Settings()
    except ValidationError as exc:
        names = ", ".join(str(error["loc"][0]).upper() for error in exc.errors())
        raise RuntimeError(f"Missing or invalid configuration: {names}") from None
