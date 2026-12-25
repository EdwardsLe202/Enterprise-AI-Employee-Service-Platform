# Package each service

[Phase 7 · Infrastructure, load testing and recovery](README.md#operations) · [Week 23](../specs/07-implementation-plan.md#week-23) · Estimated time · 6 hours

**Deliverable** · Reproducible deployment packages and permission tests.

**Prerequisites** · [Verify installation outcomes before closing tickets](29-software-release.md) · [Monitor model quality with Evidently](53-model-monitoring.md) · [Show proposed slots in the portal](62-allocation-portal.md) · [Run end-to-end conversation tests](65-chat-regression.md)

**Suggested locations** · `deploy/helm/` · `infra/` · `docs/runbooks/`

## Implementation steps

- [ ] Reuse the [bootstrap build settings](00-project-bootstrap.md). Build API and worker from the root and the portal from `apps/portal/`. Test release images without mounting local source or configuration files.
- [ ] Package the web app, API, worker and model service separately. Document versions, health endpoints and required settings.
- [ ] Configure Helm for the test environment. Give each service its own limited account. Keep secrets outside packages.
- [ ] Start on a clean cluster with fixtures. Use dummy secrets to check files, logs and build output for leaks.

## Acceptance criteria

- [ ] Run one authorized and one denied request. Insert a dummy secret in test configuration and confirm it never appears in Git, release artifacts or logs.

**References** · [Project evidence](../specs/02-prd.md#scoring) · [Architecture](../specs/04-system-architecture.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Automate environment provisioning and teardown](67-infrastructure-lifecycle.md)
