# Measure reliability and cost

[Phase 7 · Infrastructure, load testing and recovery](README.md#operations) · [Week 25](../specs/07-implementation-plan.md#week-25) · Estimated time · 8 hours

**Deliverable** · Reliability metrics and cost per correctly completed task.

**Prerequisites** · [Build load scenarios with Locust](73-service-load.md)

**Suggested locations** · `tests/load/` · `docs/reports/`

## Implementation steps

- [ ] Group retries under the original task when counting correct completions. Track valid requests and errors by cause separately.
- [ ] Compute throughput, p95, accuracy and cost including retries. Report observation duration and sample size.
- [ ] Verify by hand on a small sample, including zero completions. Make a release recommendation.

## Acceptance criteria

- [ ] Target 99.9%, allowing at most 10 errors in 10,000 attempts. Report actual sample size if smaller. If none succeed, mark cost per successful task undefined.

**References** · [Project evidence](../specs/02-prd.md#scoring) · [Architecture](../specs/04-system-architecture.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Automate pre-release tests](75-release-tests.md)
