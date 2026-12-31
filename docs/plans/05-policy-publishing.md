# Plan 05 · Prepare the policy dataset and build the HR library

[Phase 1 · Setup, sign-in and information lookup](README.md#foundation) · [Week 2](../specs/07-implementation-plan.md#week-2) · In progress

**Deliverable** · A reproducible Vietnamese policy dataset and an HR workspace for importing, previewing, approving, replacing and revoking guides. Keep the full history of each revision.

**Prerequisites** · [Build the HR onboarding screen](03-hr-onboarding.md)

**Estimate** · The original eight hours covered the small library prototype. Use the first 20 guides to measure preparation and review time before estimating the full dataset.

## Dataset scope

| Dataset | Size | Purpose |
|---|---|---|
| CI fixtures | 20 original Vietnamese guides | Run deterministic tests offline for one synthetic company with Hanoi and Ho Chi Minh City offices. Reuse selected codes and titles in a second company to test isolation. |
| Full dataset | At least 500 distinct guides, targeting 1,000 | Exercise bulk import, search, filtering and revision management at scale. Include the 20 fixtures in the total. Prepare inputs for later retrieval evaluation. |

Count each distinct guide once. Exclude additional revisions, translated copies, duplicate files and copies used for tenant isolation. Report counts by topic and source. Record any shortfall and its cause.

## 05.1 · Research and collect sources

- [x] Review [GitLab](https://handbook.gitlab.com/handbook/), [Clef](https://github.com/clef/handbook), [NovaGroup](https://novatorconnect.novagroup.vn/handbook) and [37signals](https://github.com/basecamp/handbook) as candidates. Check the terms for each source before downloading, adapting or redistributing it.
- [x] Track the source ID, publisher, URL, retrieval date, revision or digest, permitted uses, license link and attribution requirements in [sources.json](../../fixtures/documents/sources.json). Mark unclear sources as reference only and exclude their text from imports.
- [x] Add a [repeatable collector](../../scripts/documents/collect.py) for permitted sources. Record failures and support restarting a collection. Keep raw downloads outside Git and public storage. Exclude credentials, personal data and private material.

**Evidence** · [Source decisions, collection results and limits](../reports/policy-sources.md) · [Run and verify the collector](../../fixtures/documents/README.md)

Use these inputs to prepare original Vietnamese guides for Company A in 05.2. Keep the publishers and their terms attached to the source records. Company B uses separate synthetic policies for isolation tests.

## 05.2 · Prepare Vietnamese guides

- [ ] Cover onboarding, HR and leave, IT support, security, benefits, training, expenses, office operations, compliance, engineering and common employee questions. Use fictional company details and label synthetic guides.
- [ ] Clean permitted HTML and Markdown, remove navigation and boilerplate, and preserve headings, lists and tables in UTF-8 Markdown. Review Vietnamese wording and consistency across offices. Keep source references and required notices with adapted material.
- [ ] Remove exact duplicates by content digest and review near-duplicates. Check for empty bodies, missing headings, broken references and conflicting instructions before import.
- [ ] Build `manifest.json` with a stable document code, title, topic, language, revision, file path, digest, source IDs, effective dates and office–audience pairs. Record how to reproduce the dataset, including source versions and any random seeds.
- [ ] Keep the small synthetic set and its manifest under `fixtures/documents/`. Generate the full set and its validation report under local `artifacts/`. Provide separate commands for offline CI and full preparation.

## 05.3 · Implement storage, publishing and access checks

**Location** · `services/api/app/modules/documents/`

- [ ] Follow the [database design](../specs/05-database-design.md) for documents, revisions, audiences and section references. Store originals privately. Start with Markdown and document allowed formats and size limits before enabling other uploads.
- [ ] Use the same validation for one upload and bulk import. Derive the company from the authenticated context, verify HR office scope, compute the digest on the server and create drafts. Report created, unchanged, conflicting and invalid rows. Allow failed rows to be retried independently.
- [ ] Implement the [document APIs](../specs/06-api-specification.md#questions). Check the administrative `document_version` on edits. Keep the published `revision` distinct. Record who approved, replaced or revoked each revision and when. Prevent conflicting effective revisions for the same office and audience.
- [ ] Check company, office, audience, approval and effective dates on every list and read. Include the start date and exclude the end date. Reject revoked content immediately, including old links and queries for past dates.
- [ ] Save a pending indexing or removal job in the same PostgreSQL transaction as each publication change. Identify the company and revision. Show pending work until the worker processes it. Keep approval status separate from indexing status.
- [ ] Document the operations, examples, permissions, headers and errors in English. Verify `/openapi.json` and exercise Swagger UI at `/docs` with synthetic accounts.

## 05.4 · Build the HR workspace and test it

**Locations** · `apps/portal/src/app/(workspace)/hr/documents/` · `apps/portal/src/features/documents/`

- [ ] Add a role-scoped Vietnamese page at `/hr/documents`. Search by title or code, paginate results and filter by office, audience and publication status.
- [ ] Preview uploads safely, edit applicability, display import results and show revision history. Require confirmation for approval, replacement and revocation. On a stale edit, reload the current record before asking for confirmation again.
- [ ] Follow the [frontend conventions](../specs/09-frontend-architecture.md). Keep UI in `.tsx` and separate API calls, TanStack Query hooks, types and validation into `.ts` files.
- [ ] Test HR and invitee sessions, unauthorized direct URLs, concurrent edits and failed uploads. Save redacted screenshots, dataset counts, import results and limitations in `docs/reports/`.

## Handoff to Plan 06

Plan 05 normalizes sample files, previews originals and prepares the section schema and pending jobs. [Plan 06](06-policy-indexing.md) runs the worker, parses approved files into citable sections, preserves source locations, chunks text, computes BGE-M3 embeddings and writes to Qdrant. HR must be able to publish and revoke guides while the worker is offline.

## Acceptance criteria

- [ ] Rebuild the 20 fixtures offline. Run the full import separately with at least 500 distinct guides. Repeat it without creating duplicate revisions or jobs. Verify the counts against the manifest.
- [ ] Reimport identical content and metadata under the same revision and get the existing record with `200`. Change the content under that number and get `409`. An invalid file leaves no partial revision.
- [ ] Give pickup guide `IT-001` two revisions. Revision 1 is employee-only through December 31, 2026. Revision 2 allows Hanoi invitees and employees from January 1, 2027. Verify both sides of the boundary. An, a Hanoi invitee, can see only the approved second revision in the applicable period.
- [ ] Verify that another office or company cannot read restricted titles, previews or files, even with the same document code. Seed one section reference for the pickup guide so the access test can run without a parser. Open its citation as An, revoke revision 2 with indexing pending and confirm the same link now returns `404`.
- [ ] Confirm that failed publication rolls back both the status change and its job. A successful retry records one change and one job. A stale HR edit cannot overwrite a newer decision.

**References** · [Q&A and documents](../specs/06-api-specification.md#questions) · [Database design](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Index policy documents](06-policy-indexing.md)
