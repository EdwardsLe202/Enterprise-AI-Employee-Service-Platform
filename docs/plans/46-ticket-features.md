# Capture features just before ticket creation

[Phase 5 · First response time prediction](README.md#forecasting) · [Week 16](../specs/07-implementation-plan.md#week-16) · Estimated time · 6 hours

**Deliverable** · An immutable feature snapshot per ticket.

**Prerequisites** · [Submit tickets from the form](15-ticket-submission.md) · [Publish Flink queue counts to Redis through Feast](45-online-queue.md)

**Suggested locations** · `services/api/app/modules/tickets/` · `services/api/app/modules/predictions/` · `ml/features/online/` · `tests/integration/`

## Implementation steps

- [ ] The API prediction module reads only published inputs through the agreed interface. Keep training code out of ticket creation.
- [ ] Read queue depth with a timeout immediately before creation. Use only the original receiving team's data.
- [ ] Store `ticket_features` with the ticket, including read time, source, queue depth, shift and data status. Leave missing values null.
- [ ] Test retries with the same key and team transfers. Never recapture inputs for an existing ticket.

Check the order of completeness cutoff, availability, read and creation times. Ignore updates arriving after the read.

## Acceptance criteria

- [ ] Start with three tickets. An increases the queue to four but An's feature remains three. A subsequent transfer must not change it.

**References** · [Prediction goals](../specs/02-prd.md#wait-time-prediction) · [Database design](../specs/05-database-design.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Check feature consistency for at least 100 cases](47-feature-audit.md)
