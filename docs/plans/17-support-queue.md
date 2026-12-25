# Build the HR and IT support queues

[Phase 2 · Accounts, support tickets and device pickup](README.md#services) · [Week 6](../specs/07-implementation-plan.md#week-6) · Estimated time · 8 hours

**Deliverable** · HR and IT support screens with change history.

**Prerequisites** · [Prevent duplicate submissions and recover from network failures](16-safe-retries.md)

**Suggested locations** · `services/api/app/modules/tickets/` · `apps/portal/src/app/(workspace)/support/` · `apps/portal/src/features/tickets/`

## Implementation steps

- [ ] List tickets by active team membership. Support claiming, private notes and transfers. Clear the old assignment on transfer.
- [ ] Distinguish requester messages, notes and public replies from the assignee. Lock the ticket before setting the first response time.
- [ ] Allow cancellation before a reply and closure afterward. Continue a closed case through a linked new ticket. Test simultaneous claims.

Create a ticket at 09:10, add a note at 09:11 and reply publicly at 09:12. The wait is two minutes even if An has not read the reply.

## Acceptance criteria

- [ ] Follow the [ticket workflow](../specs/06-api-specification.md#support). Notes do not count as replies. The old team loses access on transfer. When cancellation races with a reply, only one succeeds.

**References** · [Support tickets](../specs/06-api-specification.md#support) · [Database design](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Manage device inventory for IT](18-device-inventory.md)
