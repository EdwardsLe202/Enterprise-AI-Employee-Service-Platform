"""Link accounts and scoped role grants to employee profiles."""

from alembic import op
from migrations.tenant_access import enable_tenant_reads

revision = "003_access"
down_revision = "002_employees"


def upgrade() -> None:
    op.execute("""
        CREATE TABLE accounts (
            tenant_id uuid NOT NULL REFERENCES tenants(id),
            id uuid NOT NULL DEFAULT gen_random_uuid(),
            employee_id uuid NOT NULL,
            issuer text NOT NULL,
            subject text NOT NULL,
            activated_at timestamptz NOT NULL,
            disabled_at timestamptz,
            created_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY (tenant_id, id),
            FOREIGN KEY (tenant_id, employee_id) REFERENCES employees(tenant_id, id),
            UNIQUE (tenant_id, employee_id),
            UNIQUE (tenant_id, issuer, subject),
            UNIQUE (tenant_id, id, employee_id),
            CHECK (disabled_at IS NULL OR disabled_at >= activated_at)
        )
    """)
    enable_tenant_reads("accounts")
    op.execute("""
        CREATE TABLE role_grants (
            tenant_id uuid NOT NULL REFERENCES tenants(id),
            id uuid NOT NULL DEFAULT gen_random_uuid(),
            employee_id uuid NOT NULL,
            role_code text NOT NULL CHECK (
                role_code IN ('EMPLOYEE', 'HR_OPERATIONS', 'LINE_MANAGER', 'IT_HELPDESK', 'SECURITY')
            ),
            office_id uuid,
            granted_at timestamptz NOT NULL,
            revoked_at timestamptz,
            created_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY (tenant_id, id),
            FOREIGN KEY (tenant_id, employee_id) REFERENCES employees(tenant_id, id),
            FOREIGN KEY (tenant_id, office_id) REFERENCES offices(tenant_id, id),
            CHECK (revoked_at IS NULL OR revoked_at >= granted_at)
        )
    """)
    op.execute("""
        CREATE UNIQUE INDEX role_grants_active_scope
        ON role_grants (tenant_id, employee_id, role_code, office_id)
        NULLS NOT DISTINCT WHERE revoked_at IS NULL
    """)
    enable_tenant_reads("role_grants")


def downgrade() -> None:
    op.drop_table("role_grants")
    op.drop_table("accounts")
