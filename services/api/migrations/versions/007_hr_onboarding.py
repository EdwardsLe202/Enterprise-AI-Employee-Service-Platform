"""Allow scoped onboarding inserts and changes to appointment details."""

from alembic import op

revision = "007_hr_onboarding"
down_revision = "006_invitation_events"

TABLES = ("employees", "assignments", "appointments")
SCOPE = "tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid"
FIELDS = "starts_at, ends_at, location, version"


def scope(table):
    office = f"{table}.office_id"
    if table == "assignments":
        office = """(SELECT e.office_id FROM employees e WHERE
                    (e.tenant_id,e.id)=(assignments.tenant_id,assignments.employee_id))"""
    return f"""{SCOPE} AND EXISTS (
        SELECT FROM role_grants g WHERE g.tenant_id={table}.tenant_id
        AND g.employee_id=NULLIF(current_setting('app.hr_actor',true),'')::uuid
        AND g.role_code='HR_OPERATIONS' AND g.granted_at<=now() AND g.revoked_at IS NULL
        AND (g.office_id IS NULL OR g.office_id={office}))"""


def upgrade():
    for table in TABLES:
        op.execute(
            f"CREATE POLICY hr_insert ON {table} FOR INSERT TO employee_app WITH CHECK ({scope(table)})"
        )
        op.execute(f"GRANT INSERT ON {table} TO employee_app")
    op.execute(f"""CREATE POLICY hr_edit ON appointments FOR UPDATE TO employee_app
                   USING ({scope("appointments")}) WITH CHECK ({scope("appointments")})""")
    op.execute(f"GRANT UPDATE ({FIELDS}) ON appointments TO employee_app")


def downgrade():
    op.execute(f"REVOKE UPDATE ({FIELDS}) ON appointments FROM employee_app")
    op.execute("DROP POLICY hr_edit ON appointments")
    for table in TABLES:
        op.execute(f"REVOKE INSERT ON {table} FROM employee_app")
        op.execute(f"DROP POLICY hr_insert ON {table}")
