# Record each IT installation attempt

[Phase 3 · Software approval](README.md#approvals) · [Week 10](../specs/07-implementation-plan.md#week-10) · Estimated time · 6 hours

**Deliverable** · A log of installation attempts and expiry tests.

**Prerequisites** · [Build the Security review queue](26-security-review.md)

**Suggested locations** · `services/api/app/modules/software_requests/` · `services/api/app/modules/approvals/` · `apps/portal/src/app/(workspace)/it/` · `apps/portal/src/features/software-requests/` · `tests/integration/`

## Implementation steps

- [ ] At start, lock the request and verify the assignment, installer, expiration and decision. Reject requests with active or paused attempts.
- [ ] Record sequence number, timestamps, result and operator. Recheck requirements at completion. Never run commands on the device automatically.
- [ ] After failure, require a new action with a reason to retry. Use a simulated clock for the seven-day limit.

`POST /software-requests/{request_id}/attempts` returns attempt details. IT must report completion with the correct `attempt_id` and a valid decision.

## Acceptance criteria

- [ ] Test one second before expiry, at expiry and one second after. Only the first permits starting. Retrying after failure creates another attempt. Replaying the same key does not.

**References** · [Approval and installation](../specs/06-api-specification.md#software) · [Database design](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Handle revocation during installation](28-installation-recovery.md)
