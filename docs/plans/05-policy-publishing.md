# Plan 05 · Prepare the policy dataset and build the HR library

[Phase 1 · Setup, sign-in and information lookup](README.md#foundation) · [Week 2](../specs/07-implementation-plan.md#week-2) · Implemented and verified locally

**Deliverable** · A Vietnamese policy library for fictional Company A and an HR workspace for importing, previewing, approving, replacing and revoking revisions. Every FAQ answer must lead to a Company A clause and from there to the exact passage used to draft it.

**Prerequisites** · [Build the HR onboarding screen](03-hr-onboarding.md)

**Progress** · 05.1 collected 38 files. 05.2 built and verified [34 draft policies and 108 FAQs](../reports/policy-library.md) for local development. Three unresolved pairs remain outside the library. [05.3 backend checks](../reports/policy-publishing.md) passed. [05.4 portal checks](../reports/policy-portal.md) passed with HR and invitee sessions. [05.5 storage and upload checks](../reports/seaweedfs-originals.md) passed on SeaweedFS. Plan 06 takes over extraction, review of derived text and indexing.

**Environment** · 05.1 and 05.2 supply demo data only. Production tenants start with their own documents through 05.3 and 05.4. Startup, migrations and customer uploads must work without the collector, handbook downloads or sample library.

**Estimate** · The original eight hours covered a prototype. Measure extraction, localization and review time on a first batch spanning both publishers before estimating the rest.

## Dataset scope

| Dataset | Contents | Use |
|---|---|---|
| Company A library | Vietnamese policies derived from permitted sources, plus FAQs linked to specific clauses | HR review and publication, then retrieval and citation evaluation |
| Offline fixtures | 20 synthetic Company A guides, an extra revision and a Company B isolation case | Deterministic CI, date boundaries and access checks |
| Volume tests | 500 synthetic Company A codes including the 20 fixtures | Bulk import, filtering and retries in an isolated test environment |

Maximize coverage of distinct, supported policies. Report actual counts after extraction. Expand the reviewed source list when topics lack evidence. The previous 500–1,000 volume goal sets no minimum for the library. Count each policy once, separately from its clauses, FAQs, translations, revisions and test copies. Keep synthetic material out of the library, its index and its evaluation set.

## 05.1 · Research and collect sources

- [x] Review [GitLab](https://handbook.gitlab.com/handbook/), [Clef](https://github.com/clef/handbook), [NovaGroup](https://novatorconnect.novagroup.vn/handbook) and [37signals](https://github.com/basecamp/handbook) as candidates. Check the terms for each source before downloading, adapting or redistributing it.
- [x] Track the source ID, publisher, URL, retrieval date, revision or digest, permitted uses, license link and attribution requirements in [sources.json](../../fixtures/documents/sources.json). Mark unclear sources as reference only and exclude their text from imports.
- [x] Add a [repeatable collector](../../scripts/documents/collect.py) for permitted sources. Record failures and support restarting a collection. Keep raw downloads outside Git and public storage. Exclude credentials, personal data and private material.

**Evidence** · [Source decisions, collection results and limits](../reports/policy-sources.md) · [Run and verify the collector](../../fixtures/documents/README.md)

Start with the verified 23 Clef and 15 GitLab files. Apply the same review and collection checks to each expansion. Keep reference-only sources out of extraction.

## 05.2 · Derive Vietnamese policies and FAQs from reviewed sources

**Evidence** · [Coverage, exclusions and verification](../reports/policy-library.md) · [Build and inspect](../../fixtures/documents/README.md#company-a-development-library) · [Editorial decisions](../../scripts/documents/content/README.md) · [Separate volume tests](../reports/policy-preparation.md)

### 1. Normalize and locate the evidence

- [x] Verify the 38 pinned files against the collection inventory. [Normalize Markdown and embedded HTML](../../scripts/documents/research.py) into private UTF-8 reading copies with headings, lists, tables and source notices.
- [x] Map each selected passage back to the original file. Retain publisher, source ID, URL, revision, SHA-256, original line range and heading path. Verify that each locator resolves after rebuilding. Flag changes to a source for renewed review.

### 2. Extract business rules

- [x] Read the normalized passages and record one rule per distinct obligation, entitlement or procedure. Capture who does what, under which conditions, limits, deadlines and exceptions. Preserve the difference between a requirement and a recommendation. Give each rule a stable ID and one or more verified passages.
- [x] Account for every input file. Record extracted rules or reasons for exclusion, including narrative text, duplicates and terms specific to another jurisdiction. Keep related rules together in a policy. A heading or paragraph alone does not justify a new policy.
- [x] Report gaps across onboarding, HR and leave, IT, security, benefits, training, expenses, office operations, compliance, engineering and collaboration. Return to 05.1 for missing evidence.

### 3. Adapt the rules for Company A

- [x] Write Vietnamese drafts using a shared glossary for roles, offices and systems. Assign stable policy codes, revisions and clause IDs. Link each clause to its rule IDs. Record the original meaning, any change and its rationale. Keep publisher attribution, license, change notices and applicable sharing terms with the adaptation.
- [x] Record Company A decisions about office, audience and effective dates separately from source facts. Leave uncertain benefits, amounts, deadlines and local legal applicability pending review. Never invent an entitlement to fill a gap.

### 4. Resolve conflicts before drafting answers

- [x] Compare rules across publishers and policy codes for the same subject and overlapping audience, office and dates. Check amounts, units, deadlines, exceptions, required actions and prohibitions. Distinguish scoped exceptions from contradictions.
- [x] Record both passages, the affected clauses, the review decision and its rationale. Quarantine unresolved clauses and dependent answers. Run duplicate, near-duplicate and date checks separately. A reviewer must also check meaning and consistency in Vietnamese.

### 5. Derive FAQs from reviewed clauses

- [x] Generate an FAQ only when the reviewed clauses support the complete answer. Link each answer to the exact policy code, revision and clause IDs. Preserve material conditions and exceptions. Keep unanswered questions in a gap report.
- [x] Limit each FAQ to the intersection of its supporting clauses' audiences, offices and effective periods. Recheck the answer when any dependency changes. Withhold stale answers until review. Keep evaluation questions separate from generated FAQs.

### 6. Build and verify the draft library

- [x] Export the verified draft set to a separate private directory under `artifacts/documents/library/`. Include UTF-8 Markdown, a manifest, the clause-to-source and FAQ-to-clause mappings, review decisions and a validation report. Keep raw files and review notes private.
- [x] Record company, code, title, topic, language, revision, file path, digest, source IDs, effective dates and office–audience pairs in the manifest. Record input versions, transformations, reviewer decisions and any generation settings needed to reproduce the build.
- [x] Provide separate commands for offline tests and library preparation. Fail validation on missing evidence, unknown revisions, broken references, empty bodies, missing headings, unreviewed conflicts or synthetic test records in the library. Test changed sources and unsupported FAQ claims.
- [x] Rebuild from pinned inputs and recorded decisions. Reconcile all files and report counts by publisher and topic for sources, rules, excluded items, conflicts, policies and FAQs. Review at least one complete example per publisher and document gaps before 05.3. All exported revisions start as `DRAFT`. HR approval happens in 05.3.

### Worked example for review

[Clef, One on Ones, original line 3](https://github.com/clef/handbook/blob/a9a576eb7362d76a5435de69b83bdb650bd86e90/Onboarding%20Documents/One%20on%20Ones.md#L3) supplies the meeting frequency, minimum duration and agenda owner. The [catalog](../../fixtures/documents/sources.json) pins the file digest and license.

| Step | Proposed record |
|---|---|
| Extract | Two rules cover the weekly meeting with the manager for at least 30 minutes and the employee's choice of agenda. |
| Localize | Company A draft `COM-901`, revision 1, clause `C1` covers frequency and duration. Clause `C2` covers the agenda. Both trace to the same original line. |
| Review | Check for competing rules in the same scope. A minimum of 30 minutes permits longer meetings. |
| Derive | An FAQ about meeting duration cites `COM-901/1/C1`. A question about who sets the agenda cites `COM-901/1/C2`. Neither clause supports a claim about the meeting platform. |

The draft contains this mapping. It has no HR approval or publication status.

## 05.3 · Implement storage, publishing and access checks

**Location** · `services/api/app/modules/documents/`

- [x] Import the 05.2 library separately from test data. Preserve review evidence with each revision and show HR the exact sources and changes. Resolve offices within the authenticated company. Seed a separate HCM office for Company A before importing that scope.
- [x] Enforce the same visibility checks on FAQs and every supporting policy. On replacement, expiry or revocation, hide affected answers immediately, even while indexing is pending.
- [x] Follow the [database design](../specs/05-database-design.md) for documents, revisions, audiences and section references. Store originals privately. Start with Markdown and document allowed formats and size limits before enabling other uploads.
- [x] Use the same validation for one upload and bulk import. Derive the company from the authenticated context, verify HR office scope, compute the digest on the server and create drafts. Report created, unchanged, conflicting and invalid rows. Allow failed rows to be retried independently.
- [x] Implement the [document APIs](../specs/06-api-specification.md#questions). Check the administrative `document_version` on edits. Keep the published `revision` distinct. Record who approved, replaced or revoked each revision and when. Prevent conflicting effective revisions for the same office and audience.
- [x] Check company, office, audience, approval and effective dates on every list and read. Include the start date and exclude the end date. Reject revoked content immediately, including old links and queries for past dates.
- [x] Save a pending indexing or removal job in the same PostgreSQL transaction as each publication change. Identify the company and revision. Show pending work until the worker processes it. Keep approval status separate from indexing status.
- [x] Document the operations, examples, permissions, headers and errors in English. Verify `/openapi.json` and exercise Swagger UI at `/docs` with synthetic accounts.

## 05.4 · Build the HR workspace and test it

**Locations** · `apps/portal/src/app/(workspace)/hr/documents/` · `apps/portal/src/features/documents/`

- [x] Add a role-scoped Vietnamese page at `/hr/documents`. Search by title or code, paginate results and filter by office, audience and publication status.
- [x] Preview uploads safely, inspect clause sources and dependent FAQs, edit applicability, display import results and show revision history. Require confirmation for approval, replacement and revocation. On a stale edit, reload the current record before asking for confirmation again.
- [x] Follow the [frontend conventions](../specs/09-frontend-architecture.md). Keep UI in `.tsx` and separate API calls, TanStack Query hooks, types and validation into `.ts` files.
- [x] Test HR and invitee sessions, unauthorized direct URLs, concurrent edits and failed uploads. Save redacted screenshots, dataset counts, import results and limitations in `docs/reports/`.

<a name="original-uploads"></a>

## 05.5 · Store policy originals in SeaweedFS and support PDF, DOCX and Markdown

**Goal** · HR can submit an original PDF (including a scan), Word document (`.docx`) or Markdown file at `/hr/documents` without converting it first. A successful upload creates a private draft. PDF and DOCX drafts wait for extraction and HR review in Plan 06 before approval.

**Current implementation** · The [SeaweedFS implementation](../adr/0007-seaweedfs-originals.md) accepts UTF-8 Markdown up to 512 KiB and PDF or DOCX up to 10 MiB each. The [verification report](../reports/seaweedfs-originals.md) covers private access, durability, cleanup and migration from the [MinIO prototype](../reports/minio-originals.md). The native Google Cloud Storage adapter is deferred to the [cloud milestone](../specs/07-implementation-plan.md#week-23).

### 1. Move local storage to SeaweedFS

- [x] Introduce a storage interface under `services/api/app/infrastructure/storage/`. Isolate boto3 in the S3 adapter. Select it with `STORAGE_PROVIDER=s3`, `STORAGE_BUCKET` and `S3_*` settings. Keep revision, authorization and publication logic in `services/api/app/modules/documents/`.
- [x] Configure SeaweedFS in `compose.yaml` with a dedicated persistent volume, an internal S3 endpoint, a private `policy-originals` bucket and restricted API credentials. Update bootstrap, maintenance, CI, smoke checks and local setup instructions together.
- [x] Inventory existing originals. Preserve inline PostgreSQL reads. Copy any referenced MinIO objects under their existing keys and verify each size and SHA-256 before switching. Keep the previous volume available for rollback. Test migration on a populated disposable stack even if the developer database is empty.
- [x] Verify create-only writes, retry after failure, access denial, corruption detection and orphan cleanup on SeaweedFS. Repeat the HR and employee checks and record the results separately from the MinIO report.

### 2. Extend the HR upload workflow

- [x] Extend the Vietnamese upload form and API for new policies, new revisions and mixed batches. Send binary files as multipart data. Keep the existing Markdown import contract, including evidence, FAQs and per-row retries. Show the original filename, type, size and result for each file.
- [x] Define per-format and batch limits in the portal, proxy and API. Enforce them on the server. Verify file contents against the declared type and extension, bound DOCX decompression and scan uploads before release. Reject malformed, encrypted or unsafe files with actionable errors. Keep unverified files inaccessible.
- [x] Implement the Markdown baseline with server-generated object keys, SHA-256, verified writes, idempotent retries and a maintenance command for abandoned objects. Keep file metadata and revision history in PostgreSQL.
- [x] Authorize every original download through the API using the current revision and access rules. Provide HR with a safe way to inspect the original. Keep buckets private and avoid exposing permanent object URLs. Preserve immediate loss of reader access after replacement or revocation.
- [x] Track extraction separately from publication (`DRAFT`, `APPROVED`, `REVOKED`) and existing index or removal jobs. Show PDF and DOCX uploads as `UPLOADED` and awaiting extraction. Keep Markdown review and publication available while the worker is offline.
- [x] Update the English API contracts, OpenAPI examples, Swagger UI checks and local setup instructions. Test with synthetic Vietnamese text PDFs, scanned PDFs, DOCX tables and Markdown. Record results and limits in `docs/reports/`.

## Handoff to Plan 06

05.5 supplies the verified original through the storage interface, together with its revision, media type and digest. [Plan 06](06-policy-indexing.md) handles extraction, OCR for scans and normalization to Markdown. Preserve PDF page numbers and DOCX heading or paragraph locations. HR reviews the extracted content against the original before approving a PDF or DOCX draft. Failed extraction must allow retry without creating another revision.

Only approved revisions proceed to citable sections, chunking, BGE-M3 embeddings and Qdrant. Recheck approval before indexing. Private drafts, research copies and reviewer notes stay outside the employee index. Revocation must work while the worker is offline.

## Acceptance criteria

- [x] Trace every exported clause to verified passages and every FAQ to its supporting clauses. Confirm that removing evidence, introducing a conflicting rule or changing a cited revision blocks affected content. Report zero unresolved conflicts and zero orphan references in the exported set.
- [x] Import the reviewed library and reconcile policy and FAQ counts against its own manifest. Revoke a supporting revision and verify its FAQ immediately disappears from lists, reads and old links.
- [x] Rebuild the 20 fixtures offline. In isolation, import the 500 synthetic guides twice without creating duplicate revisions or jobs. Verify that no test record enters the Company A library or its evaluation set.
- [x] Reimport identical content and metadata under the same revision and get the existing record with `200`. Change the content under that number and get `409`. An invalid file leaves no partial revision.
- [x] Give pickup guide `IT-001` two revisions. Revision 1 is employee-only through December 31, 2026. Revision 2 allows Hanoi invitees and employees from January 1, 2027. Verify both sides of the boundary. An, a Hanoi invitee, can see only the approved second revision in the applicable period.
- [x] Verify that another office or company cannot read restricted titles, previews or files, even with the same document code. Seed one section reference for the pickup guide so the access test can run without a parser. Open its citation as An, revoke revision 2 with indexing pending and confirm the same link now returns `404`.
- [x] Confirm that failed publication rolls back both the status change and its job. A successful retry records one change and one job. A stale HR edit cannot overwrite a newer decision.
- [x] On SeaweedFS, import the 34 reviewed Markdown files with 108 FAQs and the 500 synthetic originals in separate environments. Import each dataset twice, recreate the storage container and verify all digests and counts. Confirm legacy reads, private access and rollback using a populated migration fixture.
- [x] Upload a text PDF, scanned PDF, DOCX and Markdown file in one batch. Reopen each original after a storage restart and compare its digest with the input. Verify existing Markdown revisions and FAQ links still work.
- [x] Reject mismatched, corrupted and oversized files independently. Simulate a storage outage and a database rollback. Verify cleanup and retry without duplicate objects, revisions or jobs.
- [x] Verify PDF and DOCX drafts cannot be approved or indexed before extraction and review. Deny unauthorized original downloads across tenants and offices. Confirm revoked links stop working even with the worker offline.

**References** · [Q&A and documents](../specs/06-api-specification.md#questions) · [Database design](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Index policy documents](06-policy-indexing.md)
