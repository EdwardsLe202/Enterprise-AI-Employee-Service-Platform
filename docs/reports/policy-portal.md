# Plan 05.4 · HR policy workspace

**January 1, 2027** · [Plan 05](../plans/05-policy-publishing.md) · [API checks](policy-publishing.md) · [Frontend conventions](../specs/09-frontend-architecture.md)

## Open the page

Start the local stack with `make up`. On a new development database, run `make seed` once. Use `make hr-login` and open the latest HR message in [local Mailpit](http://localhost:8025). Choose **Vào trang nhân sự**, then **Chính sách** or [open the library](http://localhost:3000/hr/documents). The standard HR fixture manages Hanoi. An empty library is expected on a fresh database. Startup never imports the Company A bundle.

1. Choose **Nhập tài liệu**. Select one or more UTF-8 Markdown files. Review the title and code, select the offices and audiences, and check the dates. The end date is exclusive. Preview content is escaped text. An upload never follows embedded links, runs HTML or fetches images.
2. Inspect the results. Created and unchanged rows link to the revision. Correct only failed rows, or open an existing policy to add a new version. Each import shares a scope and creates revision 1 for new codes.
3. Open a revision to inspect its original, source passages, adaptation notes, FAQ dependencies and version history. Edit a draft's scope or upload another revision. Approved originals remain immutable.
4. Confirm approval, optional immediate replacement or revocation. Replacement removes the older version and its FAQ access immediately, including past-date lookups. Check the effective date carefully before replacing with a future revision.

## Code and storage

| Location | Responsibility |
|---|---|
| [Page](../../apps/portal/src/app/(workspace)/hr/documents/page.tsx) and [navigation](../../apps/portal/src/components/navigation/destinations.ts) | Require the active session's `manage_documents` capability. The API independently enforces tenant and office access. |
| [Library](../../apps/portal/src/features/documents/library.tsx) and [queries](../../apps/portal/src/features/documents/queries.ts) | Search, office, audience and status filters, ten revisions per cursor page, separate detail reads and refresh after changes. |
| [Requests](../../apps/portal/src/features/documents/api.ts) and [proxy](../../apps/portal/src/app/api/v1/%5B...path%5D/route.ts) | Restrict same-origin document routes, preserve multipart bytes, send CSRF and reuse the idempotency key on manual retry of an identical uncertain write. |
| [Draft form](../../apps/portal/src/features/documents/draft-form.tsx), [state](../../apps/portal/src/features/documents/use-draft.ts) and [validation](../../apps/portal/src/features/documents/validation.ts) | React Hook Form, Zod, explicit audiences, dates, UTF-8 checks, 512 KiB per file, up to 100 files and 4 MiB including JSON per import. |
| [Import panel](../../apps/portal/src/features/documents/import-panel.tsx), [review](../../apps/portal/src/features/documents/review.tsx) and [evidence](../../apps/portal/src/features/documents/evidence.tsx) | Display outcomes, associate FAQs with source lines, compare revisions, preserve unsaved edits after a conflict and require a fresh decision. |

The browser holds selected bytes in memory until submission. The [existing PostgreSQL schema](../../services/api/migrations/versions/009_documents.py) persists codes in `documents`, originals in `document_files`, revision state and evidence in `document_versions`, scope in `document_audiences`, FAQ links in `document_faqs`, results in `document_imports` and queued work in `document_jobs`. This describes 05.4. [Plan 05.5](minio-originals.md) subsequently moved new originals to MinIO.

## Checks and results

`make check` passed all 36 portal tests, 53 API and data preparation tests, and 47 PostgreSQL integration tests. Type generation, TypeScript checks and the production build passed. The [browser suite](../../apps/portal/tests/documents.mjs) passed both scenarios using real local sessions and a disposable Compose project. The test gave only its temporary Company A HR account access to the second office.

| Exercise | Observed result |
|---|---|
| Reviewed library | Submitted the 34 verified revisions with 108 FAQ answers through the authenticated import API. Checked pagination, filters and the first linked FAQ and Clef source of COM-901. See [05.3](policy-publishing.md) for database reconciliation and the independent 500-code test. |
| Connectivity and validation | Retried an interrupted list read. Rejected invalid UTF-8 locally. An embedded HTML image appeared as literal text. |
| Mixed import | One new draft and one conflict. Discarded the HTTP response after commit. A manual retry reused the same key and recovered the original results. Correcting only the failed row created one more draft. |
| Concurrent changes | An independent API write changed the date during editing. The current date reloaded and the unsaved audience selection survived. A second write during approval invalidated the old confirmation. The newly opened revision form inherited the refreshed date. |
| Decisions | Approved IT-054, uploaded revision 2 via multipart, replaced revision 1, opened both revisions from history, cancelled a revocation and then confirmed it. Both revisions ended revoked. Index and removal work remained pending. |
| Guest and invitee | A guest was redirected to invitation login. An authenticated invitee had no link and opening the URL directly caused no document reads. The API also denied a direct request. |

[Desktop](policy-portal/library.png) · [Tablet](policy-portal/library-dark-768.png) · [Phone](policy-portal/library-dark-360.png) · [Source and FAQ](policy-portal/evidence.png) · [Invalid file](policy-portal/failed-upload.png) · [Import outcomes](policy-portal/results.png) · [Replacement](policy-portal/replacement.png)

## Reproduce and interpret the results

Use Python 3.12, Docker, installed portal dependencies and Playwright Chromium. Prepare the [verified local library](../../fixtures/documents/README.md#company-a-development-library), then run `sh scripts/check-policy-portal.sh` from the repository root. The [script](../../scripts/check-policy-portal.sh) uses localhost ports 13544, 18054 and 18055. It removes its own test project and volume on exit. Set `POLICY_SCREENSHOTS` to an absolute directory to reproduce the masked screenshots.

The UI accepts Markdown. It does not generate evidence or FAQs for new uploads or copy them from older revisions. The development adapter supplies reviewed evidence and FAQs for Company A. The browser tests cover Chromium at 360, 768 and 1440 pixels. The second writer used the same HR session through an independent request. Only the first sample policy's evidence was checked visually. [Plan 06](../plans/06-policy-indexing.md) owns parsing, section creation, chunking, embeddings and the indexing worker.
