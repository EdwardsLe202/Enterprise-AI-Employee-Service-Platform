# Verify installation outcomes before closing tickets

[Phase 3 · Software approval](README.md#approvals) · [Week 10](../specs/07-implementation-plan.md#week-10) · Estimated time · 8 hours

**Deliverable** · The 200-hour release and full request history from submission to closure.

**Prerequisites** · [Package the 160-hour release](23-local-release.md) · [Handle revocation during installation](28-installation-recovery.md)

**Suggested locations** · `services/api/app/modules/tickets/` · `services/api/app/modules/software_requests/` · `tests/e2e/` · `docs/reports/`

## Implementation steps

- [ ] Allow closure only after authorized installation, rejection with verified absence of the software, or Security confirmation of remediation.
- [ ] Verify that the final public message belongs to the ticket and follows the outcome. Include the rejection reason and any remediation result.
- [ ] Replay with three accounts. Test premature closure, duplicate writes, unauthorized transfers and preservation of first response time. Enable only after tests pass.

Test `POST /tickets/{ticket_id}/close` with another ticket's message, a private note and a valid public reply. Accept only the final public outcome on the correct ticket.

## Acceptance criteria

- [ ] An submits at 09:10, IT replies at 09:12 and closes at 09:52. Expect two minutes to first response and 42 minutes total. Retain the revoked decision and rejection reason in history.

**References** · [Approval and installation](../specs/06-api-specification.md#software) · [Database design](../specs/05-database-design.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Generate synthetic activity](30-event-fixtures.md)
