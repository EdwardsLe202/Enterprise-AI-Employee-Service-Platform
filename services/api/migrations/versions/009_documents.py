"""Tenant-scoped private policy originals, revision history and durable indexing requests."""

from alembic import op
from migrations.tenant_access import enable_tenant_reads

revision = "009_documents"
down_revision = "008_manager_tasks"

TABLES = {
    "documents": """
        code text NOT NULL, title text NOT NULL, version bigint NOT NULL DEFAULT 1 CHECK(version>0),
        created_by uuid NOT NULL,
        FOREIGN KEY (tenant_id,created_by) REFERENCES employees(tenant_id,id),
        UNIQUE (tenant_id,code)
    """,
    "document_files": """
        content bytea NOT NULL CHECK (octet_length(content) BETWEEN 1 AND 524288)
    """,
    "document_versions": """
        document_id uuid NOT NULL, revision integer NOT NULL CHECK(revision>0),
        file_key uuid NOT NULL, content_digest text NOT NULL,
        status text NOT NULL DEFAULT 'DRAFT' CHECK(status IN ('DRAFT','APPROVED','REVOKED')),
        valid_from_date date NOT NULL, valid_to_date date,
        evidence jsonb NOT NULL, created_by uuid NOT NULL,
        approved_by uuid, approved_at timestamptz, revoked_by uuid, revoked_at timestamptz,
        replaced_by uuid,
        CHECK(valid_to_date IS NULL OR valid_to_date>valid_from_date),
        CHECK((approved_by IS NULL)=(approved_at IS NULL) AND (approved_at IS NULL)=(status='DRAFT')),
        CHECK((revoked_by IS NULL)=(revoked_at IS NULL) AND (revoked_at IS NOT NULL)=(status='REVOKED')),
        CHECK(replaced_by IS NULL OR (status='REVOKED' AND replaced_by<>id)),
        UNIQUE(tenant_id,document_id,revision), UNIQUE(tenant_id,document_id,id),
        FOREIGN KEY (tenant_id,document_id) REFERENCES documents(tenant_id,id),
        FOREIGN KEY (tenant_id,file_key) REFERENCES document_files(tenant_id,id),
        FOREIGN KEY (tenant_id,document_id,replaced_by) REFERENCES document_versions(tenant_id,document_id,id),
        FOREIGN KEY (tenant_id,created_by) REFERENCES employees(tenant_id,id),
        FOREIGN KEY (tenant_id,approved_by) REFERENCES employees(tenant_id,id),
        FOREIGN KEY (tenant_id,revoked_by) REFERENCES employees(tenant_id,id)
    """,
    "document_audiences": """
        document_version_id uuid NOT NULL, office_id uuid NOT NULL,
        audience_code text NOT NULL CHECK(audience_code IN ('EMPLOYEE','INVITEE')),
        UNIQUE(tenant_id,document_version_id,office_id,audience_code),
        FOREIGN KEY (tenant_id,office_id) REFERENCES offices(tenant_id,id)
    """,
    "document_sections": """
        document_version_id uuid NOT NULL, section_code text NOT NULL, heading text NOT NULL,
        source_locator text NOT NULL, body text NOT NULL, index_status text NOT NULL DEFAULT 'PENDING',
        UNIQUE(tenant_id,document_version_id,section_code)
    """,
    "document_faqs": """
        document_version_id uuid NOT NULL, clause text NOT NULL, question text NOT NULL, answer text NOT NULL,
        UNIQUE(tenant_id,document_version_id,clause)
    """,
    "document_jobs": """
        document_version_id uuid NOT NULL, action text NOT NULL CHECK(action IN ('INDEX','REMOVE')),
        status text NOT NULL DEFAULT 'PENDING' CHECK(status IN ('PENDING','PROCESSING','DONE','FAILED')),
        attempts integer NOT NULL DEFAULT 0,
        UNIQUE(tenant_id,document_version_id,action)
    """,
    "document_imports": "results jsonb NOT NULL",
}
EDIT = {
    "documents": "version",
    "document_versions": "status,valid_from_date,valid_to_date,approved_by,approved_at,revoked_by,revoked_at,replaced_by",
}
HR = """tenant_id=NULLIF(current_setting('app.tenant_id',true),'')::uuid AND EXISTS (
    SELECT FROM role_grants g WHERE g.tenant_id=NULLIF(current_setting('app.tenant_id',true),'')::uuid
    AND g.employee_id=NULLIF(current_setting('app.hr_actor',true),'')::uuid
    AND g.role_code='HR_OPERATIONS' AND g.granted_at<=statement_timestamp() AND g.revoked_at IS NULL
    {office})"""


def upgrade():
    for table, fields in TABLES.items():
        fk = (
            ", FOREIGN KEY (tenant_id,document_version_id) REFERENCES document_versions(tenant_id,id)"
            if "document_version_id" in fields
            else ""
        )
        op.execute(f"""CREATE TABLE {table} (
            tenant_id uuid NOT NULL REFERENCES tenants(id), id uuid NOT NULL DEFAULT gen_random_uuid(),
            created_at timestamptz NOT NULL DEFAULT now(), PRIMARY KEY(tenant_id,id), {fields} {fk})""")
        enable_tenant_reads(table)
        if table == "document_sections":
            continue
        where = HR.format(
            office="AND (g.office_id IS NULL OR g.office_id=document_audiences.office_id)"
            if table == "document_audiences"
            else ""
        )
        op.execute(
            f"CREATE POLICY hr_insert ON {table} FOR INSERT TO employee_app WITH CHECK ({where})"
        )
        op.execute(f"GRANT INSERT ON {table} TO employee_app")
        if table in EDIT:
            op.execute(
                f"CREATE POLICY hr_edit ON {table} FOR UPDATE TO employee_app USING ({where}) WITH CHECK ({where})"
            )
            op.execute(f"GRANT UPDATE ({EDIT[table]}) ON {table} TO employee_app")
        if table == "document_audiences":
            op.execute(
                f"CREATE POLICY hr_remove ON {table} FOR DELETE TO employee_app USING ({where})"
            )
            op.execute(f"GRANT DELETE ON {table} TO employee_app")
    op.execute(
        "CREATE INDEX document_access ON document_audiences(tenant_id,office_id,audience_code,document_version_id)"
    )
    op.execute(
        "CREATE INDEX pending_documents ON document_jobs(created_at,id) WHERE status='PENDING'"
    )


def downgrade():
    for table in reversed(TABLES):
        op.drop_table(table)
