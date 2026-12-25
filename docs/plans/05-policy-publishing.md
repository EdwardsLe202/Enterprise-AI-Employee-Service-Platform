# Build the HR policy library

[Phase 1 · Setup, sign-in and information lookup](README.md#foundation) · [Week 2](../specs/07-implementation-plan.md#week-2) · Estimated time · 8 hours

**Deliverable** · A library of 20 guides with approval and revocation history.

**Prerequisites** · [Build the HR onboarding screen](03-hr-onboarding.md)

**Suggested locations** · `services/api/app/modules/documents/` · `apps/portal/src/app/(workspace)/hr/documents/` · `apps/portal/src/features/documents/`

## Implementation steps

- [ ] When HR approves or revokes a revision, record pending work in the same transaction. Show indexing as pending until the worker is available.
- [ ] Set file limits and store originals outside public directories. Create records for documents, revisions, sections and audiences.
- [ ] Compute a content digest. Check revision number, effective dates and audience before HR approval.
- [ ] List revisions, add a revoke button and queue index updates. Test identical titles across tenants.

Create 20 sample documents. Give one guide two revisions, one for employees only and one that invitees can also read.

## Acceptance criteria

- [ ] Import the same revision twice. Only one takes effect. Reject different content with the same revision number. An sees only approved documents for the correct audience.

**References** · [Q&A and documents](../specs/06-api-specification.md#questions) · [Database design](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Index policy documents](06-policy-indexing.md)
