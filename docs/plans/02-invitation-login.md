# Sign in by invitation and display the schedule

[Phase 1 · Setup, sign-in and information lookup](README.md#foundation) · [Week 1](../specs/07-implementation-plan.md#week-1) · Estimated time · 8 hours

**Deliverable** · A browser scenario from invitation to schedule and a sign-out test.

**Prerequisites** · [Create employee profiles and welcome appointments](01-employee-data.md) · [Build sign-in and workspace layouts](ui/04-application-layout.md)

**Suggested locations** · `services/api/app/modules/auth/` · `services/api/app/modules/onboarding/` · `apps/portal/src/app/(auth)/invitation/` · `apps/portal/src/app/(workspace)/dashboard/` · `apps/portal/src/features/auth/` · `apps/portal/src/features/onboarding/` · `services/api/tests/` · `tests/e2e/`

## Implementation steps

- [x] Finish the [shared components](ui/03-ui-component-library.md) and [both layouts](ui/04-application-layout.md) with mock data before connecting live sessions. Use `/invitation` for code entry and `/dashboard` for schedules.
- [x] Create tables for invitations, verification codes, sessions, logs and operations. Have `GET /me` return session permissions for personal schedules and tasks. Store only secret verifiers. Configure expiry and failed attempt limits.
- [x] Connect invitation issuance, code delivery through Mailpit, verification and session revocation. Use a transaction so two concurrent submissions of the same code create one session.
- [x] Build the code entry screen and today's schedule. Identify users by session cookie and recheck permissions on each read. Distinguish an empty schedule from a failed request.

The minimum flow calls `POST /auth/invitations/challenge`, then `POST /auth/invitations/verify`, reads `GET /me` and `GET /me/schedule` and signs out with `DELETE /auth/session`.

## Acceptance criteria

- [x] Follow the [sign-in flow](../specs/06-api-specification.md#sign-in). An sees 09:00, first-floor reception and Hà's name. Block reused codes, expired invitations, access to Bình's schedule and signed-out sessions.

**References** · [Sign-in and profiles](../specs/06-api-specification.md#sign-in) · [Database design](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

[Implementation and test report](../reports/invitation-login.md)

**Next** · [Show navigation by role and session](ui/05-role-based-navigation.md), then [Build the HR onboarding screen](03-hr-onboarding.md)
