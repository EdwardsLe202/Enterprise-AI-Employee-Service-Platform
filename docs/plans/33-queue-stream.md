# Count queued tickets with Flink

[Phase 4 · Data and reporting](README.md#data) · [Week 12](../specs/07-implementation-plan.md#week-12) · Estimated time · 6 hours

**Deliverable** · A stream of queue depth updates for each team and tests for out-of-order events.

**Prerequisites** · [Publish changes to Kafka](32-event-delivery.md)

**Suggested locations** · `data-platform/streaming/queues/` · `tests/integration/`

## Implementation steps

- [ ] Keep each ticket's team, status and latest version in Flink. Ignore duplicates and stale versions.
- [ ] Compute queue changes from before and after states. Transferring an answered ticket must not increase the new team's queue.
- [ ] On version gaps, mark the team's data incomplete and reconcile against history. Never hide errors by clamping negative counts to zero.

Deliver versions 1, 3, 2 and then 3 again. Report incomplete data while version 2 is missing.

## Acceptance criteria

- [ ] Start with three tickets in the IT queue and two in HR. Open an IT ticket (4, 2), transfer it to HR (3, 3), replay the transfer (3, 3) and cancel the ticket (3, 2).

**References** · [Queue counting rules](../specs/02-prd.md#reports) · [Database design](../specs/05-database-design.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Detect repeated booking failures when slots are full](34-capacity-alerts.md)
