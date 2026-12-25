# Build the Security review queue

[Phase 3 · Software approval](README.md#approvals) · [Week 9](../specs/07-implementation-plan.md#week-9) · Estimated time · 8 hours

**Deliverable** · A decision screen, revision history and separation of duties tests.

**Prerequisites** · [Build the Helpdesk review screen](25-helpdesk-review.md)

**Suggested locations** · `services/api/app/modules/approvals/` · `services/api/app/modules/software_requests/` · `apps/portal/src/app/(workspace)/security/` · `apps/portal/src/features/software-requests/`

## Implementation steps

- [ ] Label ticket, decision and installation states separately in text. For users with multiple roles, enable only actions allowed on this request.
- [ ] Limit the Security queue to necessary review content. Require a question when requesting more information. Route An's resubmission back to IT.
- [ ] Bind decisions to the exact revision and device assignment. Store time, reviewer, reason and expiry. Link revocations to the original decision.
- [ ] Prevent self-approval and competing decisions. Test a device change after approval and reassignment of IT work to the reviewer.

Approval at 09:20 on January 4, 2027 expires at exactly 09:20 on January 11, 2027. Count 168 continuous hours including weekends.

## Acceptance criteria

- [ ] Test a dual-role account. Neither requester nor installer may approve. A device or software version change invalidates prior approval. After approval display **Approved, awaiting installation**.

**References** · [Approval and installation](../specs/06-api-specification.md#software) · [Database design](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Record each IT installation attempt](27-installation-attempts.md)
