# Compare three retrieval methods on one document collection

[Phase 6 · AI assistant and batch scheduling](README.md#assistant) · [Week 19](../specs/07-implementation-plan.md#week-19) · Estimated time · 6 hours

**Deliverable** · A comparison of three approaches on the same questions.

**Prerequisites** · [Restrict search results by access rights](07-policy-access.md) · [Evaluate the first demo](11-first-demo.md)

**Suggested locations** · `packages/ai/src/employee_ai/rag/retrieval/` · `packages/ai/src/employee_ai/rag/reranking/` · `evaluations/rag/`

## Implementation steps

- [ ] Freeze documents and development questions. Label the correct revision and source section for each question.
- [ ] Run semantic retrieval, hybrid keyword retrieval and reranking. Keep permissions, dates and result counts identical.
- [ ] Log source rankings, latency and misses for each method. Test Vietnamese queries without diacritics and newly revoked sources.

## Acceptance criteria

- [ ] Use all 50 development cases. Report top-five hit rate and retrieval time. Include questions with no valid source.

**References** · [Grounded answers](../specs/02-prd.md#multi-part-questions) · [Architecture](../specs/04-system-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Compare two configurations for answer generation](55-llm-benchmark.md)
