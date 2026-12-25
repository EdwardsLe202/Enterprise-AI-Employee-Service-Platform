# Submit tickets from the form

[Phase 2 · Accounts, support tickets and device pickup](README.md#services) · [Week 6](../specs/07-implementation-plan.md#week-6) · Estimated time · 6 hours

**Deliverable** · A submission form, My Tickets page and transaction tests.

**Prerequisites** · [Draft tickets when information is missing](10-ticket-drafts.md) · [Let HR activate employee accounts](13-employee-activation.md)

**Suggested locations** · `services/api/app/modules/tickets/` · `apps/portal/src/app/(workspace)/tickets/` · `apps/portal/src/features/tickets/`

## Implementation steps

- [ ] Use `apps/portal/src/features/tickets/` for drafting and confirmation. Enable submission at this milestone and disable it when the session expires.
- [ ] Create office teams, active memberships, tickets, messages and history. Map draft selections to actual teams.
- [ ] Recheck content and permissions on confirmation. Save the original and current teams, question, initial version and event in one transaction.
- [ ] Connect the requester's list and detail pages. Support direct entry without chat. Valid invitees and account holders can both submit ordinary tickets.

`POST /tickets` creates a ticket in `WAITING` with an empty `first_response_at`. Verify it through `GET /me/tickets` after reloading.

## Acceptance criteria

- [ ] Disable the model. An can still fill out the form, submit a ticket and find it under **My Tickets**.

**References** · [Support tickets](../specs/06-api-specification.md#support) · [Database design](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Prevent duplicate submissions and recover from network failures](16-safe-retries.md)
