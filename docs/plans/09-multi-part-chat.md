# Split multi-part questions into intents

[Phase 1 · Setup, sign-in and information lookup](README.md#foundation) · [Week 4](../specs/07-implementation-plan.md#week-4) · Estimated time · 6 hours

**Deliverable** · Two-source test cases covering interruptions to either source.

**Prerequisites** · [Sign in by invitation and display the schedule](02-invitation-login.md) · [Answer in Vietnamese with citations](08-grounded-answers.md)

**Suggested locations** · `services/api/app/modules/chat/` · `packages/ai/src/employee_ai/rag/generation/` · `apps/portal/src/features/chat/` · `services/api/tests/`

## Implementation steps

- [ ] Reuse chat citation cards. Test narrow screens with a valid schedule but no policy source.
- [ ] Write rules to identify questions about timing, who will meet the employee and procedures. Resolve “tomorrow” using the office date.
- [ ] Call the schedule API with the current session and search guides separately. Combine results by intent, preserving numbers and source links.
- [ ] Show a partial answer state. Disable each source in turn and repeat the question in the same session after HR changes the schedule.

Set the test clock to the evening of January 3, 2027 in Hanoi. Query January 4 for “tomorrow”. Return `partial: true` when only part of the answer can be verified.

## Acceptance criteria

- [ ] Change 08:30 to 09:00 between questions. With the schedule API offline, show only the guide and a notice that the time could not be verified.

**References** · [Q&A and documents](../specs/06-api-specification.md#questions) · [Database design](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Draft tickets when information is missing](10-ticket-drafts.md)
