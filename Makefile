.PHONY: up check smoke down

up:
	docker compose up --build --wait --wait-timeout 120

check:
	sh scripts/check.sh

smoke:
	sh tests/smoke/check.sh

down:
	docker compose down
