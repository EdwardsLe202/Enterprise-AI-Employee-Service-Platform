# Run a baseline with 100,000 original events

[Phase 4 · Data and reporting](README.md#data) · [Week 14](../specs/07-implementation-plan.md#week-14) · Estimated time · 8 hours

**Deliverable** · A baseline load report for comparison in week 24.

**Prerequisites** · [Generate synthetic activity](30-event-fixtures.md) · [Reconcile two sources with Trino](40-data-reconciliation.md)

**Suggested locations** · `fixtures/events/` · `tests/load/` · `docs/reports/`

## Implementation steps

- [ ] Generate a fixed set of 100,000 original events. Record the distribution and unique counts of people, tickets and attempts.
- [ ] Run from ingestion to reporting. Log stage durations, raw and temporary storage, memory and retry counts.
- [ ] Compare outputs with expected results. Identify spare capacity and stop conditions before increasing load.

## Acceptance criteria

- [ ] Rerun on the same configuration. Scale up in week 24 only if results are correct and resources allow at least one rerun.

**References** · [Queue counting rules](../specs/02-prd.md#reports) · [Database design](../specs/05-database-design.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Calculate actual response times](42-response-labels.md)
