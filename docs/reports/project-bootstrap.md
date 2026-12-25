# Project bootstrap results

**December 25, 2026** · [Plan 00](../plans/00-project-bootstrap.md) · [Setup instructions](../../README.md) · [Outage tests](../runbooks/local-development.md)

## Environment

Tests ran on macOS ARM64 with Git 2.54.0 and Docker Desktop using Engine 29.6.1
and Compose 5.3.0. Containers ran Node.js 24.24.0, Next.js 16.5.3, Python 3.12.16,
FastAPI 0.168.5, PostgreSQL 16.16 and Mailpit 1.29.7.

The test copy contained Git-tracked files and new files outside the ignore rules.
The isolated Compose project used a separate password and ports 13000, 18000 and
18025. Containers ran without host mounts for source code or dependencies. After
cleanup, the tests ran again on the default ports.

## Observed results

| Test | Result |
|---|---|
| Configuration | Compose rejected an empty password and identified `POSTGRES_PASSWORD`. Git ignored `.env` and could track the template and both lockfiles. |
| Build and checks | All four services reached `healthy`. `make check` passed the portal build, type checks, Ruff and eight API tests. All pre-commit hooks passed. |
| Failure detection | Changing the expected liveness value to `wrong` in the test copy caused two failures and a nonzero Make exit code. The rerun passed after restoring the expectation. |
| Packaging | The API `release` stage imported `app.main` and excluded pytest. Static portal assets contained no occurrences of `api:8000`, `API_INTERNAL_URL` or `POSTGRES_`. |
| Connectivity and email | `make smoke` verified the page, direct and proxied API responses, Mailpit UI and the exact subject of the new message sent over internal SMTP. |
| Browser | Chrome at widths of 360, 768 and 1440 px displayed Vietnamese diacritics correctly without horizontal overflow. |
| PostgreSQL outage | Liveness returned 200. Direct and proxied readiness returned 503. Selecting **Retry** showed **Temporarily unavailable**. After database recovery, retry succeeded without an API restart. |
| API outage | Reloading showed **Connection lost**. Proxied readiness returned 502. After restarting the API, selecting **Retry** restored the ready state. |
| Persistence | The test table still contained `31415` after `down` and `up --wait` with the same project name. The test table was then removed. |

## Verification limits

At the time of this report, the workflow steps had run locally. GitHub Actions
and Linux x86-64 were still unverified. Browser, outage and persistence checks
ran separately from CI. Readiness checks cover the API and PostgreSQL. The
smoke test checks email delivery.
