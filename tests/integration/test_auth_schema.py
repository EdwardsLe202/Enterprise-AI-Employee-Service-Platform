import os
from uuid import uuid4

import psycopg
import pytest

from fixtures.employee_data import fixture_id


def test_auth_tables_require_tenant_and_audit_is_append_only(owner):
    with psycopg.connect(user="employee_app", password=os.environ["APP_DB_PASSWORD"]) as conn:
        for table in ("invitations", "otp_challenges", "sessions", "operations", "audit_log"):
            assert conn.execute(
                "SELECT relrowsecurity FROM pg_class WHERE relname=%s", (table,)
            ).fetchone() == (True,)
            with pytest.raises(psycopg.errors.InsufficientPrivilege), conn.transaction():
                conn.execute(
                    psycopg.sql.SQL("DELETE FROM {}").format(psycopg.sql.Identifier(table))
                )
        with pytest.raises(psycopg.errors.InsufficientPrivilege), conn.transaction():
            conn.execute("UPDATE audit_log SET decision='ALLOW'")
        with pytest.raises(psycopg.errors.InsufficientPrivilege), conn.transaction():
            conn.execute(
                """INSERT INTO invitations (tenant_id, employee_id, recipient, token_digest, expires_at)
                VALUES (%s,%s,'test@example.test',%s,now())""",
                (fixture_id("A"), fixture_id("EMP001"), uuid4().bytes),
            )


def test_invitation_cannot_back_another_employees_session(owner):
    tenant = fixture_id("A")
    invitation = owner.execute(
        """INSERT INTO invitations
        (tenant_id, employee_id, recipient, token_digest, expires_at)
        VALUES (%s,%s,'test@example.test',%s,now()) RETURNING id""",
        (tenant, fixture_id("EMP002"), uuid4().bytes),
    ).fetchone()[0]
    with pytest.raises(psycopg.errors.ForeignKeyViolation), owner.transaction():
        owner.execute(
            """INSERT INTO sessions
            (tenant_id, employee_id, invitation_id, token_digest, expires_at)
            VALUES (%s,%s,%s,%s,now())""",
            (tenant, fixture_id("EMP001"), invitation, uuid4().bytes),
        )
