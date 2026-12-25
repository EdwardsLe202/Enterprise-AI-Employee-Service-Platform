# Replay user journeys in the browser

[Phase 8 · Acceptance, evaluation and handover](README.md#handover) · [Week 27](../specs/07-implementation-plan.md#week-27) · Estimated time · 8 hours

**Deliverable** · A results table covering 14 API and 10 data scenarios.

**Prerequisites** · [Test unusual timing and event order](79-concurrency-tests.md)

**Suggested locations** · `tests/e2e/` · `docs/reports/`

## Implementation steps

- [ ] Retest the [shared UI](README.md#ui) on mobile and desktop. Cover keyboard use, user switching, expired sessions, empty data, API errors and revoked sources.
- [ ] Prepare separate sessions for An, Bình, HR, management, IT and Security. Reset fixtures before each scenario.
- [ ] Trace UI actions to API responses and stored records. Include AI outages and newly revoked access.
- [ ] Check each case in both specifications. Save redacted evidence and open defects. Never pass unexecuted cases.

Track all 14 API and 10 database scenarios. One journey may supply evidence for both lists.

## Acceptance criteria

- [ ] For each fix retain before-and-after results and an automated regression test.

**References** · [Data tests](../specs/05-database-design.md#acceptance-tests) · [API acceptance tests](../specs/06-api-specification.md#acceptance-tests) · [Project structure](../specs/08-project-structure.md)

**Next** · [Prioritize one high-impact problem](81-improvement-priority.md)
