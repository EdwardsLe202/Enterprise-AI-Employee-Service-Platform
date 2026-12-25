# Split data by time

[Phase 5 · First response time prediction](README.md#forecasting) · [Week 15](../specs/07-implementation-plan.md#week-15) · Estimated time · 6 hours

**Deliverable** · Three datasets with cutoffs, sample counts and leakage checks.

**Prerequisites** · [Calculate actual response times](42-response-labels.md)

**Suggested locations** · `ml/datasets/splits/` · `ml/tests/`

## Implementation steps

- [ ] Sort tickets by opening time and choose two time boundaries. Keep all versions of a ticket in one split.
- [ ] Train only on replies known at the training cutoff. Reserve the last interval and restrict access during tuning.
- [ ] List input features. Remove information available only later, including closing time and final assignee. Check for overlapping tickets.

Aim for 60% training, 20% validation and 20% testing by opening time. Record actual ratios when ties must stay together.

## Acceptance criteria

- [ ] Test a ticket opened before cutoff but answered later. Exclude future replies from training.

**References** · [Prediction goals](../specs/02-prd.md#wait-time-prediction) · [Database design](../specs/05-database-design.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Build a historical baseline for each team](44-historical-quantiles.md)
