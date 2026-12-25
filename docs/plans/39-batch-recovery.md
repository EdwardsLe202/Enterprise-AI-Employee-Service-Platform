# Schedule batch jobs with Airflow

[Phase 4 · Data and reporting](README.md#data) · [Week 14](../specs/07-implementation-plan.md#week-14) · Estimated time · 6 hours

**Deliverable** · A backfill workflow and a single-day recovery guide.

**Prerequisites** · [Count people without bookings](38-unbooked-report.md)

**Suggested locations** · `data-platform/orchestration/` · `data-platform/quality/` · `docs/runbooks/`

## Implementation steps

- [ ] Schedule Airflow to take a run date, verify raw data, process, validate and publish in sequence.
- [ ] Stage output by date. Replace the target partition only after validating keys and totals.
- [ ] Add a single-day rerun command. Record run counts, errors and the last published version.

## Acceptance criteria

- [ ] Remove one test day and backfill twice. Totals and keys must remain stable and other days unchanged.

**References** · [Queue counting rules](../specs/02-prd.md#reports) · [Database design](../specs/05-database-design.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Reconcile two sources with Trino](40-data-reconciliation.md)
