# Let IT confirm device handover

[Phase 2 · Accounts, support tickets and device pickup](README.md#services) · [Week 8](../specs/07-implementation-plan.md#week-8) · Estimated time · 6 hours

**Deliverable** · Handover and return history with a duplicate handover test.

**Prerequisites** · [Build the line manager's page](04-manager-tasks.md) · [Reschedule and cancel bookings](21-booking-changes.md)

**Suggested locations** · `services/api/app/modules/inventory/` · `services/api/app/modules/bookings/` · `apps/portal/src/app/(workspace)/devices/` · `apps/portal/src/features/inventory/` · `apps/portal/src/features/onboarding/`

## Implementation steps

- [ ] Limit the IT view to people and devices at the selected office. Verify booking code, version and device before confirmation.
- [ ] Update the booking, handover record and pickup task atomically. A completed handover still counts against the capacity of that time slot.
- [ ] Show only active assignments on the devices page. Create a fresh record when reissuing a returned device and retain history.

After `POST /it/bookings/{booking_id}/handover`, `GET /me/devices` must return the correct assignment. Remove the old assignment from the list after return.

## Acceptance criteria

- [ ] Follow the [device pickup workflow](../specs/06-api-specification.md#device-pickup). An cannot mark a device as handed over. A laptop cannot have two current holders.

**References** · [Device pickup](../specs/06-api-specification.md#device-pickup) · [Database design](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Package the 160-hour release](23-local-release.md)
