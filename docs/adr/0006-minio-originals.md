# 0006 · Private policy originals in MinIO

**Adopted January 1, 2027 for local development** · [Plan 05.5](../plans/05-policy-publishing.md#original-uploads) · [Database design](../specs/05-database-design.md) · [Previous storage decision](0005-policy-originals.md)

[ADR 0007](0007-seaweedfs-originals.md) selects SeaweedFS as the next local provider. This record describes the running MinIO prototype until that transition is verified.

## Context

The Markdown prototype stored bytes alongside metadata in PostgreSQL. Larger originals would increase the cost of database backups. HR also needs to preserve the exact file provided for each revision when a worker creates derived text later. MinIO provides a separate S3-compatible object store for local development.

## Decision

Run MinIO on the internal Compose network with a persistent `policydata` volume and a private `policy-originals` bucket. The API uses boto3 with a separate identity restricted to reading and writing objects under `originals/`. The API has no list, delete or bucket administration permission. Only the API resolves file references for portal requests. Expose neither object keys nor permanent URLs to readers.

For each new original, generate a UUID and construct `originals/<tenant UUID>/<file UUID>`. Never use a submitted filename as a path. Save the original name, media type, byte count and object key in `document_files`. Keep the revision digest, access controls, workflow state and publication jobs in PostgreSQL. The existing Markdown API and 512 KiB limit remain in effect. PDF and DOCX validation and extraction are separate work.

Insert the metadata in the open PostgreSQL transaction, upload with `If-None-Match: *`, then compare the retrieved bytes with the submitted bytes before commit. On a storage failure abort the entire transaction and return 503. A retry of a committed request reuses its revision. Authorized previews and employee reads verify SHA-256 before returning text. Recheck reader visibility after fetching the object. Revocation, listing and scope checks remain independent of storage availability.

## Migration and recovery

[Migration 010](../../services/api/migrations/versions/010_minio_originals.py) keeps earlier inline Markdown readable. Each file has either inline bytes or a complete object reference. No existing original is copied or deleted automatically. To roll back the schema, first restore and verify all referenced bytes into the inline columns under maintenance. The downgrade refuses to drop live references.

MinIO and PostgreSQL commit separately. A rollback or interruption can leave an unreachable object. A privileged [maintenance command](../../services/api/migrations/check_originals.py) verifies all referenced objects and reports unreferenced keys older than 24 hours. Explicit cleanup uses a table lock that excludes writers and stops on missing or damaged originals. Restrict the bucket to one database. Never run cleanup during restore or against mismatched snapshots.

Back up PostgreSQL and the private bucket together with uploads and cleanup paused. Preserve keys unchanged and retain backup copies independently of the Compose volumes. Restore both into an isolated environment, run the verifier and test authorized reads and revocation before reopening traffic. Keep objects needed by retained database snapshots in their matching backups.

## Operational limits

The local server is a single instance. [MinIO Community](https://github.com/minio/minio) is archived. The [Dockerfile](../../services/minio/Dockerfile) builds pinned Go module revisions for the server and client. Review maintenance, licensing, patches, encrypted transport, credentials, availability and restore procedures before choosing a production deployment. The local configuration has no published storage ports or browser console. Application-level conditional writes and digest checks do not provide regulatory retention or protection against a privileged storage administrator.
