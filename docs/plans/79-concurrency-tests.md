# Test unusual timing and event order

[Phase 8 · Acceptance, evaluation and handover](README.md#handover) · [Week 27](../specs/07-implementation-plan.md#week-27) · Estimated time · 6 hours

**Deliverable** · Concurrency tests and minimal failing cases.

**Prerequisites** · [Test the authorization matrix](78-authorization-matrix.md)

**Suggested locations** · `tests/integration/` · `services/api/tests/`

## Implementation steps

- [ ] Model slot capacity, reserved devices and ticket states for comparison with actual behavior.
- [ ] Generate operation sequences with Hypothesis. Run concurrent sessions against PostgreSQL via Testcontainers. Inject faults immediately before and after commit.
- [ ] Shrink failing sequences, document reproduction steps and turn each fix into a regression test.

## Acceptance criteria

- [ ] Verify no overbooking, overlapping device holders, duplicate writes or unconfirmed changes. Retain the smallest reproducer for each defect.

**References** · [API acceptance tests](../specs/06-api-specification.md#acceptance-tests) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Replay user journeys in the browser](80-browser-acceptance.md)
