# Track department history

[Phase 4 · Data and reporting](README.md#data) · [Week 13](../specs/07-implementation-plan.md#week-13) · Estimated time · 6 hours

**Deliverable** · A department history table and a cross-day transfer test.

**Prerequisites** · [Organize historical storage](36-historical-storage.md)

**Suggested locations** · `data-platform/batch/assignments/` · `tests/integration/`

## Implementation steps

- [ ] Store each assignment's effective interval and recording time. Prevent overlaps.
- [ ] For late changes, split the affected interval while preserving surrounding boundaries.
- [ ] Join by tenant, employee and event time. Compare reports before and after late updates.

## Acceptance criteria

- [ ] An transfers on the 15th. An event from the 14th arriving on the 16th still belongs to the old team.

**References** · [Queue counting rules](../specs/02-prd.md#reports) · [Database design](../specs/05-database-design.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Count people without bookings](38-unbooked-report.md)
