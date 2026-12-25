# Build load scenarios with Locust

[Phase 7 · Infrastructure, load testing and recovery](README.md#operations) · [Week 25](../specs/07-implementation-plan.md#week-25) · Estimated time · 6 hours

**Deliverable** · Load scenarios and raw results by load level.

**Prerequisites** · [Link alerts to logs](72-observability.md)

**Suggested locations** · `tests/load/` · `docs/reports/`

## Implementation steps

- [ ] Create Locust users with synthetic profiles and individual expected results. Separate web journeys from model-backed questions.
- [ ] Increase load in stages. Record warm-up and sustained load durations, error rates and service replica counts.
- [ ] Validate recipients, content and deadlines as well as HTTP codes. Set stop thresholds for resource exhaustion.

Test 5, 10 and 20 concurrent web sessions separately from 1, 2 and 4 concurrent chats. Record KEDA replica adjustments.

## Acceptance criteria

- [ ] Return an outdated time with HTTP 200. Count it as a failure. Report tasks per second and 95th percentile completion time.

**References** · [Project evidence](../specs/02-prd.md#scoring) · [Architecture](../specs/04-system-architecture.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Measure reliability and cost](74-reliability-cost.md)
