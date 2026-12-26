# Create employee profiles and welcome appointments

[Phase 1 · Setup, sign-in and information lookup](README.md#foundation) · [Week 1](../specs/07-implementation-plan.md#week-1) · Estimated time · 6 hours

**Deliverable** · Schema migrations, data in `fixtures/` and a tenant isolation test for schedule reads.

**Prerequisites** · [Bootstrap the project](00-project-bootstrap.md)

**Suggested locations** · `services/api/migrations/` · `services/api/app/modules/employees/` · `services/api/app/modules/onboarding/` · `fixtures/` · `tests/integration/`

## Implementation steps

- [x] Initialize Alembic in `services/api/`. Create tenants, offices, departments, profiles, assignments and permissions in that order. Include the tenant in foreign keys.
- [x] Add schedules and onboarding tasks. Require end times after start times, non-overlapping manager assignments and a manager distinct from the employee.
- [x] Write a repeatable seed command. Give An and Bình separate schedules and create mock HR and manager accounts. Reuse An's employee number at another company to test isolation.

Give An and Bình the same start date but different welcome times. Use composite tenant and profile keys to test duplicate employee numbers across companies.

## Acceptance criteria

- [x] Run the seed command twice. An still has one profile, one manager and one 09:00–09:30 appointment. Assigning a manager from another tenant must fail.

**Verification** · [Local results and file guide](../reports/employee-data.md)

**References** · [Sign-in and profiles](../specs/06-api-specification.md#sign-in) · [Database design](../specs/05-database-design.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Build sign-in and workspace layouts](ui/04-application-layout.md), then [Sign in by invitation and display the schedule](02-invitation-login.md)
