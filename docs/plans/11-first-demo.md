# Evaluate the first demo

[Phase 1 · Setup, sign-in and information lookup](README.md#foundation) · [Week 4](../specs/07-implementation-plan.md#week-4) · Estimated time · 8 hours

**Deliverable** · A video of the first milestone and a scorecard for 50 development cases.

**Prerequisites** · [Build the line manager's page](04-manager-tasks.md) · [Draft tickets when information is missing](10-ticket-drafts.md)

**Suggested locations** · `evaluations/datasets/` · `evaluations/rag/` · `tests/e2e/` · `docs/reports/`

## Implementation steps

- [ ] Separate browser tests in `tests/e2e/` from retrieval evaluation in `evaluations/rag/`. Record the fixture version, keep raw outputs outside Git and include only aggregates in reports.
- [ ] Write expected answers, sources and actions for each case. Each set covers 15 policy, 10 first-day, 10 access, 8 missing-source and 7 action cases.
- [ ] Separate development and final data before comparing two prompts. Inspect development results only.
- [ ] Record a query after a schedule change and source revocation. Document incorrect answers, required fixes and rerun commands.

Prepare 100 conversations in two sets of 50. Each includes 15 policy, 10 first-day, 10 unauthorized access, 8 missing-source and 7 action cases.

## Acceptance criteria

- [ ] Rebuild from fixtures. Record one continuous journey from invitation to a two-source answer and a draft. Keep the final set sealed until week 29.

**References** · [Project evidence](../specs/02-prd.md#scoring) · [Architecture](../specs/04-system-architecture.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Integrate corporate sign-in](12-company-login.md)
