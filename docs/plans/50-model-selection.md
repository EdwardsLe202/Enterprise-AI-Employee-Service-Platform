# Select a candidate model

[Phase 5 · First response time prediction](README.md#forecasting) · [Week 17](../specs/07-implementation-plan.md#week-17) · Estimated time · 8 hours

**Deliverable** · A model selection decision and recovery procedure.

**Prerequisites** · [Compare two LightGBM configurations with the historical baseline](49-quantile-models.md)

**Suggested locations** · `ml/training/registry/` · `docs/reports/`

## Implementation steps

- [ ] Set quality, latency and cost thresholds and acceptable degradation for each key group in advance.
- [ ] Select a version using validation results. If retaining the historical method, record why and include fallback settings.
- [ ] Register the selected version with its input version and rollback instructions. Keep the deployed version unchanged if checks fail.

## Acceptance criteria

- [ ] Submit a deliberately inferior version. It must never replace the current model.

**References** · [Prediction goals](../specs/02-prd.md#wait-time-prediction) · [Database design](../specs/05-database-design.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Connect FastAPI to KServe](51-prediction-service.md)
