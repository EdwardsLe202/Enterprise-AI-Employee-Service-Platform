"""Record invitation events in the same transaction as issuance."""

from alembic import op
from migrations.tenant_access import enable_tenant_reads

revision = "006_invitation_events"
down_revision = "005_invitation_login"


def upgrade():
    op.execute("""
        CREATE TABLE outbox_events (
            event_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            tenant_id uuid NOT NULL REFERENCES tenants(id),
            event_type text NOT NULL,
            aggregate_type text NOT NULL,
            aggregate_id uuid NOT NULL,
            aggregate_version bigint NOT NULL CHECK (aggregate_version > 0),
            schema_version integer NOT NULL CHECK (schema_version > 0),
            occurred_at timestamptz NOT NULL DEFAULT now(),
            correlation_id uuid NOT NULL,
            payload jsonb NOT NULL DEFAULT '{}'::jsonb,
            UNIQUE (tenant_id, aggregate_type, aggregate_id, aggregate_version)
        )
    """)
    enable_tenant_reads("outbox_events")
    op.execute("""
        CREATE POLICY tenant_insert ON outbox_events FOR INSERT TO employee_app
        WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid)
    """)
    op.execute("GRANT INSERT ON outbox_events TO employee_app")


def downgrade():
    op.drop_table("outbox_events")
