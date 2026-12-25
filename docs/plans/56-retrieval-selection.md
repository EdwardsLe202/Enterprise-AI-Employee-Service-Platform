# Choose a retrieval and generation setup for the demo

[Phase 6 · AI assistant and batch scheduling](README.md#assistant) · [Week 19](../specs/07-implementation-plan.md#week-19) · Estimated time · 8 hours

**Deliverable** · A report selecting the retrieval method and answer model.

**Prerequisites** · [Compare three retrieval methods on one document collection](54-retrieval-comparison.md) · [Compare two configurations for answer generation](55-llm-benchmark.md)

**Suggested locations** · `packages/ai/src/employee_ai/rag/retrieval/` · `evaluations/rag/` · `docs/reports/`

## Implementation steps

- [ ] Separate cases with required reference sources, missing evidence and denied access. Record passes and totals per group.
- [ ] Compare the top five results, final answer and cited section. Score all candidates consistently.
- [ ] Choose an affordable configuration meeting access and quality requirements. If none qualifies, document gaps and retain the tested version.

## Acceptance criteria

- [ ] For eligible document questions with reference sources, target at least 80% correct retrieval in the top five and at least 85% correct answers citing the correct section. Report passes over eligible cases.

**References** · [Grounded answers](../specs/02-prd.md#multi-part-questions) · [Architecture](../specs/04-system-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Separate policy lookup from support](57-agent-routing.md)
