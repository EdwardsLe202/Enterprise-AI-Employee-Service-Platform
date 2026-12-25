# Restrict search results by access rights

[Phase 1 · Setup, sign-in and information lookup](README.md#foundation) · [Week 3](../specs/07-implementation-plan.md#week-3) · Estimated time · 6 hours

**Deliverable** · Tests for access revocation between reads.

**Prerequisites** · [Index policy documents](06-policy-indexing.md)

**Suggested locations** · `services/api/app/modules/documents/` · `packages/ai/src/employee_ai/rag/retrieval/` · `tests/security/`

## Implementation steps

- [ ] Keep authorization in the API documents module. The AI library takes filters and returns candidates for API verification. It must never query user profiles directly.
- [ ] Determine eligible revisions by reader and query date in one function shared by document lists and search.
- [ ] Apply filters in Qdrant. Recheck every result against PostgreSQL before use. Exclude even the titles of inaccessible documents.
- [ ] Open citations through the section API. Keep storage paths private. Change permissions between search and opening a source.

Test the effective start date, just before expiration and the exact end date. `GET /document-sections/{section_id}` must always check current revocation status.

## Acceptance criteria

- [ ] Revoke a guide while Qdrant still holds the old copy. Neither a new question nor the old link may expose revoked content.

**References** · [Q&A and documents](../specs/06-api-specification.md#questions) · [Database design](../specs/05-database-design.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Build chat and citations](ui/06-chat-interface.md), then [Answer in Vietnamese with citations](08-grounded-answers.md)
