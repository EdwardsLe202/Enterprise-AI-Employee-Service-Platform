# 0001 · Local development environment

**Adopted on December 25, 2026** · [Bootstrap plan](../plans/00-project-bootstrap.md)

## Packaging

We use Node.js 24 and npm for Next.js, Python 3.12 and uv for FastAPI,
PostgreSQL 16 for storage and Mailpit for test email. Compose gives the team
a shared workflow. Lockfiles pin dependency versions. Base images track release
lines to pick up patches on subsequent pulls, so patch versions may differ
from the [test report](../reports/project-bootstrap.md).

The portal build context is `apps/portal`. The API needs the root `uv.lock` and
each workspace member's configuration. The Dockerfile explicitly selects files
to copy. Compose and CI use the `test` stage with Ruff, pytest and the tests.
The default `release` stage copies only the runtime environment with the API
package installed.

## Connection checks

The browser calls the same-origin `/health/ready` endpoint. Next.js reads
`API_INTERNAL_URL` at request time, validates the response and returns only
the allowed status code and value. This keeps Compose hostnames on the server
and lets operators change the API address without rebuilding the image.

The portal has a separate health check so it stays available during API outages.
The API waits for PostgreSQL readiness at startup. Each readiness probe opens
a short-lived connection, runs `SELECT 1` and closes the connection. Opening a
connection adds overhead but allows an immediate retry after PostgreSQL recovers.
Timeouts increase from two seconds in the API to four in Next.js and six in the
browser so each inner layer has time to return an error.
