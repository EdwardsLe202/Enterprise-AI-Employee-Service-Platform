# Detect repeated booking failures when slots are full

[Phase 4 · Data and reporting](README.md#data) · [Week 12](../specs/07-implementation-plan.md#week-12) · Estimated time · 6 hours

**Deliverable** · A stream detecting repeated capacity failures and test timestamps.

**Prerequisites** · [Publish changes to Kafka](32-event-delivery.md)

**Suggested locations** · `data-platform/streaming/bookings/` · `tests/integration/`

## Implementation steps

- [ ] Use event time to pair failures by tenant, employee and office. Deduplicate by event ID.
- [ ] Reset the sequence on successful booking or rescheduling. Cancellation is not a capacity failure.
- [ ] Emit one suggestion per pair and retain excessively late events for reconciliation. Test just before, at and after ten minutes.

Two rejections exactly ten minutes apart qualify. Ten minutes and one second is too long.

## Acceptance criteria

- [ ] Use a failure at 09:30, replay at 09:31 and new failure at 09:40. Only 09:40 triggers a suggestion. A successful booking at 09:35 prevents it. Never submit a ticket automatically.

**References** · [Queue counting rules](../specs/02-prd.md#reports) · [Database design](../specs/05-database-design.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Display live metrics in the portal](35-queue-dashboard.md)
