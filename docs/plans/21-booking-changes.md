# Reschedule and cancel bookings

[Phase 2 · Accounts, support tickets and device pickup](README.md#services) · [Week 8](../specs/07-implementation-plan.md#week-8) · Estimated time · 6 hours

**Deliverable** · Rescheduling and cancellation screens with tests before and at the start time.

**Prerequisites** · [Book a device in one transaction](20-booking-confirmation.md)

**Suggested locations** · `services/api/app/modules/bookings/` · `services/api/app/modules/onboarding/` · `apps/portal/src/features/bookings/` · `tests/integration/`

## Implementation steps

- [ ] Exclude the booking being changed from calculations. Lock both slots in a fixed order. Release the original device only after finding a valid alternative.
- [ ] Require confirmation before the appointment and verify that handover has not occurred. Reuse the key on retries.
- [ ] Prevent HR from moving welcome appointments over existing bookings. Reload stale versions and show the active booking after errors.

`PATCH /me/bookings/{booking_id}` preserves the booking code. `POST /me/bookings/{booking_id}/cancel` accepts cancellation only before the start and before handover.

## Acceptance criteria

- [ ] Try switching to a newly full slot, then cancel the original twice. Release the device and place only once.

**References** · [Device pickup](../specs/06-api-specification.md#device-pickup) · [Database design](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Let IT confirm device handover](22-device-handover.md)
