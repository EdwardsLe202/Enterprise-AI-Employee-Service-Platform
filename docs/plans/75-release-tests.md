# Automate pre-release tests

[Phase 7 · Infrastructure, load testing and recovery](README.md#operations) · [Week 26](../specs/07-implementation-plan.md#week-26) · Estimated time · 6 hours

**Deliverable** · An automated test workflow and an example of a blocked release.

**Prerequisites** · [Verify installation outcomes before closing tickets](29-software-release.md) · [Test unauthorized actions](59-agent-permissions.md) · [Package each service](66-service-packaging.md)

**Suggested locations** · `.github/workflows/` · `scripts/check.sh` · `tests/`

## Implementation steps

- [ ] Extend `.github/workflows/ci.yml` from [week one](00-project-bootstrap.md). Keep quick checks on every PR. Add integration and recovery tests before release.
- [ ] Provision a clean environment in GitHub Actions to test API, data and UI integration.
- [ ] Run deadline boundaries, concurrent requests and revoked access cases separately. Use a simulated clock for reproducibility.
- [ ] Test schema upgrades and the previous release's ability to read new data. Block deployment on any mandatory check failure.

Test 5, 6 and 7 calls, the 15-second deadline and times just before, at and after 168 hours of approval. A single authorization violation must block release.

## Acceptance criteria

- [ ] Inject a deliberate fault on a test branch. The workflow must stop before release and identify the failing scenario.

**References** · [Project evidence](../specs/02-prd.md#scoring) · [Architecture](../specs/04-system-architecture.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Verify deployment artifacts](76-artifact-verification.md)
