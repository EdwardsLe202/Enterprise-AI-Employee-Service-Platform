# Define the event contract

[Phase 4 · Data and reporting](README.md#data) · [Week 11](../specs/07-implementation-plan.md#week-11) · Estimated time · 6 hours

**Deliverable** · Valid and rejected sample events and transaction tests.

**Prerequisites** · [Book a device in one transaction](20-booking-confirmation.md) · [Verify installation outcomes before closing tickets](29-software-release.md) · [Generate synthetic activity](30-event-fixtures.md)

**Suggested locations** · `services/api/app/events/` · `packages/contracts/` · `tests/contracts/`

## Implementation steps

- [ ] Extend the indexing task contract package. Version sample events and test producers and consumers when fields change.
- [ ] Define the shared `outbox_events` structure and minimal payloads for tickets, bookings, attempts, approvals, profiles and documents.
- [ ] Separate schema version from object version. Check version order by tenant and object.
- [ ] Test ticket creation, transfer, cancellation and full slots. Verify a transaction cannot emit two events for one version.

## Acceptance criteria

- [ ] Inject a failure before commit. Rolled-back transactions emit nothing. A committed capacity failure still produces its own event without a booking.

**References** · [Queue counting rules](../specs/02-prd.md#reports) · [Database design](../specs/05-database-design.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Publish changes to Kafka](32-event-delivery.md)
