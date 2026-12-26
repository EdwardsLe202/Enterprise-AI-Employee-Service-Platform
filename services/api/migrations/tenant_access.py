"""Shared policy for plan 01 tables. Only migration constants supply identifiers."""

from alembic import op


def enable_tenant_reads(table: str, column: str = "tenant_id") -> None:
    op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
    op.execute(f"""
        CREATE POLICY tenant_read ON {table} FOR SELECT TO employee_app
        USING ({column} = NULLIF(current_setting('app.tenant_id', true), '')::uuid)
    """)
    op.execute(f"GRANT SELECT ON {table} TO employee_app")
