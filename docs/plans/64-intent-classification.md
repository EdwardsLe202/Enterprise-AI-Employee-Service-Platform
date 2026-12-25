# Compare intent classifiers

[Phase 6 · AI assistant and batch scheduling](README.md#assistant) · [Week 22](../specs/07-implementation-plan.md#week-22) · Estimated time · 6 hours

**Deliverable** · A routing decision or a description of limitations due to insufficient samples.

**Prerequisites** · [Prepare an independent question set](63-intent-dataset.md)

**Suggested locations** · `ml/training/intents/` · `ml/evaluation/` · `docs/reports/`

## Implementation steps

- [ ] Use identical label definitions for rules, TF-IDF and language models. Learn only from the training set.
- [ ] Select thresholds on validation data. Test questions requiring two tools or clarification. If samples are scarce, test rules.
- [ ] Compare macro-F1, intent recall, exact routing accuracy, latency and cost. Record the retained method.

## Acceptance criteria

- [ ] Report macro-F1, recall by intent, exact match across all destination groups, latency and cost. Keep the simpler method if the new one brings no improvement.

**References** · [Multi-intent classification](../specs/02-prd.md#intent-classification) · [Architecture](../specs/04-system-architecture.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Run end-to-end conversation tests](65-chat-regression.md)
