"""Schedule welcome meetings and track onboarding tasks."""

from alembic import op
from migrations.tenant_access import enable_tenant_reads

revision = "004_onboarding"
down_revision = "003_access"


def upgrade() -> None:
    op.execute("""
        CREATE TABLE appointments (
            tenant_id uuid NOT NULL REFERENCES tenants(id),
            id uuid NOT NULL DEFAULT gen_random_uuid(),
            employee_id uuid NOT NULL,
            office_id uuid NOT NULL,
            kind text NOT NULL CHECK (kind IN ('WELCOME', 'ORIENTATION')),
            starts_at timestamptz NOT NULL,
            ends_at timestamptz NOT NULL,
            location text NOT NULL,
            cancelled_at timestamptz,
            version bigint NOT NULL DEFAULT 1 CHECK (version > 0),
            created_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY (tenant_id, id),
            FOREIGN KEY (tenant_id, employee_id) REFERENCES employees(tenant_id, id),
            FOREIGN KEY (tenant_id, office_id) REFERENCES offices(tenant_id, id),
            CHECK (ends_at > starts_at)
        )
    """)
    op.execute("""
        CREATE INDEX appointments_employee_schedule
        ON appointments (tenant_id, employee_id, starts_at) WHERE cancelled_at IS NULL
    """)
    enable_tenant_reads("appointments")
    op.execute("""
        CREATE TABLE onboarding_tasks (
            tenant_id uuid NOT NULL REFERENCES tenants(id),
            id uuid NOT NULL DEFAULT gen_random_uuid(),
            employee_id uuid NOT NULL,
            task_code text NOT NULL,
            label text NOT NULL,
            responsible_role text NOT NULL CHECK (
                responsible_role IN (
                    'EMPLOYEE', 'HR_OPERATIONS', 'LINE_MANAGER', 'IT_HELPDESK', 'SECURITY'
                )
            ),
            due_at timestamptz,
            completed_at timestamptz,
            completed_by uuid,
            created_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY (tenant_id, id),
            UNIQUE (tenant_id, employee_id, task_code),
            FOREIGN KEY (tenant_id, employee_id) REFERENCES employees(tenant_id, id),
            FOREIGN KEY (tenant_id, completed_by) REFERENCES employees(tenant_id, id),
            CHECK ((completed_at IS NULL) = (completed_by IS NULL))
        )
    """)
    enable_tenant_reads("onboarding_tasks")


def downgrade() -> None:
    op.drop_table("onboarding_tasks")
    op.drop_table("appointments")
