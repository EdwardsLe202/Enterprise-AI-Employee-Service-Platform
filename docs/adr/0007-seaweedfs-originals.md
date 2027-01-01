# 0007 · SeaweedFS for local policy originals

**Implemented locally and configured for CI** · [Plan 05.5](../plans/05-policy-publishing.md#original-uploads) · [Architecture](../specs/04-system-architecture.md) · [Previous MinIO implementation](0006-minio-originals.md)

## Context

The Markdown prototype uses a private MinIO bucket and boto3. The archived MinIO Community repository creates a maintenance concern for a new local deployment. The API and the future indexing worker need the same original bytes, independent of the storage provider.

## Decision

Use SeaweedFS with its S3 API for local development and CI. Keep a private bucket, a separate persistent volume and restricted service identities. Isolate boto3 and endpoint configuration in an S3 adapter. Keep tenant scope, revision IDs, object keys, digests, approval and revocation in PostgreSQL. The portal continues to read originals through the authorized API.

For GCP, implement a native Google Cloud Storage adapter during the cloud milestone. Both adapters must support create-only writes, exact reads, integrity checks and safe retries. Verify these behaviors independently on each provider. Keep listing and deletion restricted to maintenance tasks.

## Transition

The previous [MinIO prototype](0006-minio-originals.md) used the same keys and stored only Markdown. The legacy Compose overlay is for existing installations. Leave it out of normal local startup and CI.

1. Pause uploads, indexing and cleanup. Stop the old API. Save the old configuration and take a consistent backup of PostgreSQL and the MinIO volume. Check the inventory below on the old database at migration 010. A database predating 010 only has inline originals.
2. Keep the old `MINIO_*` values in the private environment file. Add the two new [S3 secrets](../../README.md#first-run). Keep the same Compose project name to reuse the database and `policydata` volumes.
3. Start only the stores and database. Initialize the new bucket. Copy referenced originals using the old restricted login and the new maintenance login. Use the existing MinIO identities. Do not run `minio-init` against a populated source.

```sh
docker compose stop api
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SELECT count(*), count(object_key) FROM document_files"'
docker compose -f compose.yaml -f compose.legacy.yaml up --build --wait db minio seaweedfs
docker compose run --build --rm --no-deps storage-init
docker compose -f compose.yaml -f compose.legacy.yaml run --build --rm --no-deps check-originals --copy-from-minio
docker compose run --build --rm --no-deps check-originals
```

Each copy holds a shared lock on the file table, checks the source size and SHA-256 against PostgreSQL, writes conditionally and verifies the target. A repeat accepts an existing object only after verification. Missing or inconsistent bytes stop the run. Inline rows remain in PostgreSQL. If the inventory shows zero object references, skip the old store and copy steps.

4. Compare the verified count to the inventory. Stop MinIO with `docker compose -f compose.yaml -f compose.legacy.yaml stop minio`. Run `make up`, `make smoke` and verify authorized reads before reopening uploads. Retain `policydata`. A stopped legacy container may still appear in Compose orphan warnings.
5. If verification fails before writes resume, use the previous MinIO release and restore the matching database snapshot and configuration. After new uploads have begun, reconcile those files and database changes first. The old release cannot represent new binary revisions.

## Integrity and recovery

Use `originals/<tenant UUID>/<file UUID>`. File names are metadata. The API has GetObject and PutObject permissions only under that prefix and sends `If-None-Match: *` on every create. This is an application write rule. There is no retention lock. The API re-reads new objects before committing and checks SHA-256 on authorized downloads.

Back up the database and `seaweeddata` at the same point with writes paused. Verify a restored pair before serving traffic. A rollback can leave an unreferenced object. Run the [read-only check](../../README.md#policy-originals) first. Only use `--delete-orphans` with uploads paused and backups verified. It requires a complete database view and a table lock, verifies all referenced objects first and only deletes unreferenced UUID paths older than 24 hours. Never combine deletion with migration.

See the [SeaweedFS verification report](../reports/seaweedfs-originals.md) and the [previous baseline](../reports/minio-originals.md).
