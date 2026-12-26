.PHONY: up check smoke down migrate seed schedule invite

up:
	docker compose up --build --wait --wait-timeout 120

migrate:
	docker compose run --build --rm -T migrate

seed: migrate
	docker compose run --rm -T migrate python /workspace/fixtures/employee_data.py

schedule:
	docker compose exec -T api python fixtures/show_schedule.py

check:
	sh scripts/check.sh

smoke:
	sh tests/smoke/check.sh

down:
	docker compose down

PERSON ?= an
invite:
	docker compose exec -T api python -m fixtures.invite "$(PERSON)"
