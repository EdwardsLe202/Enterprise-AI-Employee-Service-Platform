# Employee profiles and welcome appointments

**December 26, 2026** · [Plan 01](../plans/01-employee-data.md) · [Local setup](../../README.md#local-development) · [Sample data](../../fixtures/README.md)

## How the pieces fit together

Compose starts PostgreSQL, runs a one-time migration service, then starts the API.
The migration service uses the database owner. The API connects as `employee_app`,
which has read access to tenant-scoped rows. The API receives no database owner password.

| File or directory | Responsibility |
|---|---|
| `services/api/alembic.ini` and `migrations/env.py` | Locate revisions and run them against PostgreSQL using the migration service's connection settings. |
| `migrations/bootstrap.py` | Create the local API login on first use, verify its credentials and apply pending revisions. |
| `migrations/script.py.mako` | Provide the template for future revisions. |
| `migrations/tenant_access.py` | Enable PostgreSQL row-level security and limit each read to the company set for the transaction. |
| `migrations/versions/001_organization.py` | Create tenants, offices and departments. |
| `migrations/versions/002_employees.py` | Store employee profiles, department membership and manager history. The PostgreSQL `btree_gist` extension supports the constraint against overlapping assignments. |
| `migrations/versions/003_access.py` | Link accounts and role grants to employee profiles within a company. |
| `migrations/versions/004_onboarding.py` | Store appointments and tasks, validate durations and index active appointments. |
| `app/db/session.py` | Open a connection and set the company for one transaction. PostgreSQL clears the setting on commit or rollback. |
| `app/modules/employees/repository.py` | Read a profile and its office time zone using the company and profile IDs. |
| `app/modules/onboarding/schedule.py` | Read the actor's appointments for the local day and resolve the manager at each appointment's start. Exclude cancelled meetings. |
| `fixtures/employee_data.py` and `fixtures/show_schedule.py` | Create repeatable synthetic data and preview schedules in the terminal. |
| `tests/integration/` and `scripts/check.sh` | Create a disposable database, migrate, seed twice, exercise constraints and tenant isolation, then clean up. |

Paths starting with `app/` or `migrations/` are relative to `services/api/`.

## Local verification

| Command or test | Observed result |
|---|---|
| `make check` | Portal build, TypeScript checks, Ruff, 8 API tests and 12 PostgreSQL integration tests passed. The disposable project and its volume were removed. |
| `make up` and `docker compose ps -a` | Database, API, portal and Mailpit healthy. Migration service exited with code 0. |
| `docker compose run --rm -T migrate alembic current` | `004_onboarding (head)`. All nine business tables had row-level security enabled. |
| `make seed` twice, then `make schedule` | One meeting per new hire. An had one manager, Hà, and one 09:00–09:30 meeting. Bình had 10:00–10:30. David had 14:00–14:30 in company B. |
| `make smoke` | Portal, direct API, proxied readiness and Mailpit delivery passed. |
| Rollback rehearsal | In the isolated `hr-plan01-verify` project only, `alembic downgrade base` followed by `alembic upgrade head` restored the schema to `004_onboarding`. This tests schema recreation. It cannot recover dropped rows. |

Integration tests rejected self-management, cross-company manager and task links,
overlapping assignments, duplicate employee numbers within a company and invalid
appointment durations. Adjacent assignments were allowed. The API login saw no rows
without a tenant and could switch between companies on a reused connection without
carrying the previous context forward. An attempted appointment update was denied.

## Scope

The preview supplies trusted synthetic identities. Tenant policies restrict companies.
The schedule query selects one employee within that company. Plan 02 will derive both
IDs from a verified session and expose the personal schedule in the portal. User
sign-in, browser authorization and live HR writes remain outside this verification.
