#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
case "${1:-}" in
  library)
    python3 -m scripts.documents.library check
    folder=library ;;
  volume)
    python3 -m scripts.documents.prepare full
    folder=prepared ;;
  *) echo "Choose library or volume" >&2; exit 2 ;;
esac
project="policy-$1-$(date +%s)-$$"
policy_compose() {
  docker compose -p "$project" "$@"
}
trap 'policy_compose down --volumes --rmi local' EXIT
policy_compose create --build migrate
policy_compose up --wait --wait-timeout 90 db
policy_compose run --rm --no-deps -T -e APP_ENV=test -e PGHOST=db -e PGPORT=5432 \
  -e POLICY_DATASET="$1" -v "$PWD/artifacts/documents/$folder:/bundle:ro" migrate sh -ec '
    python -m migrations.bootstrap
    cd /workspace
    python -m pytest -qs tests/integration/document_import.py
  '
