# Compare two configurations for answer generation

[Phase 6 · AI assistant and batch scheduling](README.md#assistant) · [Week 19](../specs/07-implementation-plan.md#week-19) · Estimated time · 6 hours

**Deliverable** · Two llama.cpp configurations and reproducible results.

**Prerequisites** · [Answer in Vietnamese with citations](08-grounded-answers.md) · [Compare three retrieval methods on one document collection](54-retrieval-comparison.md)

**Suggested locations** · `packages/ai/src/employee_ai/providers/` · `evaluations/rag/` · `docs/reports/`

## Implementation steps

- [ ] Fix passages, questions, maximum generated word count, hardware and load. Identify the single parameter that differs.
- [ ] Measure cold and warm runs separately. Record time to first word, total time, throughput and memory.
- [ ] Compare answers with API values and reference sources. Record altered numbers, invented facts and unsupported answers.

## Acceptance criteria

- [ ] Verify dates, times, locations and document sections. Disqualify any configuration that leaks data regardless of speed.

**References** · [Grounded answers](../specs/02-prd.md#multi-part-questions) · [Architecture](../specs/04-system-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Choose a retrieval and generation setup for the demo](56-retrieval-selection.md)
