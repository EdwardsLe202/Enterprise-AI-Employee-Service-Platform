# Draft tickets when information is missing

[Phase 1 · Setup, sign-in and information lookup](README.md#foundation) · [Week 4](../specs/07-implementation-plan.md#week-4) · Estimated time · 6 hours

**Deliverable** · A draft form and tests proving it creates no tickets.

**Prerequisites** · [Split multi-part questions into intents](09-multi-part-chat.md)

**Suggested locations** · `services/api/app/modules/tickets/` · `apps/portal/src/features/tickets/` · `apps/portal/src/features/chat/`

## Implementation steps

- [ ] Define sample receiving teams and request types by office. Suggest HR for paperwork and IT for devices. Ask for clarification when unsure.
- [ ] Include only user-selected content. Let users edit the team, subject and body. Reject empty content.
- [ ] Add a discard button and an unsent notice. Keep ticket creation disabled at this stage.

`POST /ticket-drafts` returns the receiving team, type, subject and body or a clarifying question. Do not call `POST /tickets` yet.

## Acceptance criteria

- [ ] Create and discard a draft. No ticket number, booking or HR notification should result.

**References** · [Support tickets](../specs/06-api-specification.md#support) · [Database design](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Evaluate the first demo](11-first-demo.md)
