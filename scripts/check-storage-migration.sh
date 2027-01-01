#!/bin/sh
# Seed the old bucket through the API, copy twice, then read through both providers.
set -eu
cd "$(dirname "$0")/.."
project="storage-migration-$(date +%s)-$$"
MINIO_ROOT_PASSWORD=$(openssl rand -hex 32)
MINIO_SECRET_KEY=$(openssl rand -hex 32)
export MINIO_ROOT_PASSWORD MINIO_SECRET_KEY
migration_compose() {
  docker compose -p "$project" -f compose.yaml -f compose.legacy.yaml "$@"
}
trap 'migration_compose --profile maintenance down --volumes --rmi local' EXIT
migration_compose create --build migrate minio minio-init storage-init check-originals
migration_compose up --build --wait --wait-timeout 240 db minio seaweedfs clamav
migration_compose run --rm --no-deps -T minio-init
migration_compose run --rm --no-deps -T storage-init
migration_compose run --rm --no-deps -T -e PGHOST=db -e PGPORT=5432 migrate
verify_source() {
  migration_compose run --rm --no-deps -T -w /workspace -e APP_ENV=test -e PGHOST=db -e PGPORT=5432 \
    -e S3_ENDPOINT=http://minio:9000 -e MINIO_SECRET_KEY migrate sh -ec '
      export S3_SECRET_KEY="$MINIO_SECRET_KEY"
      python -m pytest -q tests/integration/storage_migration.py
    '
}
verify_source
migration_compose run --rm --no-deps -T check-originals --copy-from-minio
migration_compose run --rm --no-deps -T check-originals --copy-from-minio
migration_compose run --rm --no-deps -T -w /workspace -e APP_ENV=test -e PGHOST=db -e PGPORT=5432 \
  migrate python -m pytest -q tests/integration/storage_migration.py
verify_source
echo "Verified originals on the new store and the untouched rollback source."
