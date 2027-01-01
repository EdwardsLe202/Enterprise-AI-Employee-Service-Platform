#!/bin/sh
set -eu
cd "$(dirname "$0")/.."

docker compose config --quiet
# The portal build runs npm ci, typecheck and next build in the same image.
docker compose build api portal
docker compose run --rm --no-deps -T api sh -ec '
  ruff check services/api scripts/documents tests/documents
  ruff format --check services/api scripts/documents tests/documents
  python -m pytest services/api/tests tests/documents
'

# Keep migration and fixture tests off the developer's database, even with a live stack.
project="employee-check-$(date +%s)-$$"
check_compose() {
  docker compose -p "$project" "$@"
}
trap 'check_compose --profile maintenance down --volumes --rmi local' EXIT
# Track the built image as a service so down --rmi local can remove its temporary tag.
check_compose create --build migrate minio minio-init check-originals
check_compose up --wait --wait-timeout 120 db minio
check_compose run --rm --no-deps -T minio-init
check_compose run --rm --no-deps -T -e APP_ENV=test -e PGHOST=db -e PGPORT=5432 migrate sh -ec '
  python -m migrations.bootstrap
  cd /workspace
  ruff check fixtures tests/integration
  ruff format --check fixtures tests/integration
  python -m pytest tests/integration
'
# Verify the stored bytes after replacing the storage container, keeping its volume.
check_compose up --wait --force-recreate --no-deps minio
check_compose run --rm --no-deps -T minio-init
check_compose run --rm --no-deps -T check-originals
