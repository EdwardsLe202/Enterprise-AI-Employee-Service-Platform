# enterprise-hr-ai-platform

An enterprise-grade Vietnamese HR AI platform integrating real-time data engineering, MLOps, agentic RAG, LLMOps, and intelligent onboarding optimization.

[Project brief](docs/specs/01-project-brief.md) · [Implementation plans](docs/plans/README.md) · [Project structure](docs/specs/08-project-structure.md) · [UI plans](docs/plans/README.md#ui)

Before starting a plan or feature, read the [branching, review and merge guidelines](CONTRIBUTING.md).

## Local development

Install Git, Docker with Compose support for `up --wait`, Make, curl and a POSIX shell.
Start Docker and run the commands below from the repository root. The images were tested
with Node.js 24.24.0, Python 3.12.16, PostgreSQL 16.16 and Mailpit 1.29.7 on Docker
29.6.1 and Compose 5.3.0. The Make targets run Node.js and Python inside containers.

### First run

Create the configuration file once.

```sh
test -f .env || cp .env.example .env
```

Set two different passwords in `.env`. Run `openssl rand -hex 24` separately for each.
`POSTGRES_PASSWORD` belongs to the database owner and `APP_DB_PASSWORD` to the restricted
API login. If upgrading from plan 00, keep the existing owner password and add only
`APP_DB_PASSWORD`. Reuse both values with the same volume.

Start the services and run the smoke test. The one-time `migrate` service prepares the
API login and applies pending migrations before the API starts. `Exited (0)` means it succeeded.

```sh
docker compose config --quiet
make up
docker compose ps
make smoke
```

The portal displays messages and controls in Vietnamese. This guide describes them in English.

| Default URL | Expected result |
|---|---|
| [Employee portal](http://localhost:3000) | Connection status, last check time and a **Retry** button |
| [API liveness](http://localhost:8000/health/live) | `{"status":"ok"}` while the process is running |
| [API readiness](http://localhost:8000/health/ready) · [Through the portal](http://localhost:3000/health/ready) | `{"status":"ready"}` after a successful PostgreSQL query |
| [Mailpit inbox](http://localhost:8025) | A message with a subject starting with `bootstrap-` after each smoke test |

For port conflicts, change `WEB_PORT`, `API_PORT` or `MAIL_UI_PORT` in `.env` and rerun
`make up`. Internal addresses stay the same. The smoke test discovers published ports
automatically. PostgreSQL and SMTP are accessible only within the Compose network.

### Preview employee schedules

With the local stack running, load the [synthetic profiles](fixtures/README.md) and read
the appointments for January 4, 2027 through the API's database login.

```sh
make seed
make schedule
```

Expect An at 09:00, Bình at 10:00 and David at 14:00. An and David share an employee
number across two companies. Repeating `make seed` keeps existing rows. `make migrate`
applies pending migrations without loading fixtures. See the [plan 01 report](docs/reports/employee-data.md)
for the schema, access checks and verification results.

### Check and restart

```sh
make check
docker compose logs --tail=50 api portal db mailpit
make down
docker compose up --wait
make smoke
```

`make check` builds images using both lockfiles, checks TypeScript types, builds Next.js
and runs Ruff and pytest. The integration suite uses a disposable PostgreSQL project
and removes its test volume after the run. `make down` preserves the local PostgreSQL volume. After code changes,
run `make up` to rebuild images. Removing the Mailpit container resets the test mailbox.

With uv and Git installed locally, run `uvx pre-commit run --all-files` to check all files.
Use `uvx pre-commit install` to run hooks on commit.

[Troubleshooting](docs/runbooks/local-development.md) · [Technical decisions](docs/adr/0001-local-bootstrap.md) · [Test results](docs/reports/project-bootstrap.md)
