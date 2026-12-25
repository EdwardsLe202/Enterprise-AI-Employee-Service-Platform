# Build a reproducible training pipeline

[Phase 5 · First response time prediction](README.md#forecasting) · [Week 17](../specs/07-implementation-plan.md#week-17) · Estimated time · 6 hours

**Deliverable** · A repeatable training workflow and run records.

**Prerequisites** · [Build a historical baseline for each team](44-historical-quantiles.md) · [Check feature consistency for at least 100 cases](47-feature-audit.md)

**Suggested locations** · `ml/training/pipelines/` · `ml/features/` · `ml/evaluation/`

## Implementation steps

- [ ] Separate loading, validation, training and evaluation into Kubeflow tasks with explicit inputs and outputs.
- [ ] Log code and dataset versions, features, configuration, random seeds and resources in MLflow.
- [ ] Rerun on frozen data. Compare sample counts, fields and results with the initial run within published tolerances.

## Acceptance criteria

- [ ] Repeat with identical data and settings. Trace the resulting model back to the exact training set.

**References** · [Prediction goals](../specs/02-prd.md#wait-time-prediction) · [Database design](../specs/05-database-design.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Compare two LightGBM configurations with the historical baseline](49-quantile-models.md)
