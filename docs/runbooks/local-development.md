# Troubleshooting local development

Start with the [README](../../README.md#local-development). Run commands at the
repository root using the same `.env` file and Compose project name.

## Startup failures

1. Run `docker version` and `docker compose version`. Start Docker Desktop if
   the server version is missing. Check that `docker compose up --help` lists
   `--wait`.
2. Run `docker compose config --quiet`. If `POSTGRES_PASSWORD` is missing,
   set it in `.env`. For an existing volume, reuse the original credentials.
   Changing environment variables leaves existing database accounts unchanged.
3. Resolve port conflicts by changing host ports as described in the README.
   Run `make up`, then inspect `docker compose ps` and
   `docker compose logs --tail=50 api portal db mailpit`. Share only sanitized
   logs. Keep configuration files and passwords private.

## Test outages in an isolated project

Open a new shell and choose three free ports. Stay in this shell until you finish
so the stop commands affect only the test project.

```sh
export COMPOSE_PROJECT_NAME="hr-probe-$$"
export WEB_PORT=13000 API_PORT=18000 MAIL_UI_PORT=18025
make up
make smoke
docker compose stop db
curl -i http://127.0.0.1:18000/health/live
curl -i http://127.0.0.1:18000/health/ready
curl -i http://127.0.0.1:13000/health/ready
```

Open the [test portal](http://127.0.0.1:13000) and select **Retry** after each
action. The table gives English translations of the Vietnamese status messages.

| Action | Expected result |
|---|---|
| Stop the database as shown above | Liveness returns 200 and both readiness endpoints return 503. The page shows **Temporarily unavailable**. |
| `docker compose start --wait db` | The page shows **System ready** without restarting the API. |
| `docker compose stop api` and reload | The portal still loads. Proxied readiness returns 502 and the page shows **Connection lost**. |
| `docker compose start --wait api` | Retry succeeds. Both readiness endpoints return 200. |

For missing mail, check the published port with `docker compose port mailpit 8025`.
Compare the subject with the output from `make smoke`. The test sends mail only
to `mailpit:1025` inside the Compose network.

## Verify persistence

Use the default database user and database name in the new test project.

```sh
docker compose exec -T db psql -v ON_ERROR_STOP=1 -U app_local -d employee_service \
  -c 'CREATE TABLE bootstrap_probe (id integer PRIMARY KEY); INSERT INTO bootstrap_probe VALUES (31415)'
make down
docker compose up --wait
docker compose exec -T db psql -At -U app_local -d employee_service -c 'SELECT id FROM bootstrap_probe'
docker compose exec -T db psql -U app_local -d employee_service -c 'DROP TABLE bootstrap_probe'
make down
```

The query should return `31415`. Shutdown preserves the volume. Close the test
shell to return to your usual ports and project name on the next run.
