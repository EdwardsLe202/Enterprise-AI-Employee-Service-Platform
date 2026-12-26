"""Run only against the disposable PostgreSQL service started by make check."""

import os
from secrets import token_hex

import psycopg
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.modules.auth import mail
from fixtures.employee_data import seed


@pytest.fixture(scope="session", autouse=True)
def seeded_database():
    if os.getenv("APP_ENV") != "test" or os.getenv("PGHOST") != "db":
        pytest.fail("Run integration tests through make check in the disposable test project")
    for _ in range(2):
        with psycopg.connect() as conn:
            seed(conn)


@pytest.fixture
def owner():
    with psycopg.connect() as conn, conn.transaction(force_rollback=True):
        yield conn


ORIGIN = "https://portal.example.test"


@pytest.fixture
def browser(monkeypatch):
    for name, value in {
        "POSTGRES_DB": os.environ["PGDATABASE"],
        "POSTGRES_USER": "employee_app",
        "POSTGRES_PASSWORD": os.environ["APP_DB_PASSWORD"],
        "DB_HOST": "db",
        "DB_PORT": "5432",
        "SMTP_HOST": "mailpit",
        "SMTP_PORT": "1025",
        "AUTH_SECRET": token_hex(32),
        "PORTAL_ORIGIN": ORIGIN,
        "OTP_MAX_FAILURES": "2",
        "OTP_SEND_LIMIT": "2",
    }.items():
        monkeypatch.setenv(name, value)
    inbox = []
    monkeypatch.setattr(
        mail, "deliver", lambda settings, to, subject, body: inbox.append((to, body))
    )
    with TestClient(app, base_url=ORIGIN, headers={"origin": ORIGIN}) as client:
        yield client, inbox
