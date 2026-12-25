# Package the 160-hour release

[Phase 2 · Accounts, support tickets and device pickup](README.md#services) · [Week 8](../specs/07-implementation-plan.md#week-8) · Estimated time · 8 hours

**Deliverable** · A working 160-hour release, video and initial comparison results.

**Prerequisites** · [Evaluate the first demo](11-first-demo.md) · [Show the remaining leave balance](14-leave-balance.md) · [Build the HR and IT support queues](17-support-queue.md) · [Let IT confirm device handover](22-device-handover.md)

**Suggested locations** · `README.md` · `tests/smoke/` · `tests/e2e/` · `docs/reports/`

## Implementation steps

- [ ] Rerun `make check` and `make smoke` from a clean checkout. Verify that both API and worker import the AI package and the UI works with the model offline.
- [ ] Build from scratch and test schedules, permissions, tickets and handovers against a test database. Add missing commands to the README.
- [ ] Measure four basic tasks with auxiliary services on and off. Record time, errors and clarification counts. Redact private information in Langfuse.
- [ ] Test account transition with existing tickets and bookings. Record the local version and note that software requests remain disabled.

Measure finding an appointment time, checking required documents, booking a device and submitting a ticket. Save the same inputs for comparison at the defense.

## Acceptance criteria

- [ ] Disable AI and analytics. Schedules, tickets and handovers must still work. Activating an account after booking a device and submitting a ticket must preserve both.

**References** · [Project evidence](../specs/02-prd.md#scoring) · [Architecture](../specs/04-system-architecture.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Build the DBeaver installation request form](24-software-request.md)
