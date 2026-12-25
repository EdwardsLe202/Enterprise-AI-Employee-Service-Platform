# Show proposed slots in the portal

[Phase 6 · AI assistant and batch scheduling](README.md#assistant) · [Week 21](../specs/07-implementation-plan.md#week-21) · Estimated time · 8 hours

**Deliverable** · A batch results screen and individual confirmation flow.

**Prerequisites** · [Allocate slots jointly with OR-Tools](61-optimized-allocation.md) · [Let IT confirm device handover](22-device-handover.md)

**Suggested locations** · `services/api/app/modules/bookings/allocation/` · `apps/portal/src/app/(workspace)/it/` · `apps/portal/src/app/(workspace)/bookings/` · `apps/portal/src/features/bookings/`

## Implementation steps

- [ ] Save runs, input references, individual results and reasons for missing slots. Allow either algorithm on identical inputs.
- [ ] Build an IT comparison page and a personal suggestion page. Exclude other people's names from An's response.
- [ ] Connect confirmation to the existing booking API. Recheck both slot and device. Never change confirmed bookings automatically.

## Acceptance criteria

- [ ] Have Bình take the place after An views the proposal. Notify An of full capacity at confirmation. Viewing alone reserves no device.

**References** · [Scheduling constraints](../specs/02-prd.md#batch-scheduling) · [Architecture](../specs/04-system-architecture.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Prepare an independent question set](63-intent-dataset.md)
