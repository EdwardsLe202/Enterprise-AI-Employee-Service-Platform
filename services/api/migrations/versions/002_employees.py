"""Keep employee identities and effective-dated department and manager history."""

from alembic import op
from migrations.tenant_access import enable_tenant_reads

revision = "002_employees"
down_revision = "001_organization"


def upgrade() -> None:
    # Provides GiST equality for UUIDs alongside the assignment time range.
    op.execute("CREATE EXTENSION IF NOT EXISTS btree_gist")
    op.execute("""
        CREATE TABLE employees (
            tenant_id uuid NOT NULL REFERENCES tenants(id),
            id uuid NOT NULL DEFAULT gen_random_uuid(),
            employee_no text NOT NULL,
            display_name text NOT NULL,
            office_id uuid NOT NULL,
            lifecycle text NOT NULL CHECK (
                lifecycle IN ('PRE_HIRE', 'ONBOARDING', 'ACTIVE', 'OFFBOARDING', 'INACTIVE')
            ),
            start_date date NOT NULL,
            version bigint NOT NULL DEFAULT 1 CHECK (version > 0),
            created_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY (tenant_id, id),
            UNIQUE (tenant_id, employee_no),
            FOREIGN KEY (tenant_id, office_id) REFERENCES offices(tenant_id, id)
        )
    """)
    enable_tenant_reads("employees")
    op.execute("""
        CREATE TABLE assignments (
            tenant_id uuid NOT NULL REFERENCES tenants(id),
            id uuid NOT NULL DEFAULT gen_random_uuid(),
            employee_id uuid NOT NULL,
            department_id uuid NOT NULL,
            manager_id uuid,
            valid_from_at timestamptz NOT NULL,
            valid_to_at timestamptz,
            recorded_at timestamptz NOT NULL DEFAULT now(),
            created_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY (tenant_id, id),
            FOREIGN KEY (tenant_id, employee_id) REFERENCES employees(tenant_id, id),
            FOREIGN KEY (tenant_id, manager_id) REFERENCES employees(tenant_id, id),
            FOREIGN KEY (tenant_id, department_id) REFERENCES departments(tenant_id, id),
            CHECK (employee_id <> manager_id),
            CHECK (valid_to_at IS NULL OR valid_to_at > valid_from_at),
            EXCLUDE USING gist (
                tenant_id WITH =, employee_id WITH =,
                tstzrange(valid_from_at, valid_to_at, '[)') WITH &&
            )
        )
    """)
    op.execute("""
        CREATE INDEX assignments_manager_history
        ON assignments (tenant_id, manager_id, valid_from_at, valid_to_at)
    """)
    enable_tenant_reads("assignments")


def downgrade() -> None:
    op.drop_table("assignments")
    op.drop_table("employees")
    # btree_gist may also support unrelated tables in this database.
