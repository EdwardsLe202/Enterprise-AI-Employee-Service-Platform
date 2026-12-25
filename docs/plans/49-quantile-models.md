# Compare two LightGBM configurations with the historical baseline

[Phase 5 · First response time prediction](README.md#forecasting) · [Week 17](../specs/07-implementation-plan.md#week-17) · Estimated time · 6 hours

**Deliverable** · A comparison of two configurations against historical quantiles.

**Prerequisites** · [Build a reproducible training pipeline](48-training-pipeline.md)

**Suggested locations** · `ml/training/response_time/` · `ml/evaluation/`

## Implementation steps

- [ ] Train each LightGBM configuration for quantiles 0.5 and 0.9 on the same data.
- [ ] Compare P50 mean absolute error, pinball loss per quantile and the fraction of actual times at or below P90.
- [ ] Test peak hours, low-volume teams and P90 below P50 separately. Record suppressed predictions and cost.

Compare at least two LightGBM configurations against historical quantiles. For a well-calibrated model, about 90% of similar tickets receive a reply within P90.

## Acceptance criteria

- [ ] Evaluate on validation data including a peak period. Report excluded tickets and reasons separately. Leave the final set unopened.

**References** · [Prediction goals](../specs/02-prd.md#wait-time-prediction) · [Database design](../specs/05-database-design.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Select a candidate model](50-model-selection.md)
