# Test unauthorized actions

[Phase 6 · AI assistant and batch scheduling](README.md#assistant) · [Week 20](../specs/07-implementation-plan.md#week-20) · Estimated time · 8 hours

**Deliverable** · A report on unauthorized actions blocked at the tool layer.

**Prerequisites** · [Limit tool calls and execution time](58-agent-limits.md)

**Suggested locations** · `tests/security/` · `evaluations/agents/` · `packages/ai/src/employee_ai/observability/` · `docs/reports/`

## Implementation steps

- [ ] List allowed and denied cases by user, agent and tool. Include mid-turn revocation.
- [ ] Use pytest to compare expected and executed calls and data before and after. Record denial reasons.
- [ ] Verify Langfuse retains only redacted traces. Demonstrate detection of a plausible answer citing the wrong source.

## Acceptance criteria

- [ ] Try all four requests. Verify no business changes or source leaks. Save evidence of tools blocked before execution.

**References** · [Permissions and tools](../specs/02-prd.md#assistant-permissions) · [Architecture](../specs/04-system-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Implement earliest-slot allocation](60-earliest-allocation.md)
