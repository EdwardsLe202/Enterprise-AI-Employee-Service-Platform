#!/bin/sh
set -eu

# Only the bootstrap container needs both credentials. Keep mc's config in tmpfs.
export MC_CONFIG_DIR=/tmp/mc
mc alias set local http://minio:9000 "$MINIO_ROOT_USER" "$MINIO_ROOT_PASSWORD"
mc mb --ignore-existing local/policy-originals
mc anonymous set none local/policy-originals
mc admin user add local "$MINIO_ACCESS_KEY" "$MINIO_SECRET_KEY"
mc admin policy create local policy-originals /bootstrap/policy.json
mc admin policy attach local policy-originals --user "$MINIO_ACCESS_KEY"
