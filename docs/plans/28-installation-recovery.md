# Handle revocation during installation

[Phase 3 · Software approval](README.md#approvals) · [Week 10](../specs/07-implementation-plan.md#week-10) · Estimated time · 6 hours

**Deliverable** · Two recovery flows with evidence of who performed each step.

**Prerequisites** · [Record each IT installation attempt](27-installation-attempts.md)

**Suggested locations** · `services/api/app/modules/software_requests/` · `services/api/app/modules/approvals/` · `apps/portal/src/app/(workspace)/security/` · `apps/portal/src/app/(workspace)/it/` · `apps/portal/src/features/software-requests/`

## Implementation steps

- [ ] Record a pause when approval lapses before accepting completion. IT checks the actual device and records whether the software is present.
- [ ] If installed, resubmit the same revision. Upon reapproval, store the completion decision alongside the initial one.
- [ ] If rejected, Security specifies corrective action, IT records results and Security confirms. Block content edits or ticket closure that would bypass the exception.

If reapproval fails after installation, keep `REJECTED`. Move from `REQUIRES_REMEDIATION` to `RESOLVED` only upon Security confirmation.

## Acceptance criteria

- [ ] Exercise both paths. With reapproval, IT completes the original attempt under the new decision. On rejection, keep the ticket open until Security verifies remediation. Block version changes that would skip this step.

**References** · [Approval and installation](../specs/06-api-specification.md#software) · [Database design](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Verify installation outcomes before closing tickets](29-software-release.md)
