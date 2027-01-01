# Plan 05.5 · Policy originals in SeaweedFS

**Local verification · January 1, 2027** · [Plan](../plans/05-policy-publishing.md#original-uploads) · [Storage decision and recovery](../adr/0007-seaweedfs-originals.md) · [API contracts](../specs/06-api-specification.md#questions)

## What is stored

HR can submit a new policy, a new revision or a mixed batch at `/hr/documents`. A file passes format checks and a ClamAV scan before it enters the private bucket. The API reads the bytes back before committing the database transaction.

| Location | Contents |
|---|---|
| SeaweedFS, volume `seaweeddata`, bucket `policy-originals` | Exact original at `originals/<tenant UUID>/<file UUID>`. There is no public download URL. |
| PostgreSQL, volume `pgdata` | File name, type, size and key in `document_files`. Digest, dates, evidence, extraction and publication states in `document_versions`. Existing inline Markdown remains readable. |
| Portal | HR sees file metadata, plain-text Markdown or a pending extraction message, and an authorized download link. |

Markdown allows 512 KiB per file, PDF and DOCX 10 MiB each. Mixed batches allow up to 100 files and 20 MiB of file data. Requests allow 1 MiB more for multipart framing and metadata. The existing JSON Markdown import allows 4 MiB total, including evidence and FAQ data.

## Checks on disposable environments

| Command | Observed result |
|---|---|
| `make check` | Ruff, portal build, 39 portal tests, 58 Python unit and dataset tests, 54 integration tests. Recreated SeaweedFS with its volume and checked the linked originals against PostgreSQL. |
| `sh scripts/check-policies.sh library` | Imported 34 policies twice. The database retained 34 revisions with 108 FAQs. All 34 digests matched after recreation. |
| `sh scripts/check-policies.sh volume` | In a separate project, imported 500 synthetic guides twice. The database retained 500 revisions and zero jobs. All 500 digests matched after recreation. |
| `sh scripts/check-storage-migration.sh` | Created one linked original on MinIO, copied twice under the existing key, then downloaded the same bytes through the API on SeaweedFS and again from the retained MinIO source. |
| `sh scripts/check-policy-portal.sh` | Both Chromium scenarios passed. HR uploaded a Vietnamese text PDF with Markdown, saw the pending state and downloaded an exact match. A guest and a real fixture invitee could not enter the HR library. |
| `make up` and `make smoke` | The local portal, API, database and Mailpit responded. Anonymous bucket listing was denied and ClamAV answered PING. The developer database had zero linked originals before the switch. Its old MinIO volume was retained. |

Use the workspace Python environment for the dataset scripts and the portal's Chromium setup for browser checks. The test stacks use synthetic accounts and isolated volumes. They do not populate the local HR library.

### Integrity, permissions and failure cases

- Submitted a text PDF, an image-only PDF, a DOCX with a table and a Markdown file in one request. Compared downloads to the submitted bytes. The post-restart check verified the sizes and SHA-256 digests of all referenced objects.
- Verified that PDF and DOCX drafts cannot publish, supersede an approved revision or queue indexing. Markdown approvals, replacement, revocation, FAQ links and legacy inline reads remained available.
- Checked cross-office and cross-tenant denial, private bucket access, create-only collisions, missing and corrupted bytes, and access after revocation. A simulated interrupted write rolled back database rows. The same idempotency key could be retried safely.
- Rejected mismatched types, malformed documents, encrypted and active PDFs, unsafe DOCX parts, excessive decompression and oversized files while retaining valid rows. A scanner outage rolled back the import. A simulated positive verdict and an unknown scanner response were both rejected.
- Checked the real maintenance command on a disposable bucket. A recent orphan survived cleanup. Advancing the test clock past the 24-hour grace period removed three unreferenced objects while all 25 linked originals still matched their digests.

### OpenAPI and Swagger UI

Inspected `/openapi.json` and 17 operations tagged Documents. Expanded eight operations at `/docs` and enabled **Try it out**. Executed HR preview and original download with a synthetic session. Both returned 200. Exercised writes through the portal and integration clients using the configured origin, session, CSRF token and idempotency key. The Swagger UI origin was not added to the write allowlist.

### Corrections and limits

An initial restart check reached the master before the S3 endpoint was ready. The health check now probes port 8333. The migration rehearsal builds the old image explicitly. The OpenAPI check validates required fields of the inline metadata schema.

This is a single-node local and CI setup. The ClamAV image uses bundled signatures with automatic network updates disabled. Refresh the image regularly. Structural checks and scanning do not guarantee a harmless file. DOCX packages with external relationships, embedded objects or macros may require a simplified export. The parser limits DOCX archives to 1,000 entries, 50 MiB expanded and a 200-fold per-entry compression ratio. No live malware was used.

Plan 06 covers extraction, OCR, HR review of derived text and indexing. The native Google Cloud Storage adapter and production recovery exercises remain future work.
