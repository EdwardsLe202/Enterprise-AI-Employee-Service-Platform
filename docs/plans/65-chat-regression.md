# Run end-to-end conversation tests

[Phase 6 · AI assistant and batch scheduling](README.md#assistant) · [Week 22](../specs/07-implementation-plan.md#week-22) · Estimated time · 8 hours

**Deliverable** · A pre-release conversation test suite.

**Prerequisites** · [Test unauthorized actions](59-agent-permissions.md) · [Compare intent classifiers](64-intent-classification.md)

**Suggested locations** · `evaluations/agents/` · `evaluations/rag/` · `tests/e2e/` · `docs/reports/`

## Implementation steps

- [ ] Freeze prompts, sources, models and permissions. Run the same development set through both orchestration approaches.
- [ ] Compare answers, citations, routing, tool counts and actual data changes. Separate routing from retrieval failures.
- [ ] Inject an incorrect source. Save the smallest failing case, the conditions for reverting to rules and the results after recovery.

## Acceptance criteria

- [ ] Test a misrouted question and an incorrect citation. Misrouting must grant no extra access. Evaluation must flag the wrong citation.

**References** · [Multi-intent classification](../specs/02-prd.md#intent-classification) · [Architecture](../specs/04-system-architecture.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Package each service](66-service-packaging.md)
