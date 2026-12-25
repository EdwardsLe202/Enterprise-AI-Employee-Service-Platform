# Automate environment provisioning and teardown

[Phase 7 · Infrastructure, load testing and recovery](README.md#operations) · [Week 23](../specs/07-implementation-plan.md#week-23) · Estimated time · 6 hours

**Deliverable** · Infrastructure configuration and instructions for provisioning, drift correction and teardown.

**Prerequisites** · [Package each service](66-service-packaging.md)

**Suggested locations** · `infra/terraform/` · `infra/ansible/` · `docs/runbooks/`

## Implementation steps

- [ ] List resources, test environment, spending cap and teardown time. Without a budget, verify locally only.
- [ ] Manage resources with Terraform and configure required machines with Ansible. Compare planned changes with resources in the target environment.
- [ ] Rehearse drift detection and recovery. Document teardown with scope checks and a final inventory.

## Acceptance criteria

- [ ] Change one setting in an isolated environment. Detect and correct drift, then rerun to verify no unexpected changes remain.

**References** · [Project evidence](../specs/02-prd.md#scoring) · [Architecture](../specs/04-system-architecture.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Restore the selected model](68-model-restore.md)
