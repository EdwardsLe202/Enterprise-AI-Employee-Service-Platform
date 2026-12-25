# Verify deployment artifacts

[Phase 7 · Infrastructure, load testing and recovery](README.md#operations) · [Week 26](../specs/07-implementation-plan.md#week-26) · Estimated time · 6 hours

**Deliverable** · Deployment policies and evidence of invalid artifact rejection.

**Prerequisites** · [Automate pre-release tests](75-release-tests.md)

**Suggested locations** · `deploy/policies/` · `.github/workflows/`

## Implementation steps

- [ ] Bind each release to its tested image. List compatible configurations, models and data versions.
- [ ] Sign artifacts with Cosign. Configure Kyverno in the test environment to accept only artifacts from the selected source.
- [ ] Compare valid, unsigned and wrong-source artifacts. Record cluster decisions and the last known good release location.

## Acceptance criteria

- [ ] Try a valid package and one unsigned or incorrectly signed. Only the valid package may run in the test environment.

**References** · [Project evidence](../specs/02-prd.md#scoring) · [Architecture](../specs/04-system-architecture.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Rehearse rollback under load](77-release-rollback.md)
