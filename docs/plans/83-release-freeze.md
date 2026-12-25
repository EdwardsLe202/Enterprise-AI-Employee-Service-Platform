# Freeze the release for evaluation

[Phase 8 · Acceptance, evaluation and handover](README.md#handover) · [Week 28](../specs/07-implementation-plan.md#week-28) · Estimated time · 8 hours

**Deliverable** · A release for independent evaluation and a reproducibility manifest.

**Prerequisites** · [Rehearse rollback under load](77-release-rollback.md) · [Replay user journeys in the browser](80-browser-acceptance.md) · [Change one factor](82-controlled-improvement.md)

**Suggested locations** · `deploy/` · `docs/reports/`

## Implementation steps

- [ ] List application, migration, index, source, model and reproducible data versions.
- [ ] Distinguish cloud evidence from subsequent local changes. Keep final evaluation data separate from development.
- [ ] Rebuild from the manifest, test missing configuration and run sample cases. Freeze scoring criteria before opening the final set.

## Acceptance criteria

- [ ] Reproduce the selected build in a clean environment. Open the final test set only after reproducing sample results.

**References** · [Project evidence](../specs/02-prd.md#scoring) · [API acceptance tests](../specs/06-api-specification.md#acceptance-tests) · [Project structure](../specs/08-project-structure.md)

**Next** · [Evaluate the Vietnamese assistant](84-final-chat-evaluation.md)
