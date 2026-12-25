# Rehearse rollback under load

[Phase 7 · Infrastructure, load testing and recovery](README.md#operations) · [Week 26](../specs/07-implementation-plan.md#week-26) · Estimated time · 8 hours

**Deliverable** · A rollback video, recovery report and final costs.

**Prerequisites** · [Restore the selected model](68-model-restore.md) · [Test recovery from interruptions](71-pipeline-restart.md) · [Measure reliability and cost](74-reliability-cost.md) · [Verify deployment artifacts](76-artifact-verification.md)

**Suggested locations** · `deploy/` · `tests/load/` · `docs/runbooks/`

## Implementation steps

- [ ] Prepare a test profile with the correct 09:00 appointment, a newly revoked permission and a recently submitted ticket. Record the baseline.
- [ ] Route part of test traffic to a build returning the wrong time. Use content checks to halt expansion and automatically restore a compatible package.
- [ ] Compare data before and after. Measure detection and recovery times and count affected requests. Inventory and remove test resources after saving evidence.

## Acceptance criteria

- [ ] Follow the [recovery flow](../specs/03-diagram-flow.md). Verify 09:00, continued denial of revoked access and preservation of the new ticket. Record recovery time, affected requests and cost. Remove billable resources afterward.

**References** · [Project evidence](../specs/02-prd.md#scoring) · [Architecture](../specs/04-system-architecture.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Test the authorization matrix](78-authorization-matrix.md)
