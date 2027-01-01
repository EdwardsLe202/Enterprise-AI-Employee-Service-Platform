#!/bin/sh
# Run browser writes and the extra HCM grant only on a disposable local stack.
set -eu
cd "$(dirname "$0")/.."
python3 -m scripts.documents.library check
project="policy-portal-$(date +%s)-$$"
export WEB_PORT=13544 API_PORT=18054 MAIL_UI_PORT=18055
export APP_ENV=local DB_HOST=db DB_PORT=5432 SMTP_HOST=mailpit SMTP_PORT=1025
export API_INTERNAL_URL=http://api:8000
export PORTAL_URL=http://localhost:$WEB_PORT MAILPIT_URL=http://127.0.0.1:$MAIL_UI_PORT
policy_compose() {
  docker compose -p "$project" "$@"
}
POLICY_ROWS=$(mktemp)
export POLICY_ROWS
trap 'rm -f "$POLICY_ROWS"; policy_compose down --volumes --rmi local' EXIT
policy_compose up --build --wait --wait-timeout 240 api mailpit portal
policy_compose run --rm --no-deps -T -w /workspace -v "$PWD/artifacts/documents/library:/bundle:ro" migrate python - > "$POLICY_ROWS" <<'PY'
import json
from pathlib import Path
import psycopg
from fixtures.employee_data import fixture_id, insert, seed
from scripts.documents.import_rows import rows

with psycopg.connect() as db:
    seed(db)
    insert(db, "role_grants", "portal/HR01", tenant_id=fixture_id("A"),
           employee_id=fixture_id("HR01"), role_code="HR_OPERATIONS",
           office_id=fixture_id("A/HCM"), granted_at="2026-01-01")
    offices = dict(db.execute("SELECT code,id FROM offices WHERE tenant_id=%s", (fixture_id("A"),)))
    print(json.dumps(list(rows(Path("/bundle"), offices))))
PY
policy_compose exec -T api python -m fixtures.hr_login
policy_compose exec -T api python -m fixtures.invite an
(cd apps/portal && npm run test:documents)
