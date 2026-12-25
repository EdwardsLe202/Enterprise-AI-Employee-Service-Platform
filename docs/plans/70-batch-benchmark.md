# Compare two data volumes

[Phase 7 · Infrastructure, load testing and recovery](README.md#operations) · [Week 24](../specs/07-implementation-plan.md#week-24) · Estimated time · 6 hours

**Deliverable** · A processing capacity report by dataset size.

**Prerequisites** · [Prepare one million events](69-large-event-fixtures.md)

**Suggested locations** · `tests/load/` · `docs/reports/`

## Implementation steps

- [ ] Use identical job versions, hardware and partitioning. Record warm-ups separately.
- [ ] Measure time, memory, data read and written, cost and rejected rows for each run. Retain failed runs.
- [ ] Reconcile output quality before comparing speed. If only one size is feasible, report observations for that size alone.

Aim for one warm-up and three measured runs per size. Give actual counts when lower and avoid extrapolating unmeasured results.

## Acceptance criteria

- [ ] Verify row counts, keys, team totals and end-of-day reports. Include duration, storage, memory, cost and rejected batches.

**References** · [Project evidence](../specs/02-prd.md#scoring) · [Architecture](../specs/04-system-architecture.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Test recovery from interruptions](71-pipeline-restart.md)
