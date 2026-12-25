# Reconcile two sources with Trino

[Phase 4 · Data and reporting](README.md#data) · [Week 14](../specs/07-implementation-plan.md#week-14) · Estimated time · 6 hours

**Deliverable** · A discrepancy table and evidence of source tracing.

**Prerequisites** · [Schedule batch jobs with Airflow](39-batch-recovery.md)

**Suggested locations** · `data-platform/reconciliation/` · `docs/reports/`

## Implementation steps

- [ ] Query both sources through Trino using identical cutoffs, time zones, tenants and scope. Compare keys and totals.
- [ ] Separate missing records on either side from team and status mismatches. Block publication until discrepancies are explained.
- [ ] Connect sources, jobs and report tables in DataHub. Trace a faulty metric back to its input record.

## Acceptance criteria

- [ ] Omit a key deliberately. The previous report must remain available with its correct date. After correction both sources agree at cutoff.

**References** · [Queue counting rules](../specs/02-prd.md#reports) · [Database design](../specs/05-database-design.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Run a baseline with 100,000 original events](41-baseline-volume.md)
