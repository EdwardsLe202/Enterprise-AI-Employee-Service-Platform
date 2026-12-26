# Show navigation by role and session

[UI track](../README.md#ui) · [Frontend architecture](../../specs/09-frontend-architecture.md) · [Build the HR onboarding screen](../03-hr-onboarding.md)

**Prerequisites** · [Build sign-in and workspace layouts](04-application-layout.md) and [Sign in by invitation and display the schedule](../02-invitation-login.md)

**Deliverable** · Navigation based on the current user's permissions and available features.

**Locations** · `apps/portal/src/components/navigation/` · `apps/portal/src/features/auth/` · `services/api/app/modules/auth/`

## Tasks

- [x] Add `capabilities` to [`GET /me`](../../specs/06-api-specification.md#sign-in) to choose available destinations. If permissions are missing or the session fails, hide unverified features. Never infer permissions from URLs or display names.
- [x] Test invitee, employee, manager, HR, IT, Security and dual-role sessions. Show only implemented pages. Mock upcoming features for tests.
- [x] On account change or revocation, clear private state, refresh navigation and handle denied old links. The backend must still authorize each object.

## Acceptance criteria

- [x] Use mock HR and manager responses, then sign in as Bình after An. Retest with live routes and revoked permissions as pages become available. Never show previous data during loading.
- [x] Save a session-by-menu matrix. Add an allowed and a blocked case for each new page.

[Session and menu matrix, browser results and captures](../../reports/ui-05-role-based-navigation.md)

**Next** · [Build the HR onboarding screen](../03-hr-onboarding.md)
