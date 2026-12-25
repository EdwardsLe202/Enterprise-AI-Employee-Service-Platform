# Evaluate forecasting and scheduling

[Phase 8 · Acceptance, evaluation and handover](README.md#handover) · [Week 29](../specs/07-implementation-plan.md#week-29) · Estimated time · 6 hours

**Deliverable** · Results for prediction accuracy and scheduling efficiency.

**Prerequisites** · [Select a candidate model](50-model-selection.md) · [Show proposed slots in the portal](62-allocation-portal.md) · [Freeze the release for evaluation](83-release-freeze.md)

**Suggested locations** · `ml/evaluation/` · `services/api/tests/` · `docs/reports/`

## Implementation steps

- [ ] Run the chosen model and baseline on the final chronological split with labels eligible at cutoff.
- [ ] Report errors, coverage, exclusions and synthetic data limitations. Report inference cost and latency separately.
- [ ] Compare allocation with the original method at full and reduced capacity. Test welcome appointment conflicts separately from the three-person fixture.

Use only the frozen final 20%. For scheduling, verify 2/3 versus 3/3 at full capacity and at most 2/3 without 11:00.

## Acceptance criteria

- [ ] Report errors by group and the fraction answered by P90. Report people scheduled, people waiting, waiting minutes, runtime and hard constraint violations. Accept only zero violations.

**References** · [Project evidence](../specs/02-prd.md#scoring) · [API acceptance tests](../specs/06-api-specification.md#acceptance-tests) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Compare with the manual process](86-user-study.md)
