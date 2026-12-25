# Prepare an independent question set

[Phase 6 · AI assistant and batch scheduling](README.md#assistant) · [Week 22](../specs/07-implementation-plan.md#week-22) · Estimated time · 6 hours

**Deliverable** · A sourced question set and a documented training decision.

**Prerequisites** · [Split multi-part questions into intents](09-multi-part-chat.md) · [Evaluate the first demo](11-first-demo.md)

**Suggested locations** · `ml/datasets/intents/` · `ml/tests/`

## Implementation steps

- [ ] Label individual intents. Keep sources, original questions and variants separate from conversation evaluation and authorization tests.
- [ ] Review multi-intent questions, sublabels and ambiguous cases. Ask a Vietnamese reader to check easily confused examples.
- [ ] Split by original question family and record label distributions. If data is insufficient, report actual counts and test rules instead.

Target 1,200 questions with 800 for training, 200 for threshold selection and 200 for testing. Keep these independent of the 100 conversation cases.

## Acceptance criteria

- [ ] “I don't have email yet and haven't received my device” must trigger account and device intents. If data falls short, record the actual count and spend this week testing intent splitting rules.

**References** · [Multi-intent classification](../specs/02-prd.md#intent-classification) · [Architecture](../specs/04-system-architecture.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Compare intent classifiers](64-intent-classification.md)
