"""Run only against the disposable PostgreSQL service started by make check."""

import os

import psycopg
import pytest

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
