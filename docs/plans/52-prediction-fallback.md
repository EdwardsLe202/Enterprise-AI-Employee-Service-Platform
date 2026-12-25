# Suppress invalid predictions

[Phase 5 · First response time prediction](README.md#forecasting) · [Week 18](../specs/07-implementation-plan.md#week-18) · Estimated time · 6 hours

**Deliverable** · Freshness tests and a UI that handles missing estimates.

**Prerequisites** · [Connect FastAPI to KServe](51-prediction-service.md)

**Suggested locations** · `services/api/app/modules/predictions/` · `apps/portal/src/features/tickets/` · `tests/integration/`

## Implementation steps

- [ ] Measure lag at feature read time. Distinguish pending results, incomplete data and service errors.
- [ ] Reject nonfinite, negative or misordered quantiles. Keep simulated results out of production.
- [ ] Recheck status when viewing a ticket. Hide predictions immediately upon response, cancellation or closure.

Suppress predictions if lag exceeds 60 seconds or freshness is unknown. Check `0 ≤ P50 ≤ P90` before display.

## Acceptance criteria

- [ ] Test 59, 60 and 61 seconds. The first two qualify. Hide the last and remove estimates after IT replies.

**References** · [Prediction goals](../specs/02-prd.md#wait-time-prediction) · [Database design](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Monitor model quality with Evidently](53-model-monitoring.md)
