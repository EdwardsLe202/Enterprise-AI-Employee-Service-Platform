# Restore the selected model

[Phase 7 · Infrastructure, load testing and recovery](README.md#operations) · [Week 23](../specs/07-implementation-plan.md#week-23) · Estimated time · 8 hours

**Deliverable** · A model restoration record for the verified environment.

**Prerequisites** · [Select a candidate model](50-model-selection.md) · [Automate environment provisioning and teardown](67-infrastructure-lifecycle.md)

**Suggested locations** · `ml/serving/` · `deploy/kserve/` · `tests/integration/` · `docs/runbooks/`

## Implementation steps

- [ ] Package the model version with feature schema, settings and sample inputs with expected outputs.
- [ ] Reload from the selected store in a clean environment and check versions before serving. Report GCS and local results separately.
- [ ] Compare sample responses with originals, test missing files, record recovery time and cost and inventory active resources.

## Acceptance criteria

- [ ] Use identical inputs before and after restoration. Compare results, time and cost. Release unused resources and list those remaining.

**References** · [Project evidence](../specs/02-prd.md#scoring) · [Architecture](../specs/04-system-architecture.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Prepare one million events](69-large-event-fixtures.md)
