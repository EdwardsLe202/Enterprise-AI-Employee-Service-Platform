# Monitor model quality with Evidently

[Phase 5 · First response time prediction](README.md#forecasting) · [Week 18](../specs/07-implementation-plan.md#week-18) · Estimated time · 8 hours

**Deliverable** · A model monitoring report and worker recovery record.

**Prerequisites** · [Index policy documents](06-policy-indexing.md) · [Suppress invalid predictions](52-prediction-fallback.md)

**Suggested locations** · `ml/monitoring/` · `services/worker/` · `docs/runbooks/`

## Implementation steps

- [ ] Use Evidently to track input quality, missingness, drift and prediction errors once actual responses arrive.
- [ ] Distinguish isolated bad batches from sustained deterioration. Record whether to fix the source, retain the current version or reevaluate.
- [ ] Stop the indexing worker, resume from a checkpoint and measure stabilization time. Verify that document sections remain unique.

## Acceptance criteria

- [ ] Test a bad batch and sustained drift. Document the response to each. After recovery each section must have exactly one result.

**References** · [Prediction goals](../specs/02-prd.md#wait-time-prediction) · [Database design](../specs/05-database-design.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Compare three retrieval methods on one document collection](54-retrieval-comparison.md)
