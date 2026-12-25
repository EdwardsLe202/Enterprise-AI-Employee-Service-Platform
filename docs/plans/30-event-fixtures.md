# Generate synthetic activity

[Phase 4 · Data and reporting](README.md#data) · [Week 11](../specs/07-implementation-plan.md#week-11) · Estimated time · 6 hours

**Deliverable** · A reproducible data generation command and control totals.

**Prerequisites** · [Verify installation outcomes before closing tickets](29-software-release.md)

**Suggested locations** · `fixtures/events/` · `tests/integration/`

## Implementation steps

- [ ] Build a generator in `fixtures/events/` with headcount, offices, activity rates and a random seed as inputs.
- [ ] Generate valid sequences from opening through response, transfer or cancellation. Keep replayed, late and intentionally invalid events separate from originals.
- [ ] Export expected results by tenant, team and day. Label simulations and check for real employee content.

## Acceptance criteria

- [ ] Run twice with identical inputs. Headcounts, ticket counts and per-tenant results must match. A page view must never count as a new employee.

**References** · [Queue counting rules](../specs/02-prd.md#reports) · [Database design](../specs/05-database-design.md) · [Project structure](../specs/08-project-structure.md)

**Next** · [Define the event contract](31-event-contract.md)
