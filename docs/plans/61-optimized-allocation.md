# Allocate slots jointly with OR-Tools

[Phase 6 · AI assistant and batch scheduling](README.md#assistant) · [Week 21](../specs/07-implementation-plan.md#week-21) · Estimated time · 6 hours

**Deliverable** · A comparison of OR-Tools and earliest-slot allocation.

**Prerequisites** · [Implement earliest-slot allocation](60-earliest-allocation.md)

**Suggested locations** · `services/api/app/modules/bookings/allocation/` · `services/api/tests/`

## Implementation steps

- [ ] Define variables for eligible person-slot pairs. Enforce one place per person, office matching, device supply and IT capacity.
- [ ] Optimize in order for people scheduled, total waiting minutes and changes from previous proposals. Record the time limit.
- [ ] Reject infeasible results with an independent validator. Compare two resource levels and test solver timeout.

## Acceptance criteria

- [ ] Schedule all three with full capacity and at most two without 11:00. Both methods must satisfy all hard constraints. On timeout, report that optimality remains unproven.

**References** · [Scheduling constraints](../specs/02-prd.md#batch-scheduling) · [Architecture](../specs/04-system-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Show proposed slots in the portal](62-allocation-portal.md)
