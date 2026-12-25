# Separate policy lookup from support

[Phase 6 · AI assistant and batch scheduling](README.md#assistant) · [Week 20](../specs/07-implementation-plan.md#week-20) · Estimated time · 6 hours

**Deliverable** · A tool call diagram and tests of two independent branches.

**Prerequisites** · [Show the remaining leave balance](14-leave-balance.md) · [Prevent duplicate submissions and recover from network failures](16-safe-retries.md) · [Choose a retrieval and generation setup for the demo](56-retrieval-selection.md)

**Suggested locations** · `services/api/app/modules/chat/` · `packages/ai/src/employee_ai/agents/` · `packages/ai/src/employee_ai/tools/` · `packages/ai/src/employee_ai/guardrails/`

## Implementation steps

- [ ] Expose session-scoped reads through the API. Supply narrowly authorized tools to the AI package. Verify it works with mock tools while the API is offline.
- [ ] Define turn state and separate document lookup from personal data access. Use rules or LangGraph to orchestrate each turn.
- [ ] List MCP tools per agent. Identify callers from sessions. Check permissions even when an agent proposes another tool.
- [ ] Combine verified results by intent. Prevent agents from writing data directly. If one branch fails, return only supported information.

## Acceptance criteria

- [ ] Ask “How many leave days do I have left and how do I apply?” One branch reads the balance, the other retrieves the policy. Invitees get only permitted guidance.

**References** · [Permissions and tools](../specs/02-prd.md#assistant-permissions) · [Architecture](../specs/04-system-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Limit tool calls and execution time](58-agent-limits.md)
