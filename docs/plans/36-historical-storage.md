# Organize historical storage

[Phase 4 · Data and reporting](README.md#data) · [Week 13](../specs/07-implementation-plan.md#week-13) · Estimated time · 6 hours

**Deliverable** · Three data layers and a batch quality report.

**Prerequisites** · [Publish changes to Kafka](32-event-delivery.md)

**Suggested locations** · `data-platform/batch/` · `data-platform/lakehouse/` · `data-platform/quality/` · `infra/lakehouse/`

## Implementation steps

- [ ] Define Iceberg schemas and daily partitions. Retain raw inputs for replay when processing changes.
- [ ] Build Spark jobs to normalize timestamps, validate keys, deduplicate replays and isolate invalid records with reasons.
- [ ] Aggregate by day and office. Verify that raw rows equal valid rows plus quarantined rows and duplicates.

## Acceptance criteria

- [ ] Test duplicates and missing required fields. Explain every rejected row and preserve the last good report when data fails validation.

**References** · [Queue counting rules](../specs/02-prd.md#reports) · [Database design](../specs/05-database-design.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Track department history](37-department-history.md)
