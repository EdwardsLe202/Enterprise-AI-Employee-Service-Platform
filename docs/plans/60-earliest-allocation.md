# Implement earliest-slot allocation

[Phase 6 · AI assistant and batch scheduling](README.md#assistant) · [Week 21](../specs/07-implementation-plan.md#week-21) · Estimated time · 6 hours

**Deliverable** · A baseline algorithm and fixed shared inputs.

**Prerequisites** · [Book a device in one transaction](20-booking-confirmation.md) · [Reschedule and cancel bookings](21-booking-changes.md)

**Suggested locations** · `services/api/app/modules/bookings/allocation/` · `fixtures/allocation/`

## Implementation steps

- [ ] Create a separate dataset for An, Bình and Chi with slots at 09:00, 10:00 and 11:00. Fix participant order and resources.
- [ ] Precompute eligibility using the booking validator. Subtract existing bookings and exclude unavailable devices.
- [ ] Assign each person the earliest eligible slot in turn. Log reasons for missing assignments and minutes waited. Leave confirmed bookings untouched.

An is free at 09:00 or 10:00, Bình only at 09:00 and Chi at 10:00 or 11:00. Each slot has one place. Mandatory appointments have already been excluded.

## Acceptance criteria

- [ ] Use the [three-person test](../specs/02-prd.md#batch-scheduling) separately from week 1 welcome appointments. Sequential allocation schedules two of three people despite the unused 11:00 slot.

**References** · [Scheduling constraints](../specs/02-prd.md#batch-scheduling) · [Architecture](../specs/04-system-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Allocate slots jointly with OR-Tools](61-optimized-allocation.md)
