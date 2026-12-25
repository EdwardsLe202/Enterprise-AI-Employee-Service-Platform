# Count people without bookings

[Phase 4 · Data and reporting](README.md#data) · [Week 13](../specs/07-implementation-plan.md#week-13) · Estimated time · 8 hours

**Deliverable** · A daily report of people without bookings.

**Prerequisites** · [Detect repeated booking failures when slots are full](34-capacity-alerts.md) · [Organize historical storage](36-historical-storage.md) · [Track department history](37-department-history.md)

**Suggested locations** · `data-platform/batch/bookings/` · `services/api/app/modules/reports/` · `apps/portal/src/features/reports/`

## Implementation steps

- [ ] List distinct people per batch who encountered full slots. Use the next local midnight at the office as an exclusive cutoff.
- [ ] Reconstruct the latest booking before cutoff in version order. Exclude people with active bookings or completed pickups from the support list.
- [ ] Return team totals and the actual data date through the batch reporting API. Test repeated failures and cancellations before cutoff.

If five people encountered full slots and two have bookings, `GET /reports/batches/{batch_id}/unbooked` returns three people still awaiting bookings.

## Acceptance criteria

- [ ] Verify that five affected people minus two valid bookings leaves three. A successful booking the next day must not change yesterday's report.

**References** · [Queue counting rules](../specs/02-prd.md#reports) · [Database design](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Schedule batch jobs with Airflow](39-batch-recovery.md)
