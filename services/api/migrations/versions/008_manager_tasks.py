"""Limit assignment changes to HR and task completion to the current manager."""

from alembic import op

revision = "008_manager_tasks"
down_revision = "007_hr_onboarding"

TENANT = "tenant_id = NULLIF(current_setting('app.tenant_id',true),'')::uuid"
ACTOR = "NULLIF(current_setting('app.manager_actor',true),'')::uuid"
MANAGER = f"""
    {TENANT} AND responsible_role='LINE_MANAGER'
    AND task_code IN ('GREET','INTRODUCE_TEAM','FIRST_WEEK')
    AND EXISTS (
        SELECT FROM assignments a
        JOIN employees e ON (e.tenant_id,e.id)=(a.tenant_id,a.employee_id)
        JOIN role_grants g ON (g.tenant_id,g.employee_id)=(a.tenant_id,a.manager_id)
        WHERE (a.tenant_id,a.employee_id)=(onboarding_tasks.tenant_id,onboarding_tasks.employee_id)
        AND e.lifecycle IN ('PRE_HIRE','ONBOARDING') AND a.manager_id={ACTOR}
        AND tstzrange(a.valid_from_at,a.valid_to_at,'[)') @> statement_timestamp()
        AND g.role_code='LINE_MANAGER' AND (g.office_id IS NULL OR g.office_id=e.office_id)
        AND g.granted_at<=statement_timestamp() AND g.revoked_at IS NULL)
"""


def upgrade():
    for table, field, office in (
        ("employees", "version", "employees.office_id"),
        (
            "assignments",
            "valid_to_at",
            """(SELECT e.office_id FROM employees e
            WHERE (e.tenant_id,e.id)=(assignments.tenant_id,assignments.employee_id))""",
        ),
    ):
        scope = f"""{TENANT} AND EXISTS (
            SELECT FROM role_grants g WHERE g.tenant_id={table}.tenant_id
              AND g.employee_id=NULLIF(current_setting('app.hr_actor',true),'')::uuid
              AND g.role_code='HR_OPERATIONS' AND g.granted_at<=statement_timestamp()
              AND g.revoked_at IS NULL AND (g.office_id IS NULL OR g.office_id={office}))"""
        op.execute(f"GRANT UPDATE ({field}) ON {table} TO employee_app")
        op.execute(f"""CREATE POLICY hr_transfer ON {table} FOR UPDATE TO employee_app
            USING ({scope}) WITH CHECK ({scope})""")
    op.execute("GRANT UPDATE (completed_at,completed_by) ON onboarding_tasks TO employee_app")
    op.execute(f"""CREATE POLICY manager_complete ON onboarding_tasks FOR UPDATE TO employee_app
        USING ({MANAGER} AND completed_at IS NULL)
        WITH CHECK ({MANAGER} AND completed_by={ACTOR} AND completed_at IS NOT NULL)""")


def downgrade():
    op.execute("DROP POLICY manager_complete ON onboarding_tasks")
    op.execute("REVOKE UPDATE (completed_at,completed_by) ON onboarding_tasks FROM employee_app")
    for table, field in (("employees", "version"), ("assignments", "valid_to_at")):
        op.execute(f"DROP POLICY hr_transfer ON {table}")
        op.execute(f"REVOKE UPDATE ({field}) ON {table} FROM employee_app")
