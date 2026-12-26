"""Provision the local API login, then migrate with the separate database owner."""

import os

import psycopg
from alembic import command
from alembic.config import Config
from psycopg import sql


def bootstrap() -> None:
    password = os.environ["APP_DB_PASSWORD"]
    if not password.strip() or password == os.environ["PGPASSWORD"]:
        raise RuntimeError("Set a distinct, nonempty APP_DB_PASSWORD")

    with psycopg.connect() as owner:
        role = owner.execute(
            """SELECT rolsuper, rolbypassrls, rolcreaterole, rolcreatedb
               FROM pg_roles WHERE rolname = 'employee_app'"""
        ).fetchone()
        if role is None:
            # Keep plaintext credentials out of DDL and server statement logs.
            verifier = owner.pgconn.encrypt_password(
                password.encode(), b"employee_app", b"scram-sha-256"
            ).decode()
            owner.execute(
                sql.SQL("CREATE ROLE employee_app LOGIN NOINHERIT PASSWORD {}").format(
                    sql.Literal(verifier)
                )
            )
        elif any(role):
            raise RuntimeError("employee_app must be an unprivileged login")

    # Fail before migrating if the volume was initialized with a different password.
    with psycopg.connect(user="employee_app", password=password):
        pass
    command.upgrade(Config("alembic.ini"), "head")


if __name__ == "__main__":
    bootstrap()
