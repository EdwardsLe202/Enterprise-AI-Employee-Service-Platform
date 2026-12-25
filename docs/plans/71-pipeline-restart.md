# Test recovery from interruptions

[Phase 7 · Infrastructure, load testing and recovery](README.md#operations) · [Week 24](../specs/07-implementation-plan.md#week-24) · Estimated time · 8 hours

**Deliverable** · A data pipeline recovery scenario and before-and-after comparison.

**Prerequisites** · [Schedule batch jobs with Airflow](39-batch-recovery.md) · [Compare two data volumes](70-batch-benchmark.md)

**Suggested locations** · `tests/integration/` · `docs/runbooks/`

## Implementation steps

- [ ] Save reference results from an uninterrupted run. Choose an interruption point between ingestion and publication on test data.
- [ ] Stop one process, keep the acknowledged offset and restart. Check replay deduplication.
- [ ] Compare keys, queue totals, unbooked counts and unaffected days. Measure catch-up time.

## Acceptance criteria

- [ ] Counts of waiting tickets and people without bookings must match at the same cutoff. Record recovery time and number of events reread.

**References** · [Project evidence](../specs/02-prd.md#scoring) · [Architecture](../specs/04-system-architecture.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Link alerts to logs](72-observability.md)
