# Test the authorization matrix

[Phase 8 · Acceptance, evaluation and handover](README.md#handover) · [Week 27](../specs/07-implementation-plan.md#week-27) · Estimated time · 6 hours

**Deliverable** · A matrix of 1,200 combinations and a list of additional cases.

**Prerequisites** · [Verify installation outcomes before closing tickets](29-software-release.md) · [Run end-to-end conversation tests](65-chat-regression.md) · [Rehearse rollback under load](77-release-rollback.md)

**Suggested locations** · `tests/security/` · `fixtures/authorization/`

## Implementation steps

- [ ] Define values for six dimensions using PRD access rules. Write expected outcomes independently of the authorization implementation.
- [ ] Generate combinations and attach viewer and object scenarios. Document impossible combinations and exclude them from passes.
- [ ] Call the API and compare responses, audit logs and resulting data. Also test permission changes between reads.

Combine 2 tenant scopes × 5 account states × 3 office cases × 4 object types × 5 access paths × 2 times. Separately test Helpdesk self-approval and Security marking an installation complete.

## Acceptance criteria

- [ ] Check expectations across API, UI and stored data. Keep the authorization suite independent of the 1,200 Vietnamese questions. A single unauthorized read blocks release.

**References** · [API acceptance tests](../specs/06-api-specification.md#acceptance-tests) · [Project structure](../specs/08-project-structure.md)

**Next** · [Test unusual timing and event order](79-concurrency-tests.md)
