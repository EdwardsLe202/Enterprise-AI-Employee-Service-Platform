#!/bin/sh
set -eu
cd "$(dirname "$0")/.."

docker compose config --quiet
# The portal build runs npm ci, typecheck and next build in the same image.
docker compose build api portal
docker compose run --rm --no-deps -T api sh -ec '
  ruff check services/api
  ruff format --check services/api
  python -m pytest services/api/tests
'
