# Answer in Vietnamese with citations

[Phase 1 · Setup, sign-in and information lookup](README.md#foundation) · [Week 3](../specs/07-implementation-plan.md#week-3) · Estimated time · 8 hours

**Deliverable** · A Vietnamese Q&A page with sample answers linking to the correct sections.

**Prerequisites** · [Restrict search results by access rights](07-policy-access.md) · [Build chat and citations](ui/06-chat-interface.md)

**Suggested locations** · `services/api/app/modules/chat/` · `packages/ai/src/employee_ai/rag/generation/` · `packages/ai/src/employee_ai/rag/citations/` · `packages/ai/src/employee_ai/providers/` · `apps/portal/src/app/(workspace)/chat/` · `apps/portal/src/features/chat/`

## Implementation steps

- [ ] Follow the [chat UI plan](ui/06-chat-interface.md). Replace mock responses with `POST /chat/turns` and display each part from the API. Test keyboard and mobile access before connecting the model.
- [ ] Prepare questions with answers, missing evidence and conflicting sources. Only pass verified excerpts to the model.
- [ ] Separate generated text from citation data. Link sources by retrieved section ID and discard citations invented by the model.
- [ ] Give each answer part a source button. Handle slow or unresponsive models and newly expired sources.

`POST /chat/turns` returns a list of `parts`. Each intent has its own answer and sources. Leave sources empty when evidence is missing. Never fabricate links.

## Acceptance criteria

- [ ] Ask “Where do I pick up my device if I don't have a company email yet?” If two sources conflict, the assistant identifies what remains unverified and suggests contacting HR.

**References** · [Q&A and documents](../specs/06-api-specification.md#questions) · [Database design](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Split multi-part questions into intents](09-multi-part-chat.md)
