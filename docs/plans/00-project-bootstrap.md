# Bootstrap the project

[Plan index](README.md#foundation) · [Week 1](../specs/07-implementation-plan.md#week-1) · Estimated time · 6 hours · [Project structure](../specs/08-project-structure.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Goal** · Anyone who has just cloned the repository can start the portal, API, PostgreSQL and test mailbox with Docker Compose. The home page shows whether the system is ready and which service it is waiting for. If the database fails, users can retry without restarting the application.

This plan covers the first implementation steps. The files, checks and responses below describe the expected result. An's profile, business tables, sign-in, AI models and cloud infrastructure come later.

## Before you start

- [ ] Run `git status --short` to identify work in progress. Preserve `docs/`, Git history and the existing README content. Avoid initialization commands that overwrite the repository root.
- [ ] Run `git --version`, `docker version` and `docker compose version`. Use a Docker Compose version that supports `up --wait`. Check that local ports 3000, 8000 and 8025 are available. Change the host ports in `.env` if needed.
- [ ] Choose Node.js, Python and PostgreSQL versions. Record the working versions in the README. Suggested tools are npm for the portal, uv for Python and Mailpit for test email. Document decisions that need an explanation in `docs/adr/`.

## First session · 4 hours

### 1. Set up directories and configuration · 45 minutes

Initialize each application in its own directory. Preserve existing documentation directories.

```text
.
├── .github/workflows/ci.yml
├── apps/portal/
│   ├── src/app/layout.tsx
│   ├── src/app/page.tsx
│   ├── src/app/globals.css
│   ├── src/lib/api.ts
│   ├── package.json
│   ├── package-lock.json
│   ├── .dockerignore
│   └── Dockerfile
├── services/api/
│   ├── app/main.py
│   ├── app/core/config.py
│   ├── app/db/session.py
│   ├── app/health.py
│   ├── tests/test_health.py
│   ├── pyproject.toml
│   └── Dockerfile
├── tests/smoke/check.sh
├── scripts/check.sh
├── fixtures/README.md
├── docs/                         # Keep existing documentation
├── .dockerignore
├── .editorconfig
├── .env.example
├── .gitignore
├── .pre-commit-config.yaml
├── compose.yaml
├── Makefile
├── pyproject.toml
├── uv.lock
└── README.md
```

- [ ] Set formatting rules in `.editorconfig`. Configure pre-commit to check whitespace, YAML syntax and Python formatting. Verify that Git tracks documentation, templates and lockfiles and ignores `.DS_Store`.
- [ ] Update `.gitignore` to exclude `.env`, local variants, `node_modules/`, `.next/`, caches, `artifacts/` and generated test files. Keep `.env.example` by adding an exception after the ignore rule.
- [ ] Declare a uv workspace in the root `pyproject.toml` with `services/api` as its first member. Name the package `employee-api`. Install dependencies in the member project. Keep a single `uv.lock` at the root and `package-lock.json` in the portal.
- [ ] Create `.env.example` with local-only sample values. Separate browser settings from internal service settings. Read and validate API configuration in one place.

| Suggested setting | Used by | Value or instructions |
|---|---|---|
| `APP_ENV` | API | `local` for local development |
| `WEB_PORT`, `API_PORT`, `MAIL_UI_PORT` | Compose | 3000, 8000, 8025 |
| `API_INTERNAL_URL` | Next.js server | `http://api:8000` |
| `POSTGRES_DB`, `POSTGRES_USER` | PostgreSQL and API | `employee_service` and `app_local` |
| `POSTGRES_PASSWORD` | PostgreSQL and API | Set a local value in `.env`. Reject missing or empty values at startup. |
| `DB_HOST`, `DB_PORT` | API | `db` and 5432 |
| `SMTP_HOST`, `SMTP_PORT` | API | `mailpit` and 1025 |

### 2. Build the FastAPI service · 75 minutes

- [ ] Initialize FastAPI and add configuration support, a PostgreSQL driver, pytest and Python linting. Store settings in `app/core/config.py` and manage connections in `app/db/session.py`. Install from the lockfile in the Dockerfile and add a separate test stage. Configure the Python package so pytest can import `app` from the repository root. Listen on port 8000 inside the container.
- [ ] Implement the two endpoints below. Isolate the connection check so tests can simulate a failure. Set a short timeout, such as two seconds. Always release the connection after the check.
- [ ] Probe PostgreSQL with `SELECT 1` before business tables exist. Return a generic error on failure. Keep connection strings, passwords and raw exceptions out of browser responses.

| Request | Normal operation | PostgreSQL unavailable |
|---|---|---|
| `GET /health/live` · Is the API process running? | `200` with `{"status":"ok"}` | Still `200` if the API is running |
| `GET /health/ready` · Can the API serve data? | `200` with `{"status":"ready"}` | `503` with `{"status":"unavailable"}` |

This plan introduces these two health endpoints. Future employee operations use the `/api/v1` prefix defined in the [API specification](../specs/06-api-specification.md#conventions).

### 3. Build the Next.js home page · 60 minutes

- [ ] Enable TypeScript and create a Vietnamese page with `src/app/layout.tsx`, `src/app/globals.css` and `src/app/page.tsx`. Put the API client in `src/lib/api.ts`. Show the application name, connection status, last check time and a **Retry** button. Pair icons with text so users can identify each state without relying on color.
- [ ] Proxy same-origin requests from the portal's `/health/ready` endpoint to FastAPI using the server-side `API_INTERNAL_URL`. The browser calls a relative path. Keep internal hostnames and PostgreSQL settings out of client JavaScript.
- [ ] Disable status caching. Distinguish checking, ready, HTTP 503 and unreachable API states. Clear stale success messages on failure. Each retry must send a new request.

### 4. Connect services with Docker Compose · 60 minutes

Use separate image build contexts. This example shows the `build` settings in `compose.yaml`.

```yaml
services:
  api:
    build:
      context: .
      dockerfile: services/api/Dockerfile
  portal:
    build:
      context: ./apps/portal
      dockerfile: Dockerfile
```

- [ ] Use `/workspace` as the API container's working directory. Copy the root `pyproject.toml`, `uv.lock`, member configuration and API code into their corresponding relative locations. Use a test stage with pytest and `services/api/tests/` locally and in CI. Include only runtime dependencies in the release image.
- [ ] Place `.dockerignore` files at the root and in the portal. Exclude `.env`, `.git/`, `.venv/`, caches and large test datasets. Copy only required files into the image. Test a clean build without a host source mount.
- [ ] At the [indexing step](06-policy-indexing.md), add the worker and shared packages to the workspace. Update the lockfile and Dockerfile copy instructions. Verify each image can import its dependencies independently.

| Service | Setup | Check |
|---|---|---|
| `db` | Use a dedicated PostgreSQL data volume. Probe with `pg_isready`. | Test data survives a restart. |
| `api` | Wait for the database at startup. Read internal settings. | Check status over HTTP and reconnect after database recovery. |
| `portal` | Run Next.js on port 3000 and proxy requests to the API. | The page still loads and offers a retry during an API outage. |
| `mailpit` | Receive test mail on the Compose network. Expose the mailbox UI only on the local machine. | The test message appears at `http://localhost:8025`. |

- [ ] Use the correct service names in `compose.yaml`. Bind published ports to `127.0.0.1`. Keep PostgreSQL and SMTP ports inside the Compose network.
- [ ] Check portal liveness independently of PostgreSQL. Keep the portal running when testing API outages.
- [ ] Add timeouts to service health checks. Use probes available in each image. Verify the API address at build time and at runtime.

## First two hours of the next session

### 5. Verify a clean checkout · 75 minutes

Run these commands from the root after creating the files above. If `.env` is missing, copy the template once and set a local password. The example uses the default ports.

```sh
test -f .env || cp .env.example .env
# Set POSTGRES_PASSWORD in .env before continuing.
docker compose config --quiet
docker compose up --build --wait
docker compose ps
curl -fsS http://localhost:8000/health/live
curl -fsS http://localhost:8000/health/ready
curl -fsS http://localhost:3000/health/ready
```

- [ ] Write `services/api/tests/test_health.py` to cover both success responses, connection loss, timeouts and recovery. Run the same suite in the development image and CI.
- [ ] Write `tests/smoke/check.sh` to test the portal, direct and proxied API access and the mailbox. Use a test utility in the API container to send a synthetic message over internal SMTP. Use a sample address and keep mail inside the network. Return a failing exit code if any required step fails.
- [ ] Run the automated tests, then exercise the following scenarios in a test environment. Use isolated data to avoid disrupting other sessions.

```sh
docker compose exec -T api uv run --locked --package employee-api python -m pytest services/api/tests/test_health.py
sh tests/smoke/check.sh
```

| Scenario | Action | Expected result |
|---|---|---|
| Clean startup | Use a fresh Compose project name and available ports. | The environment starts without manual configuration inside containers. |
| Database outage | Run `docker compose stop db` and select **Retry**. | The API stays live, readiness returns 503 and the page reports a temporary outage. |
| Connection restored | Run `docker compose start db`, wait for database readiness and retry. | Normal status returns without rebuilding the API. |
| API outage | Stop only `api`, reload the page and restart `api`. | The page reports a connection failure. Retrying succeeds after recovery. |
| Persistence after shutdown | Insert a marker row in a dedicated test table. Run `docker compose down` and `docker compose up --wait` with the same project name. | Read the marker row again. Keep the data volume intact. |
| Missing configuration | Use a test configuration with no password. | The error identifies the missing variable without exposing secrets. |

### 6. Automate tests and prepare for handover · 45 minutes

- [ ] Create `scripts/check.sh` to validate Compose, run API tests, check types and build the portal using lockfiles. Have `make check` call the same script. Add `make up`, `make smoke` and `make down` for common operations.
- [ ] Create `.github/workflows/ci.yml` for pull requests and the main branch. Use temporary test settings, build a clean environment, run checks and smoke tests and always clean up the run. Once tests exist, change an expected status in a test copy and confirm the workflow fails. The [release testing plan](75-release-tests.md) extends this workflow.
- [ ] Document verified commands in the root README for building, testing, viewing logs, stopping and restarting with the same settings. Include portal, API and mailbox URLs and instructions for resolving port conflicts.
- [ ] Record troubleshooting steps in `docs/runbooks/local-development.md`. Document actual results and outstanding work in `docs/reports/project-bootstrap.md`. Keep secrets out of saved configuration output.
- [ ] Follow the README again in a clean environment. Check `git status --short`, lockfiles and sample configuration. Verify that Git ignores `.env` with `git check-ignore .env`.

**Proceed only after** the portal loads, direct and proxied API checks pass, test mail arrives, automated checks run, data survives shutdown and the connection recovers when PostgreSQL comes back online.

**Next** · Start [UI design](ui/01-ui-ux-design.md) and [employee profiles and welcome appointments](01-employee-data.md). Both tracks build on this setup. Complete the layout before connecting sign-in to live schedule data.
