# Manage device inventory for IT

[Phase 2 · Accounts, support tickets and device pickup](README.md#services) · [Week 7](../specs/07-implementation-plan.md#week-7) · Estimated time · 6 hours

**Deliverable** · A page for managing batches, time slots and device inventory.

**Prerequisites** · [Build the HR onboarding screen](03-hr-onboarding.md) · [Prevent duplicate submissions and recover from network failures](16-safe-retries.md)

**Suggested locations** · `services/api/app/modules/inventory/` · `services/api/app/modules/bookings/` · `apps/portal/src/app/(workspace)/it/` · `apps/portal/src/features/inventory/`

## Implementation steps

- [ ] Create batches by office. Add people, availability windows and the device type each person needs.
- [ ] List inventory by status. Distinguish reserved devices from those handed over. Prevent arbitrary moves from reserved to maintenance.
- [ ] Let IT open non-overlapping slots with positive integer capacities. Seed reservations to test capacity reductions.

Use two slots at one office, one available laptop and one under maintenance. A laptop reserved in the earlier slot is unavailable in the later one.

## Acceptance criteria

- [ ] Try reducing capacity below the number booked. The server must refuse. Exclude devices under maintenance from available stock.

**References** · [Device pickup](../specs/06-api-specification.md#device-pickup) · [Database design](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Let An choose a pickup slot](19-available-slots.md)
