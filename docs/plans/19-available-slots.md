# Let An choose a pickup slot

[Phase 2 · Accounts, support tickets and device pickup](README.md#services) · [Week 7](../specs/07-implementation-plan.md#week-7) · Estimated time · 6 hours

**Deliverable** · A slot picker and a table of schedule conflict tests.

**Prerequisites** · [Manage device inventory for IT](18-device-inventory.md)

**Suggested locations** · `services/api/app/modules/bookings/` · `apps/portal/src/app/(workspace)/bookings/` · `apps/portal/src/features/bookings/`

## Implementation steps

- [ ] Find the requester's batch. Filter by date, availability and mandatory appointments. Allow intervals that touch only at an endpoint.
- [ ] Deduct confirmed bookings and account for devices reserved across all slots. Sort chronologically and return each slot's version.
- [ ] Show details before confirmation. If full, offer another day or a draft question for IT. Dismissing a selection only closes the screen.

Call `GET /me/batches/{batch_id}/slots`. Store `slot_version` from the selected slot's `version` and send it when An confirms in the next plan.

## Acceptance criteria

- [ ] With a 09:00–09:30 welcome appointment, exclude 09:15 and allow 09:30. Dismissing the selection must reserve nothing.

**References** · [Device pickup](../specs/06-api-specification.md#device-pickup) · [Database design](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Book a device in one transaction](20-booking-confirmation.md)
