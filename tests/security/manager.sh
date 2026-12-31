#!/bin/sh
# Transfers An and completes a task, so use fresh local fixtures for every run.
set -eu
cd "$(dirname "$0")/../.."
export COMPOSE_PROJECT_NAME="manager-check-$(date +%s)-$$"
export DB_HOST=db DB_PORT=5432 API_INTERNAL_URL=http://api:8000
export SMTP_HOST=mailpit SMTP_PORT=1025 APP_ENV=local
export WEB_PORT="${MANAGER_WEB_PORT:-13841}" API_PORT="${MANAGER_API_PORT:-13842}" MAIL_UI_PORT="${MANAGER_MAIL_PORT:-13843}"
export PORTAL_URL="http://localhost:$WEB_PORT" MAILPIT_URL="http://127.0.0.1:$MAIL_UI_PORT"
trap 'docker compose down --volumes --rmi local' EXIT
make up
make seed
make hr-login
make manager-login MANAGER=ha
make manager-login MANAGER=mai
(cd apps/portal && npm run test:manager)
