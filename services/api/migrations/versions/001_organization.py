"""Create companies and their office and department directories."""

from alembic import op
from migrations.tenant_access import enable_tenant_reads

revision = "001_organization"
down_revision = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE tenants (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            code text NOT NULL UNIQUE,
            name text NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now()
        )
    """)
    enable_tenant_reads("tenants", "id")
    op.execute("""
        CREATE TABLE offices (
            tenant_id uuid NOT NULL REFERENCES tenants(id),
            id uuid NOT NULL DEFAULT gen_random_uuid(),
            code text NOT NULL,
            name text NOT NULL,
            timezone text NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY (tenant_id, id),
            UNIQUE (tenant_id, code)
        )
    """)
    enable_tenant_reads("offices")
    op.execute("""
        CREATE TABLE departments (
            tenant_id uuid NOT NULL REFERENCES tenants(id),
            id uuid NOT NULL DEFAULT gen_random_uuid(),
            code text NOT NULL,
            name text NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY (tenant_id, id),
            UNIQUE (tenant_id, code)
        )
    """)
    enable_tenant_reads("departments")


def downgrade() -> None:
    op.drop_table("departments")
    op.drop_table("offices")
    op.drop_table("tenants")
