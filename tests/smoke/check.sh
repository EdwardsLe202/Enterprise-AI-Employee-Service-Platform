#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."

web=$(docker compose port portal 3000)
api=$(docker compose port api 8000)
mail=$(docker compose port mailpit 8025)

check_http() {
  echo "GET $1"
  body=$(curl -fsS --max-time 8 "$1")
  if [ "${3:-}" = exact ]; then
    [ "$body" = "$2" ] || { echo "Unexpected response from $1" >&2; exit 1; }
    return
  fi
  case "$body" in
    *"$2"*) ;;
    *) echo "Unexpected response from $1" >&2; exit 1 ;;
  esac
}

check_http "http://$web/" "Cổng nhân viên"
check_http "http://$api/health/live" '{"status":"ok"}' exact
check_http "http://$api/health/ready" '{"status":"ready"}' exact
check_http "http://$web/health/ready" '{"status":"ready"}' exact
check_http "http://$mail/" "Mailpit"

docker compose exec -T api python - <<'PY'
import json
import smtplib
import time
import uuid
from email.message import EmailMessage
from urllib.request import urlopen

from app.core.config import load_settings

settings = load_settings()
import socket
from urllib.error import HTTPError

try:
    urlopen(settings.s3_endpoint + "/" + settings.storage_bucket + "/", timeout=3)
except HTTPError as error:
    if error.code != 403:
        raise
else:
    raise SystemExit("Public bucket listing should be denied")
with socket.create_connection(("clamav", 3310), timeout=3) as scanner:
    scanner.sendall(b"zPING\x00")
    assert scanner.recv(16).strip(b"\x00") == b"PONG"
print("SeaweedFS rejects anonymous listing and ClamAV responds")
if (settings.smtp_host, settings.smtp_port) != ("mailpit", 1025):
    raise SystemExit("Smoke mail requires the internal Mailpit service")

message = EmailMessage()
message["From"] = "portal@example.test"
message["To"] = "employee@example.test"
message["Subject"] = f"bootstrap-{uuid.uuid4().hex}"
message.set_content("Thư thử từ Cổng nhân viên.")
with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=5) as smtp:
    smtp.send_message(message)

for _ in range(10):
    with urlopen("http://mailpit:8025/api/v1/messages", timeout=3) as response:
        messages = json.load(response)["messages"]
    if any(item["Subject"] == message["Subject"] for item in messages):
        print("Mailpit received", message["Subject"])
        break
    time.sleep(0.3)
else:
    raise SystemExit("Message missing from Mailpit")
PY
