# Check feature consistency for at least 100 cases

[Phase 5 · First response time prediction](README.md#forecasting) · [Week 16](../specs/07-implementation-plan.md#week-16) · Estimated time · 8 hours

**Deliverable** · A per-ticket comparison and a decision on whether the data is usable.

**Prerequisites** · [Split data by time](43-time-split.md) · [Capture features just before ticket creation](46-ticket-features.md)

**Suggested locations** · `ml/evaluation/` · `tests/integration/` · `docs/reports/`

## Implementation steps

- [ ] Choose at least 100 tickets across teams, including delayed data, outages and transfers.
- [ ] Rebuild queue depth from history known at read time. Check that the completeness cutoff precedes or equals availability, read and creation times.
- [ ] Join results by ticket. Separate ordering, lag and scope discrepancies. Exclude unexplained data from training.

## Acceptance criteria

- [ ] Investigate every discrepancy. Never train on features learned after ticket creation. Keep predictions hidden while discrepancies remain unexplained.

**References** · [Prediction goals](../specs/02-prd.md#wait-time-prediction) · [Database design](../specs/05-database-design.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Build a reproducible training pipeline](48-training-pipeline.md)
