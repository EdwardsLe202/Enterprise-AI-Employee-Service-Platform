# Show the remaining leave balance

[Phase 2 · Accounts, support tickets and device pickup](README.md#services) · [Week 5](../specs/07-implementation-plan.md#week-5) · Estimated time · 8 hours

**Deliverable** · A leave balance page and a combined balance and policy question.

**Prerequisites** · [Split multi-part questions into intents](09-multi-part-chat.md) · [Let HR activate employee accounts](13-employee-activation.md)

**Suggested locations** · `services/api/app/modules/leave/` · `apps/portal/src/app/(workspace)/leave/` · `apps/portal/src/features/leave/` · `apps/portal/src/features/chat/`

## Implementation steps

- [ ] Seed balances by period for An and Bình, including fractional days, zero and missing data.
- [ ] Build a read-only API scoped to the signed-in account. Reject invitation sessions. Preserve decimals and the update timestamp.
- [ ] Connect the balance card and multi-intent chat. If the balance is unavailable, still explain the procedure using authorized sources.

`GET /me/leave-balance` returns the period, remaining days and last update. Include 4.5 days to detect rounding errors.

## Acceptance criteria

- [ ] Test zero days, missing data and an inactive account separately. Only the first should show zero. Never create a leave request.

**References** · [Sign-in and profiles](../specs/06-api-specification.md#sign-in) · [Database design](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Submit tickets from the form](15-ticket-submission.md)
