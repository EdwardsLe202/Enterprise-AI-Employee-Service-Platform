# Publish Flink queue counts to Redis through Feast

[Phase 5 · First response time prediction](README.md#forecasting) · [Week 16](../specs/07-implementation-plan.md#week-16) · Estimated time · 6 hours

**Deliverable** · A source of live queue depth data and a history of snapshots for reconciliation.

**Prerequisites** · [Count queued tickets with Flink](33-queue-stream.md) · [Reconcile two sources with Trino](40-data-reconciliation.md)

**Suggested locations** · `ml/features/online/` · `data-platform/streaming/queues/`

## Implementation steps

- [ ] Create `queue_snapshots` with queue depth, completeness cutoff, availability time and completeness status.
- [ ] Define tenant and team keys in Feast. Publish Flink data to Redis and prevent stale overwrites.
- [ ] Compare online reads with PostgreSQL. Simulate an unchanged queue and a disconnected stream.

## Acceptance criteria

- [ ] Leave a team’s queue unchanged for one hour. Data remains fresh if processing is complete through the present.

**References** · [Prediction goals](../specs/02-prd.md#wait-time-prediction) · [Database design](../specs/05-database-design.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Capture features just before ticket creation](46-ticket-features.md)
