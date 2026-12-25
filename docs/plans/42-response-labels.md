# Calculate actual response times

[Phase 5 · First response time prediction](README.md#forecasting) · [Week 15](../specs/07-implementation-plan.md#week-15) · Estimated time · 6 hours

**Deliverable** · A time-to-first-response table and counts of excluded tickets.

**Prerequisites** · [Build the HR and IT support queues](17-support-queue.md) · [Reconcile two sources with Trino](40-data-reconciliation.md)

**Suggested locations** · `ml/datasets/response_time/` · `ml/tests/`

## Implementation steps

- [ ] Select one row per ticket at cutoff. Extract opening and first public response timestamps from history.
- [ ] Compute waiting minutes. Separate cancelled, unanswered and invalid-time cases. Retain the original team after transfers.
- [ ] Manually check tickets with notes, automated messages, duplicate replies and lengthy approvals.

## Acceptance criteria

- [ ] Use the week 10 DBeaver ticket. The label must be two minutes. Never label unanswered tickets as zero minutes.

**References** · [Prediction goals](../specs/02-prd.md#wait-time-prediction) · [Database design](../specs/05-database-design.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Split data by time](43-time-split.md)
