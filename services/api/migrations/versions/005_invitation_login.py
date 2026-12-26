"""Store authentication verifiers, tenant-scoped operations and audit events."""

from alembic import op
from migrations.tenant_access import enable_tenant_reads

revision = "005_invitation_login"
down_revision = "004_onboarding"


def protect(table: str, update: str | None = None) -> None:
    enable_tenant_reads(table)
    scope = "tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid"
    op.execute(
        f"CREATE POLICY tenant_insert ON {table} FOR INSERT TO employee_app WITH CHECK ({scope})"
    )
    op.execute(f"GRANT INSERT ON {table} TO employee_app")
    if update:
        op.execute(
            f"CREATE POLICY tenant_update ON {table} FOR UPDATE TO employee_app USING ({scope}) WITH CHECK ({scope})"
        )
        op.execute(f"GRANT UPDATE ({update}) ON {table} TO employee_app")


def upgrade() -> None:
    op.execute("""
        CREATE TABLE invitations (
            tenant_id uuid NOT NULL REFERENCES tenants(id),
            id uuid NOT NULL DEFAULT gen_random_uuid(),
            employee_id uuid NOT NULL,
            code uuid NOT NULL DEFAULT gen_random_uuid(),
            recipient text NOT NULL,
            token_digest bytea NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now(),
            expires_at timestamptz NOT NULL,
            revoked_at timestamptz,
            PRIMARY KEY (tenant_id, id),
            UNIQUE (tenant_id, id, employee_id),
            UNIQUE (tenant_id, code),
            UNIQUE (tenant_id, token_digest),
            FOREIGN KEY (tenant_id, employee_id) REFERENCES employees(tenant_id, id)
        )
    """)
    op.execute("""
        CREATE UNIQUE INDEX one_open_invitation ON invitations (tenant_id, employee_id)
        WHERE revoked_at IS NULL
    """)
    protect("invitations", "revoked_at")
    op.execute("""
        CREATE TABLE otp_challenges (
            tenant_id uuid NOT NULL,
            id uuid NOT NULL,
            invitation_id uuid NOT NULL,
            verifier bytea NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now(),
            expires_at timestamptz NOT NULL,
            consumed_at timestamptz,
            failed_count integer NOT NULL DEFAULT 0 CHECK (failed_count >= 0),
            PRIMARY KEY (tenant_id, id),
            FOREIGN KEY (tenant_id, invitation_id) REFERENCES invitations(tenant_id, id)
        )
    """)
    op.execute(
        "CREATE INDEX challenge_delivery ON otp_challenges (tenant_id, invitation_id, created_at)"
    )
    protect("otp_challenges", "failed_count, consumed_at")
    op.execute("""
        CREATE TABLE sessions (
            tenant_id uuid NOT NULL,
            id uuid NOT NULL DEFAULT gen_random_uuid(),
            employee_id uuid NOT NULL,
            invitation_id uuid,
            account_id uuid,
            token_digest bytea NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now(),
            expires_at timestamptz NOT NULL,
            revoked_at timestamptz,
            PRIMARY KEY (tenant_id, id),
            UNIQUE (tenant_id, token_digest),
            CHECK (num_nonnulls(invitation_id, account_id) = 1),
            FOREIGN KEY (tenant_id, invitation_id, employee_id)
                REFERENCES invitations(tenant_id, id, employee_id),
            FOREIGN KEY (tenant_id, account_id, employee_id)
                REFERENCES accounts(tenant_id, id, employee_id)
        )
    """)
    protect("sessions", "revoked_at")
    op.execute("""
        CREATE TABLE operations (
            tenant_id uuid NOT NULL,
            id uuid NOT NULL DEFAULT gen_random_uuid(),
            actor_id uuid NOT NULL,
            action text NOT NULL,
            client_key uuid NOT NULL,
            request_digest bytea NOT NULL,
            result_code text,
            result_ref uuid,
            created_at timestamptz NOT NULL DEFAULT now(),
            completed_at timestamptz,
            PRIMARY KEY (tenant_id, id),
            FOREIGN KEY (tenant_id, actor_id) REFERENCES employees(tenant_id, id),
            UNIQUE (tenant_id, actor_id, action, client_key)
        )
    """)
    protect("operations", "result_code, result_ref, completed_at")
    op.execute("""
        CREATE TABLE audit_log (
            tenant_id uuid NOT NULL REFERENCES tenants(id),
            id uuid NOT NULL DEFAULT gen_random_uuid(),
            actor_id uuid,
            actor_kind text NOT NULL,
            operation_id uuid,
            action text NOT NULL,
            object_type text NOT NULL,
            object_id uuid NOT NULL,
            object_version bigint,
            decision text NOT NULL CHECK (decision IN ('ALLOW', 'DENY')),
            reason_code text,
            correlation_id uuid NOT NULL,
            occurred_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY (tenant_id, id),
            FOREIGN KEY (tenant_id, actor_id) REFERENCES employees(tenant_id, id),
            FOREIGN KEY (tenant_id, operation_id) REFERENCES operations(tenant_id, id)
        )
    """)
    protect("audit_log")


def downgrade() -> None:
    for table in ("audit_log", "operations", "sessions", "otp_challenges", "invitations"):
        op.drop_table(table)
