.PHONY: up check smoke down migrate seed schedule invite test-login hr-login hr-sample test-hr manager-login test-manager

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

hr-sample:
	docker compose exec -T api python -m fixtures.invite sample

hr-login:
	docker compose exec -T api python -m fixtures.hr_login

test-login:
	$(MAKE) invite PERSON=binh
	$(MAKE) invite PERSON=an
	cd apps/portal && TEST_SECOND_PROFILE=1 npm run test:login

test-hr: hr-login
	cd apps/portal && npm run test:hr

MANAGER ?= ha
manager-login:
	docker compose exec -T api python -m fixtures.hr_login "$(MANAGER)"

test-manager:
	sh tests/security/manager.sh
