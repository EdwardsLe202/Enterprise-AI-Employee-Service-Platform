# Build the HR onboarding screen

[Phase 1 · Setup, sign-in and information lookup](README.md#foundation) · [Week 2](../specs/07-implementation-plan.md#week-2) · Estimated time · 6 hours

**Deliverable** · The HR page and a concurrent schedule editing test.

**Prerequisites** · [Sign in by invitation and display the schedule](02-invitation-login.md) · [Show navigation by role and session](ui/05-role-based-navigation.md)

**Suggested locations** · `services/api/app/modules/employees/` · `services/api/app/modules/onboarding/` · `services/api/app/modules/auth/` · `apps/portal/src/app/(workspace)/hr/` · `apps/portal/src/features/onboarding/`

## Implementation steps

- [x] Connect the [role-based menu](ui/05-role-based-navigation.md) to `GET /me`. Test direct links without HR access.
- [x] List profiles by office and build a manager search form. Check scope on open and save.
- [x] Support invitation reissue and revocation. Invalidate affected sessions. Deliver all 30 sample invitations to the test mailbox.
- [x] Create and edit welcome and orientation appointments in office time. Submit the version read and require a reload after a concurrent edit.

Create appointments with `POST /hr/employees/{employee_id}/appointments`. A stale version on `PATCH /hr/appointments/{appointment_id}` returns 409 and preserves the current appointment.

## Acceptance criteria

- [x] Open the schedule in two windows. Have HR change the time in the first. The second must reload before overwriting. Reissuing an invitation must invalidate the old one.

**References** · [Sign-in and profiles](../specs/06-api-specification.md#sign-in) · [Database design](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Verification** · [Local walkthrough, screenshots and test results](../reports/hr-onboarding.md)

**Next** · [Build the line manager's page](04-manager-tasks.md)
