"""Synthetic authenticated requests on the disposable integration database."""

import psycopg

from app.main import app
from app.modules.auth.tokens import digest, handle
from fixtures.employee_data import fixture_id

TENANT = fixture_id("A")


def account(number="HR01", tenant=TENANT):
    settings = app.state.settings
    token = handle(settings, "session", tenant)
    with psycopg.connect() as conn:
        conn.execute(
            """INSERT INTO sessions (tenant_id,employee_id,account_id,token_digest,expires_at)
            VALUES (%s,%s,%s,%s,now()+interval '1 minute')""",
            (
                tenant,
                fixture_id(number),
                fixture_id("account/" + number),
                digest(settings, "lookup", token),
            ),
        )
    return {
        "Cookie": f"portal_session={token}",
        "X-CSRF-Token": digest(settings, "csrf", token).hex(),
    }
