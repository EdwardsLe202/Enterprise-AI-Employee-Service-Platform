# Prepare one million events

[Phase 7 · Infrastructure, load testing and recovery](README.md#operations) · [Week 24](../specs/07-implementation-plan.md#week-24) · Estimated time · 6 hours

**Deliverable** · Actual dataset sizes and a generator configuration for the larger run.

**Prerequisites** · [Run a baseline with 100,000 original events](41-baseline-volume.md)

**Suggested locations** · `fixtures/events/` · `tests/load/`

## Implementation steps

- [ ] Estimate input, scratch and rerun storage from the smaller dataset.
- [ ] Configure one million events with peak periods, reproducible proportions and parameters. Store replay files separately.
- [ ] Check key counts, size, distribution and resource limits. Report explicitly if testing stops at the smaller dataset.

Scale from 100,000 to 1,000,000 events only after reconciling the smaller set and confirming capacity for one rerun.

## Acceptance criteria

- [ ] Count original events, unique people and distinct tickets before running. Exclude replays from the original volume.

**References** · [Project evidence](../specs/02-prd.md#scoring) · [Architecture](../specs/04-system-architecture.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Compare two data volumes](70-batch-benchmark.md)
