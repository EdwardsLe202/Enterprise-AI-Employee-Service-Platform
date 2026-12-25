# Prevent duplicate submissions and recover from network failures

[Phase 2 · Accounts, support tickets and device pickup](README.md#services) · [Week 6](../specs/07-implementation-plan.md#week-6) · Estimated time · 6 hours

**Deliverable** · A shared idempotency function, lookup API and concurrency tests.

**Prerequisites** · [Submit tickets from the form](15-ticket-submission.md)

**Suggested locations** · `services/api/app/shared/operations/` · `apps/portal/src/lib/` · `tests/integration/`

## Implementation steps

- [ ] Scope keys by tenant, actor and operation. Compare the target, version and confirmed payload.
- [ ] Check permissions before looking up prior results and look them up before comparing current versions. Distinguish pending, unknown, saved and misused keys.
- [ ] Retain the key across retries. Simulate disconnection immediately after commit, payload edits and revoked access before lookup.

Look up the operation with `POST /operations/lookup` and the original key. Test before a transaction becomes visible, after completion and just after access is revoked.

## Acceptance criteria

- [ ] Submit twice concurrently, disconnect after commit and reuse the key with different content. Expect one ticket and a conflict for the changed payload.

**References** · [Retry rules](../specs/06-api-specification.md#conventions) · [Database design](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Build the HR and IT support queues](17-support-queue.md)
