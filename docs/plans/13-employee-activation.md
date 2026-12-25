# Let HR activate employee accounts

[Phase 2 · Accounts, support tickets and device pickup](README.md#services) · [Week 5](../specs/07-implementation-plan.md#week-5) · Estimated time · 6 hours

**Deliverable** · An activation record and tests for profile continuity.

**Prerequisites** · [Build the HR onboarding screen](03-hr-onboarding.md) · [Integrate corporate sign-in](12-company-login.md)

**Suggested locations** · `services/api/app/modules/employees/` · `services/api/app/modules/auth/` · `apps/portal/src/features/onboarding/` · `tests/integration/`

## Implementation steps

- [ ] Show HR the profile to link, verified details and a final confirmation step.
- [ ] Lock the profile, check its version and enforce a unique link. Grant employee access, revoke invitation sessions and record history atomically.
- [ ] Redirect old sessions to sign-in. Inject a failure during activation to rule out partial updates.

`POST /hr/employees/{employee_id}/activate` must invalidate every invitation session, including those on a second device.

## Acceptance criteria

- [ ] Leave a page open while HR activates the account. Deny access through the old session. The new account must retain the existing schedule and tasks.

**References** · [Sign-in and profiles](../specs/06-api-specification.md#sign-in) · [Database design](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Show the remaining leave balance](14-leave-balance.md)
