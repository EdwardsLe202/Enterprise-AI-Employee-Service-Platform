# Limit tool calls and execution time

[Phase 6 · AI assistant and batch scheduling](README.md#assistant) · [Week 20](../specs/07-implementation-plan.md#week-20) · Estimated time · 6 hours

**Deliverable** · Tests of call counts and time limits using a simulated clock.

**Prerequisites** · [Separate policy lookup from support](57-agent-routing.md)

**Suggested locations** · `services/api/app/modules/chat/` · `packages/ai/src/employee_ai/guardrails/` · `packages/ai/src/employee_ai/tools/` · `packages/ai/tests/`

## Implementation steps

- [ ] Share a per-turn counter across agents. Increment it atomically before execution, including retries.
- [ ] Record the first call time and propagate the remaining budget to both branches. Discard late results.
- [ ] Log denials and elapsed time. Have both branches race for the last call and check isolation between sessions.

Both agents share six calls and 15 seconds per turn. Discard late results even when the tool started before the deadline.

## Acceptance criteria

- [ ] Test five, six and seven calls just before and at 15 seconds. Block call seven and actions at the deadline. Keep session data isolated.

**References** · [Permissions and tools](../specs/02-prd.md#assistant-permissions) · [Architecture](../specs/04-system-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Test unauthorized actions](59-agent-permissions.md)
