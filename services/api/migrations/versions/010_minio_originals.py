"""Preserve legacy inline files and reference new private MinIO originals."""

from alembic import op

revision = "010_minio_originals"
down_revision = "009_documents"


def upgrade():
    op.execute("""
        ALTER TABLE document_files
          ALTER COLUMN content DROP NOT NULL,
          ADD COLUMN object_key text,
          ADD COLUMN original_name text,
          ADD COLUMN media_type text,
          ADD COLUMN byte_count integer,
          ADD CONSTRAINT document_file_location CHECK (
            (content IS NOT NULL AND object_key IS NULL AND original_name IS NULL
             AND media_type IS NULL AND byte_count IS NULL)
            OR
            (content IS NULL AND object_key IS NOT NULL
             AND object_key = 'originals/' || tenant_id::text || '/' || id::text
             AND original_name IS NOT NULL AND length(original_name) BETWEEN 1 AND 160
             AND media_type IS NOT NULL AND media_type = 'text/markdown'
             AND byte_count IS NOT NULL AND byte_count BETWEEN 1 AND 524288)
          )
    """)


def downgrade():
    # Fail before dropping references if any originals still live in MinIO.
    op.execute("ALTER TABLE document_files ALTER COLUMN content SET NOT NULL")
    op.execute("""
        ALTER TABLE document_files
          DROP CONSTRAINT document_file_location,
          DROP COLUMN object_key, DROP COLUMN original_name, DROP COLUMN media_type,
          DROP COLUMN byte_count
    """)
