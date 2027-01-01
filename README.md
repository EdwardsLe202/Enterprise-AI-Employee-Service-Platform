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

Set `AUTH_SECRET` to a separate random value from `openssl rand -hex 32`. For an
existing checkout that predates plan 02, append the missing setting once without
printing it. Replacing this key invalidates all existing invitations and sessions.

```sh
grep -q '^AUTH_SECRET=' .env || printf '\nAUTH_SECRET=%s\n' "$(openssl rand -hex 32)" >> .env
```

Set `S3_ADMIN_SECRET` and `S3_SECRET_KEY` separately with `openssl rand -hex 32`.
Keep both private. Compose connects the API to `http://seaweedfs:8333` using the
restricted account. Only bootstrap, maintenance and SeaweedFS receive the admin secret.
If you already have MinIO originals, follow the [migration procedure](docs/adr/0007-seaweedfs-originals.md#transition)
before starting the new API. Keep the old volume and credentials for rollback.

The one-time `migrate` and `storage-init` services prepare PostgreSQL and the private
bucket before the API starts. `Exited (0)` means they succeeded. Allow time for
ClamAV to load its bundled signatures. Local development and CI use the amd64
image, so ARM hosts need Docker's amd64 emulation. Refresh that image regularly
with `docker compose pull clamav` and recreate the service to refresh offline signatures.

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

### Sign in through Mailpit

After `make up` and `make seed`, run `make invite`. This uses the local test HR account
to issue an invitation for An. Use `make invite PERSON=binh` for Bình. Each new invitation
revokes that profile's previous invitation and sessions.

1. Open [Mailpit](http://localhost:8025) and follow the link in the newest invitation
   for `an@example.test`. Keep the `localhost` hostname from the link.
2. Request a code. Open the second message in Mailpit and enter its six digits in the
   original tab. Reloading the tab discards the invitation token. Reopen the link if needed.
3. Check January 4, 2027 for the 09:00 meeting with Hà at first-floor reception.
   Choose January 5 to check an empty schedule. Sign out and try opening
   [the dashboard](http://localhost:3000/dashboard) again.

For the automated journey, install Node 24, run `npm ci` and `npx playwright install chromium`
in `apps/portal`, then run `make test-login` at the repository root. This replaces both
sample invitations, switches from An to Bình in one tab and signs both out. See the
[plan 02 report](docs/reports/invitation-login.md) for settings, test coverage and limits.

### Preview the HR workspace

After `make up` and `make seed`, run `make hr-login`. Open the newest message for
`linh@example.test` in [Mailpit](http://localhost:8025), follow the link and select
the HR sign-in button. The local link works once for 15 minutes. A fresh link
replaces the need to copy a session cookie. Use separate browser profiles for HR
and an invitee if you need to stay signed in as both.

Run `make hr-sample` to prepare 30 synthetic hires and invitations. A repeat run skips
active invitations. With the Chromium setup above, `make test-hr` exercises the
[HR workflow](docs/reports/hr-onboarding.md) and adds one local QA profile per run.

### Policy originals

Select **Chính sách** in the HR workspace to [manage policies](http://localhost:3000/hr/documents).
Upload a PDF (including a scan), DOCX or UTF-8 Markdown file. Choose an office,
an audience and a start date. Save the draft and use **Tải tệp gốc** to download
the verified original. Markdown can be published. PDF and DOCX remain drafts
until extraction and review in Plan 06.

SeaweedFS stores the original bytes in the private bucket `policy-originals`
on the `seaweeddata` volume. The API checks permissions on every read.
Storage and scanning have no published host ports. PostgreSQL retains revision
metadata, SHA-256 digests and legacy inline originals. Back up PostgreSQL and
the object volume together.

To verify the bucket against the current database, run the read-only check below
with the local stack running. It also counts unreferenced objects older than 24 hours.

```sh
docker compose run --rm --no-deps --build check-originals
```

Review the [storage and recovery decision](docs/adr/0007-seaweedfs-originals.md) before
maintenance. The optional `--delete-orphans` flag after the service name removes
eligible unreferenced files. Use it only with matched backups and uploads paused.
See the [verification report](docs/reports/seaweedfs-originals.md) for coverage and limits.

### Preview the manager workspace

With the same local stack and seed, run `make manager-login MANAGER=ha`. Open the
newest message for `ha@example.test` in [Mailpit](http://localhost:8025) and follow
the link to **Nhóm của tôi**. Select An to see the schedule and tasks by owner.
Use `make manager-login MANAGER=mai` for the second manager.

For the [transfer walkthrough](docs/reports/manager-tasks.md), run `make test-manager`
with the Chromium setup above. It signs in as both managers and HR using an isolated
Compose project and removes that project's data on exit. A manual transfer in your
usual stack persists across seeds and changes the initial conditions for `make test-login`.

### Check and restart

```sh
make check
docker compose logs --tail=50 api portal db mailpit seaweedfs clamav
make down
docker compose up --wait
make smoke
```

`make check` builds images using both lockfiles, checks TypeScript types, builds Next.js
and runs Ruff and pytest. The integration suite uses a disposable PostgreSQL, SeaweedFS and ClamAV project
and removes its test volumes after the run. `make down` preserves both local data volumes. After code changes,
run `make up` to rebuild images. Removing the Mailpit container resets the test mailbox.

With uv and Git installed locally, run `uvx pre-commit run --all-files` to check all files.
Use `uvx pre-commit install` to run hooks on commit.

[Troubleshooting](docs/runbooks/local-development.md) · [Architecture decisions](docs/adr/README.md) · [Test results](docs/reports/project-bootstrap.md)
