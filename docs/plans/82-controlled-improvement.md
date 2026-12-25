# Change one factor

[Phase 8 · Acceptance, evaluation and handover](README.md#handover) · [Week 28](../specs/07-implementation-plan.md#week-28) · Estimated time · 6 hours

**Deliverable** · A decision to retain or discard the change, supported by measurements.

**Prerequisites** · [Prioritize one high-impact problem](81-improvement-priority.md)

**Suggested locations** · `evaluations/` · `tests/load/` · `docs/reports/`

## Implementation steps

- [ ] Freeze data, models, hardware and unrelated settings. Specify the only factor allowed to change.
- [ ] Run both versions in identical sample order. Compare regressions, corrections and refusals per question.
- [ ] Check permissions, latency, accuracy and cost. If optimization is skipped, retain the previous version and document limitations.

## Acceptance criteria

- [ ] Compare every question whose outcome changed. Revert if quality drops, access violations appear or costs exceed the agreed cap.

**References** · [Project evidence](../specs/02-prd.md#scoring) · [API acceptance tests](../specs/06-api-specification.md#acceptance-tests) · [Project structure](../specs/08-project-structure.md)

**Next** · [Freeze the release for evaluation](83-release-freeze.md)
