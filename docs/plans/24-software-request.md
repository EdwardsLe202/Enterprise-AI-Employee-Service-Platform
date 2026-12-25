# Build the DBeaver installation request form

[Phase 3 · Software approval](README.md#approvals) · [Week 9](../specs/07-implementation-plan.md#week-9) · Estimated time · 6 hours

**Deliverable** · Two request submission paths and device ownership tests.

**Prerequisites** · [Let HR activate employee accounts](13-employee-activation.md) · [Build the HR and IT support queues](17-support-queue.md) · [Let IT confirm device handover](22-device-handover.md)

**Suggested locations** · `services/api/app/modules/software_requests/` · `services/api/app/modules/tickets/` · `apps/portal/src/app/(workspace)/tickets/` · `apps/portal/src/features/software-requests/`

## Implementation steps

- [ ] Let activated accounts select a current device assignment, software, version and purpose.
- [ ] Create a ticket with the request or attach it to an open IT ticket. Enforce one software request per ticket.
- [ ] Save the first confirmed revision and show that IT review is pending. Key reuse must not create another revision. Test a device just returned.

For existing IT tickets use `POST /tickets/{ticket_id}/software-request`. For new tickets include `software` in `POST /tickets`. Select the correct `device_assignment_id` in both cases.

## Acceptance criteria

- [ ] Reject invitation sessions, Bình's device and An's returned laptop. Adding a request to An's existing ticket preserves its code and first response timestamp.

**References** · [Approval and installation](../specs/06-api-specification.md#software) · [Database design](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Build the Helpdesk review screen](25-helpdesk-review.md)
