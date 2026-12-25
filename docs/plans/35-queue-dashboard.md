# Display live metrics in the portal

[Phase 4 · Data and reporting](README.md#data) · [Week 12](../specs/07-implementation-plan.md#week-12) · Estimated time · 8 hours

**Deliverable** · A queue dashboard and personalized support suggestions.

**Prerequisites** · [Count queued tickets with Flink](33-queue-stream.md) · [Detect repeated booking failures when slots are full](34-capacity-alerts.md)

**Suggested locations** · `services/api/app/modules/reports/` · `apps/portal/src/app/(workspace)/reports/` · `apps/portal/src/features/reports/` · `apps/portal/src/features/bookings/`

## Implementation steps

- [ ] Store each team's queue count, completeness cutoff and synchronization status. Include teams without tickets in the reconciliation baseline.
- [ ] Connect authorized reporting APIs to HR and IT pages. Explain incomplete data in place of a number.
- [ ] Show suggestions only to the intended person on the booking page. Contact opens an editable, unsent draft.

## Acceptance criteria

- [ ] Skip a version and then send an older event. Never show zero for unknown results. After reconciliation, each team total must match the source.

**References** · [Queue counting rules](../specs/02-prd.md#reports) · [Database design](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Organize historical storage](36-historical-storage.md)
