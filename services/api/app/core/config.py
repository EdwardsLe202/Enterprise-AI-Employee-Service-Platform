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

    @field_validator("postgres_password")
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
