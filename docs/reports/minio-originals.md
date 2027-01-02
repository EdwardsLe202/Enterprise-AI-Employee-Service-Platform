# Plan 05.5 · MinIO original storage

**January 1, 2027** · [Plan](../plans/05-policy-publishing.md#original-uploads) · [Decision and recovery](../adr/0006-minio-originals.md) · [Local setup](../../README.md#policy-originals)

## What changed

[Compose](../../compose.yaml) builds the server and client from pinned Go module revisions, initializes a private bucket and mounts the `policydata` volume. The API identity has object read and write access only under the originals prefix. [Migration 010](../../services/api/migrations/versions/010_minio_originals.py) preserves inline Markdown from the earlier schema. [Original storage](../../services/api/app/modules/documents/originals.py) verifies new bytes before commit and checks digests on authorized reads. The API response schemas remain unchanged.

## Local checks

| Check | Evidence |
|---|---|
| `make up` and `make smoke` | API, portal, PostgreSQL, MinIO and Mailpit healthy. MinIO responded over the internal network. The developer bucket check found zero referenced objects. No test library was imported into it. |
| `make check` | TypeScript, portal build, Ruff, 56 Python API and preparation tests, 51 PostgreSQL integration tests. The suite recreates the MinIO container, reruns initialization and verifies committed objects against the database. |
| [Storage integration tests](../../tests/integration/test_originals.py) | Rejected anonymous access and API deletion. A conditional overwrite failed. Verified exact bytes, private reference fields, a legacy inline read, missing bytes, a simulated integrity failure, immediate revocation and a simulated storage outage after a successful write in a batch. Retrying the same key succeeded. |
| [Maintenance tests](../../services/api/tests/test_original_maintenance.py) | Mocked listings cover dry run, explicit cleanup, recent objects, unrelated keys, retained originals and failed digest verification. No live cleanup was requested. |
| `sh scripts/check-policies.sh library` | 34 reviewed drafts with 108 FAQs imported twice. Recreated the storage container and verified 34 originals by SHA-256. |
| `sh scripts/check-policies.sh volume` | 500 synthetic drafts imported twice in a different project. Recreated the storage container and verified all 500 originals. |
| `sh scripts/check-policy-portal.sh` | Both Chromium scenarios passed using temporary HR and invitee sessions. This included multipart revision upload, batch import, lost-response replay, approval, replacement, revocation and direct URL denial. |
| OpenAPI and Swagger UI | Inspected all 14 Documents operations in the live contract. Expanded upload, import, HR preview and employee original in Chromium. Used **Try it out** on the HR preview of COM-901 and received 200 with Markdown and FAQs and no object key. Write paths were exercised through the portal and HTTP integration tests. |

## Boundaries

The verified path covers UTF-8 Markdown up to 512 KiB. PDF, DOCX, malware scanning, OCR and indexing remain separate work. Restarts reused persistent volumes. A full disaster recovery exercise, production rollout and live deletion of orphaned objects were outside this run.
