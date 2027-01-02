# Plan 05.3 · Policy publishing and access

**January 1, 2027** · [Plan](../plans/05-policy-publishing.md) · [API contracts](../specs/06-api-specification.md#questions) · [Storage decision](../adr/0005-policy-originals.md)

## Implementation

- The [migration](../../services/api/migrations/versions/009_documents.py) stores private originals, revisions, offices and audiences, FAQ dependencies, citation references, import results and jobs. Tenant policies apply to all eight tables.
- The [HR APIs](../../services/api/app/modules/documents/router.py) use the existing session, origin, CSRF and idempotency checks. An HR Operations account needs all offices in the document history. A new code without any revisions is private to its creator.
- [Draft validation](../../services/api/app/modules/documents/drafts.py) checks UTF-8 Markdown, dates, grants, revision numbers, digests and FAQ text. A row savepoint allows independent correction of validation failures. An infrastructure failure rolls back the batch. Each successful batch stores row outcomes for authorized replay.
- [Publication](../../services/api/app/modules/documents/publication.py) locks the document, checks its administrative version and rejects overlapping approvals for matching office and audience pairs. Explicit replacement withdraws the older revision immediately, including access via past dates. The approval and removal jobs commit with the decision.
- [Reader queries](../../services/api/app/modules/documents/queries.py) apply the same live PostgreSQL predicate for listings, originals, sections and answers. Readers receive Markdown text. Only HR previews include private review evidence.

## Verification

`make check` passed with 53 API and preparation tests plus 47 PostgreSQL integration tests. The [document tests](../../tests/integration/test_documents.py) include concurrent approvals, a simulated failure after enqueue, a failed replacement, pagination, repeated keys, a mixed batch, changed grants, same-code isolation and the Hanoi invitation boundary. A seeded citation returned 404 after revocation while jobs were pending.

Two additional [acceptance runs](../../tests/integration/document_import.py) used different disposable databases. Both verified the row counts and zero jobs before publication. Only the test HR account received temporary access to Company A's separately seeded HCM office. Existing local grants and the developer database were untouched.

| Input | First import | Second import | Result |
|---|---:|---:|---|
| Reviewed development library | 34 created | 34 unchanged | 34 files and revisions, 108 FAQ answers. HR evidence matched the source bundle. Approving one policy exposed only its answers. Revoking it hid them and invalidated their links. |
| Volume fixtures | 500 created | 500 unchanged | One latest revision per Company A code in five batches. No FAQ records, second company or technical duplicates. |

After [building the library](../../fixtures/documents/README.md#company-a-development-library), run from the repository root with Python 3.12 on PATH and Docker available.

```sh
sh scripts/check-policies.sh library
sh scripts/check-policies.sh volume
```

The [adapter](../../scripts/documents/import_rows.py) verifies file hashes and maps office codes within Company A. The library run mounts only the verified output read-only. The volume run regenerates the separate synthetic set. The scripts remove their own Compose projects after the tests.

## Swagger UI

Inspected the live OpenAPI document and expanded all 14 Documents operations in Chromium. The initial upload form showed two file pickers. After correcting its schema, the form accepted a Markdown file and a JSON string. The contract test checks this distinction.

On an isolated localhost stack with the API origin configured as the portal origin, a synthetic HR account used **Try it out** to register a code (201), upload a file (201), approve it (200), list readable versions (200), read the original (200) and revoke it (200). Other operations were exercised through HTTP integration tests. No cookies, one-time links or CSRF values are recorded.

To repeat the write checks, serve Swagger UI and the API at the configured portal origin. The default standalone API port and portal origin differ. A cross-origin write is rejected. Sign in with a local HR handoff on that origin, run `GET /api/v1/me`, then use its session CSRF value and a fresh UUID for each write. Pick an authorized office ID from `GET /api/v1/hr/directory`. For upload use the created document ID, the metadata example with that office ID and a small Markdown file. For decisions use the revision ID and the latest returned `document_version`.

## Limits

The current import supports one exact supporting clause per answer. It checks the submitted Markdown and metadata. HR remains responsible for verifying the substance and provenance of new uploads. The 05.2 review and public source files are optional development inputs. The [05.4 report](policy-portal.md) covers the HR screen. Plan 06 will parse approved files, consume pending jobs and build the retrieval index. There is no live embedding or search worker in this change.
