import asyncio
from unittest.mock import AsyncMock

import psycopg
import pytest
from fastapi.testclient import TestClient

from app import health
from app.main import app


@pytest.fixture(autouse=True)
def settings(monkeypatch):
    for key, value in {
        "MINIO_ENDPOINT": "http://minio:9000",
        "MINIO_ACCESS_KEY": "test-api",
        "MINIO_SECRET_KEY": "test-only",
        "AUTH_SECRET": "x" * 32,
        "APP_ENV": "test",
        "POSTGRES_DB": "test_db",
        "POSTGRES_USER": "test_user",
        "POSTGRES_PASSWORD": "test-only",
        "DB_HOST": "db",
        "DB_PORT": "5432",
        "SMTP_HOST": "mailpit",
        "SMTP_PORT": "1025",
    }.items():
        monkeypatch.setenv(key, value)


@pytest.mark.parametrize("error", [psycopg.OperationalError("test-only"), TimeoutError()])
def test_health_and_recovery(monkeypatch, error):
    probe = AsyncMock(side_effect=[None, error, None])
    monkeypatch.setattr(health, "check_database", probe)
    with TestClient(app) as client:
        for code, state in [(200, "ready"), (503, "unavailable"), (200, "ready")]:
            ready = client.get("/health/ready")
            assert ready.status_code == code
            assert ready.json() == {"status": state}
            assert ready.headers["cache-control"] == "no-store"
            live = client.get("/health/live")
            assert live.status_code == 200
            assert live.json() == {"status": "ok"}
    assert probe.await_count == 3


@pytest.mark.parametrize("password", [None, "", "   "])
def test_requires_password_on_startup(monkeypatch, password):
    if password is None:
        monkeypatch.delenv("POSTGRES_PASSWORD")
    else:
        monkeypatch.setenv("POSTGRES_PASSWORD", password)
    with pytest.raises(RuntimeError, match="POSTGRES_PASSWORD"), TestClient(app):
        pass


def test_invalid_configuration_hides_values(monkeypatch):
    monkeypatch.setenv("DB_PORT", "sensitive-value")
    with pytest.raises(RuntimeError, match="DB_PORT") as error, TestClient(app):
        pass
    assert "sensitive-value" not in str(error.value)
    assert "test-only" not in str(error.value)


def test_slow_probe_is_cancelled(monkeypatch):
    async def slow_probe(settings):
        await asyncio.sleep(1)

    monkeypatch.setattr(health, "READINESS_TIMEOUT", 0.01)
    monkeypatch.setattr(health, "check_database", slow_probe)
    with TestClient(app) as client:
        response = client.get("/health/ready")
        assert response.status_code == 503
        assert response.json() == {"status": "unavailable"}


def test_preserves_password_whitespace(monkeypatch):
    monkeypatch.setenv("POSTGRES_PASSWORD", " test-only ")
    with TestClient(app):
        assert app.state.settings.postgres_password.get_secret_value() == " test-only "
