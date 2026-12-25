# Index policy documents

[Phase 1 · Setup, sign-in and information lookup](README.md#foundation) · [Week 3](../specs/07-implementation-plan.md#week-3) · Estimated time · 6 hours

**Deliverable** · An indexing command, a list of failed sections and a recovery test.

**Prerequisites** · [Build the HR policy library](05-policy-publishing.md)

**Suggested locations** · `services/worker/` · `packages/contracts/` · `packages/ai/src/employee_ai/rag/indexing/` · `packages/ai/src/employee_ai/rag/chunking/` · `packages/ai/src/employee_ai/rag/embeddings/` · `packages/ai/tests/` · `tests/integration/`

## Implementation steps

- [ ] Add `services/worker`, `packages/ai` and `packages/contracts` to the uv workspace. Declare API and worker dependencies, update the root `uv.lock` and both Dockerfiles. Build from the repository root and test a clean start without mounting local source directories.
- [ ] Split documents into sections, preserving headings, citation locations and originals. Report unreadable files clearly.
- [ ] Define a task contract in `packages/contracts/` with tenant, document revision and section. Have the worker read pending jobs from PostgreSQL, fetch approved sections, compute BGE-M3 embeddings and store them in Qdrant under stable tenant and section keys.
- [ ] Track each section's status. Update existing entries on reruns. Skip stale jobs for revoked sources.

Each section needs a source locator and indexing status. Test a section from revision 2 of the pickup guide while revision 1 is still queued.

## Acceptance criteria

- [ ] Interrupt an import and restart it. Each section appears exactly once and opens the correct original.

**References** · [Q&A and documents](../specs/06-api-specification.md#questions) · [Database design](../specs/05-database-design.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Restrict search results by access rights](07-policy-access.md)
