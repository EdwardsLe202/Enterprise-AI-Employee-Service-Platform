# Document tested commands in the README

[Phase 8 · Acceptance, evaluation and handover](README.md#handover) · [Week 30](../specs/07-implementation-plan.md#week-30) · Estimated time · 6 hours

**Deliverable** · A verified root README and troubleshooting procedure.

**Prerequisites** · [Freeze the release for evaluation](83-release-freeze.md)

**Suggested locations** · `README.md` · `scripts/` · `docs/runbooks/`

## Implementation steps

- [ ] Check instructions for core services, worker and RAG extensions, then data and ML experiments. Distinguish root commands from portal commands.
- [ ] Collect commands for setup, configuration, schema creation, seeding, testing, recovery and shutdown. Separate optional services.
- [ ] Follow every step from a clean checkout without developer-specific files. Check relative paths.
- [ ] Correct omissions in the README and runbooks. Rerun and document the test environment.

## Acceptance criteria

- [ ] Start from a clean Git checkout and follow only the README. Fix any step that requires guesswork or files found only on the development machine.

**References** · [Project evidence](../specs/02-prd.md#scoring) · [API acceptance tests](../specs/06-api-specification.md#acceptance-tests) · [Project structure](../specs/08-project-structure.md)

**Next** · [Compile the evidence index](88-evidence-index.md)
