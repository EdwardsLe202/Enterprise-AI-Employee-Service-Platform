# Build the Helpdesk review screen

[Phase 3 · Software approval](README.md#approvals) · [Week 9](../specs/07-implementation-plan.md#week-9) · Estimated time · 6 hours

**Deliverable** · An IT review page and evidence that routing for approval does not count as a reply.

**Prerequisites** · [Build the DBeaver installation request form](24-software-request.md)

**Suggested locations** · `services/api/app/modules/software_requests/` · `services/api/app/modules/approvals/` · `apps/portal/src/app/(workspace)/it/` · `apps/portal/src/features/software-requests/`

## Implementation steps

- [ ] Show the assignment, holder, confirmed content and IT assignee. Refresh on version changes.
- [ ] Filter reviewers by Security scope. Exclude the requester and installer. Recheck on the server at submission.
- [ ] Move the request to pending Security review and record history. Keep public replies separate. Block requester cancellation once submitted for review.

On `POST /software-requests/{request_id}/submit-review` check the workflow version, confirmed content revision and selected reviewer.

## Acceptance criteria

- [ ] Submit for review before replying publicly. The ticket must still await a reply. IT has no self-approval button and direct API attempts must fail.

**References** · [Approval and installation](../specs/06-api-specification.md#software) · [Database design](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Build the Security review queue](26-security-review.md)
