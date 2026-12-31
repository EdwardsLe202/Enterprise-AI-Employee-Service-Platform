# Build the line manager's page

[Phase 1 · Setup, sign-in and information lookup](README.md#foundation) · [Week 2](../specs/07-implementation-plan.md#week-2) · Estimated time · 6 hours

**Deliverable** · The manager page and evidence that access changes immediately on transfer.

**Evidence** · [Walkthrough, file guide, screenshots and checks](../reports/manager-tasks.md)

**Prerequisites** · [Build the HR onboarding screen](03-hr-onboarding.md)

**Suggested locations** · `services/api/app/modules/onboarding/` · `services/api/app/modules/employees/` · `apps/portal/src/app/(workspace)/manager/` · `apps/portal/src/features/onboarding/` · `tests/security/`

## Implementation steps

- [x] Reuse portal navigation. After HR changes a manager, refresh the data and remove inaccessible profiles, including open detail views.
- [x] Select employees who report to the viewer at read time. Return only onboarding fields.
- [x] Let HR close the old assignment and open the new one in a single transaction. Test before, at and after the effective time.
- [x] List tasks by owner. Block updates on another person's behalf and prevent marking device handover complete here.

`GET /manager/onboarding` returns schedules and onboarding tasks. Change managers with the details open. Reloading must never disclose private tickets or leave balances.

## Acceptance criteria

- [x] Transfer An from Hà to another manager. Hà must lose access on the next read. Nobody can mark a device as handed over on this page.

**References** · [Sign-in and profiles](../specs/06-api-specification.md#sign-in) · [Database design](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Build the HR policy library](05-policy-publishing.md)
