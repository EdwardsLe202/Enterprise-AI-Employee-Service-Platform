# Build a historical baseline for each team

[Phase 5 · First response time prediction](README.md#forecasting) · [Week 15](../specs/07-implementation-plan.md#week-15) · Estimated time · 8 hours

**Deliverable** · A P50 and P90 baseline table for model comparison.

**Prerequisites** · [Split data by time](43-time-split.md)

**Suggested locations** · `ml/training/baseline/` · `ml/evaluation/` · `docs/reports/`

## Implementation steps

- [ ] Fix the quantile method and document fallbacks for small groups and groups without history.
- [ ] Compute the median and 90th percentile by original team on training data. Never recompute using validation labels.
- [ ] On validation data report error in minutes, estimated deadline coverage and sample size by team.

## Acceptance criteria

- [ ] Check a small group of sorted wait times against hand calculations. Report each group's sample count.

**References** · [Prediction goals](../specs/02-prd.md#wait-time-prediction) · [Database design](../specs/05-database-design.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Publish Flink queue counts to Redis through Feast](45-online-queue.md)
