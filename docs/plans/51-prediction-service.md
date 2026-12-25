# Connect FastAPI to KServe

[Phase 5 · First response time prediction](README.md#forecasting) · [Week 18](../specs/07-implementation-plan.md#week-18) · Estimated time · 6 hours

**Deliverable** · A prediction flow independent of ticket creation.

**Prerequisites** · [Capture features just before ticket creation](46-ticket-features.md) · [Select a candidate model](50-model-selection.md)

**Suggested locations** · `ml/serving/` · `deploy/kserve/` · `services/api/app/modules/predictions/`

## Implementation steps

- [ ] Deploy the selected model on KServe. Check input types and versions before inference.
- [ ] Call it after the ticket transaction commits. Store a valid result once per input and model version.
- [ ] Let the ticket page reload predictions. Label minutes from submission. Test an actual reply arriving before inference completes.

## Acceptance criteria

- [ ] Turn off KServe. An still gets a ticket number and status without an estimate.

**References** · [Prediction goals](../specs/02-prd.md#wait-time-prediction) · [Database design](../specs/05-database-design.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Suppress invalid predictions](52-prediction-fallback.md)
