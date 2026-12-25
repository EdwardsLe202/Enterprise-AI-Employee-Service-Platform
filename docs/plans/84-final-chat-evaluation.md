# Evaluate the Vietnamese assistant

[Phase 8 · Acceptance, evaluation and handover](README.md#handover) · [Week 29](../specs/07-implementation-plan.md#week-29) · Estimated time · 6 hours

**Deliverable** · Final conversation and classification report.

**Prerequisites** · [Evaluate the first demo](11-first-demo.md) · [Run end-to-end conversation tests](65-chat-regression.md) · [Freeze the release for evaluation](83-release-freeze.md)

**Suggested locations** · `evaluations/rag/` · `evaluations/agents/` · `ml/evaluation/` · `docs/reports/`

## Implementation steps

- [ ] Run the last 50 cases on the frozen version. Save redacted raw results before analyzing errors.
- [ ] Verify answers, sources, permissions, tool sequences and resulting data. Evaluate the 200 classification questions separately if available.
- [ ] Report sample sizes, numerators, denominators and failures by group. After tuning on these results, never claim an independent evaluation on the same set.

Open the final 50 conversations once. If a classifier was trained, score its remaining 200 questions separately. Target 80% top-five source retrieval and 85% correct answers with correct sections on eligible cases.

## Acceptance criteria

- [ ] Check every citation, tool, actual action and refusal. Report results over eligible cases. After changes based on final answers, reevaluate on a fresh independent set.

**References** · [Project evidence](../specs/02-prd.md#scoring) · [API acceptance tests](../specs/06-api-specification.md#acceptance-tests) · [Project structure](../specs/08-project-structure.md)

**Next** · [Evaluate forecasting and scheduling](85-final-model-evaluation.md)
