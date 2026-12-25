# Book a device in one transaction

[Phase 2 · Accounts, support tickets and device pickup](README.md#services) · [Week 7](../specs/07-implementation-plan.md#week-7) · Estimated time · 8 hours

**Deliverable** · A booking API and results from two sessions competing for capacity.

**Prerequisites** · [Prevent duplicate submissions and recover from network failures](16-safe-retries.md) · [Let An choose a pickup slot](19-available-slots.md)

**Suggested locations** · `services/api/app/modules/bookings/` · `services/api/app/modules/inventory/` · `apps/portal/src/features/bookings/` · `tests/integration/`

## Implementation steps

- [ ] Use an idempotency key at confirmation. Lock the person, schedule, slot and device in a stable order. Recheck versions and eligibility inside the transaction.
- [ ] Save the booking, attempt and event on success. Record a separate failed attempt when full. Exclude permission errors and schedule conflicts from capacity failures.
- [ ] Display the booking code after commit. Test concurrency with one remaining place and separately with one remaining device.

`POST /me/bookings` returns 201 for a booking. When full, return 409 and record one attempt without creating a booking or reserving a device.

## Acceptance criteria

- [ ] Book the last place from two independent sessions. Only one gets a code. Show alternatives to the other. Retrying the rejected request with the same key must not create another attempt.

**References** · [Device pickup](../specs/06-api-specification.md#device-pickup) · [Database design](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Reschedule and cancel bookings](21-booking-changes.md)
