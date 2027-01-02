"""Allow private PDF and Word drafts, keeping extraction distinct from publication."""

from alembic import op

revision = "011_binary_originals"
down_revision = "010_minio_originals"

LOCATION = """
    ALTER TABLE document_files DROP CONSTRAINT document_file_location,
      ADD CONSTRAINT document_file_location CHECK (
        (content IS NOT NULL AND object_key IS NULL AND original_name IS NULL
         AND media_type IS NULL AND byte_count IS NULL)
        OR
        (content IS NULL AND object_key IS NOT NULL
         AND object_key = 'originals/' || tenant_id::text || '/' || id::text
         AND original_name IS NOT NULL AND length(original_name) BETWEEN 1 AND 160
         AND media_type IS NOT NULL AND byte_count IS NOT NULL AND (
           (media_type='text/markdown' AND byte_count BETWEEN 1 AND 524288)
           {binary}
         ))
      )
"""


def upgrade():
    op.execute(
        LOCATION.format(
            binary="""
        OR (media_type IN ('application/pdf',
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document')
            AND byte_count BETWEEN 1 AND 10485760)
    """
        )
    )
    op.execute("""
        ALTER TABLE document_versions
          ADD COLUMN extraction_status text NOT NULL DEFAULT 'NOT_REQUIRED',
          ADD CONSTRAINT extraction_gate CHECK (
            extraction_status='NOT_REQUIRED' OR (extraction_status='UPLOADED' AND status='DRAFT')
          )
    """)


def downgrade():
    # Reject downgrade while the database references binary objects.
    op.execute(LOCATION.format(binary=""))
    op.execute("ALTER TABLE document_versions DROP COLUMN extraction_status")
