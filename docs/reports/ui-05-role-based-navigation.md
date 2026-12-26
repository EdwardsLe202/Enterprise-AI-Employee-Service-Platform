# UI-05 · Session and navigation verification

[Plan](../plans/ui/05-role-based-navigation.md) · [Frontend architecture](../specs/09-frontend-architecture.md#navigation-by-session) · [Invitation login](invitation-login.md)

## Session and menu matrix

The portal filters a [fixed list of destinations](../../apps/portal/src/components/navigation/destinations.ts) using the current `GET /api/v1/me` response. This table assumes both personal read permissions for each active session. The right column uses [test-only destinations](../../apps/portal/src/components/navigation/destinations.test.ts) to exercise future combinations. They have no production routes.

| Session | Current menu | Additional links exercised only in tests |
|---|---|---|
| Invitee | Schedule, Tasks, Help | None |
| Active employee | Schedule, Tasks, Help | Personal leave |
| Line manager | Schedule, Tasks, Help | Direct reports |
| HR | Schedule, Tasks, Help | HR onboarding |
| IT Helpdesk | Schedule, Tasks, Help | Device handover |
| Security | Schedule, Tasks, Help | Installation reviews |
| HR and line manager | Schedule, Tasks, Help | HR onboarding and direct reports, once each |
| Schedule permission only | Schedule, Help | No task link or request |
| Missing or malformed permissions | No workspace links | Denial and recheck |
| Session service unavailable | No workspace links | Retry |
| Expired or revoked session | No workspace links | Return to the invitation page |

The sign-out control uses the verified session's CSRF token. The API also advertises `issue_invitations` for a live HR grant. Issuing an invitation still requires permission for the target office. Corporate sign-in and the HR interface belong to later plans.

## Allowed and blocked cases

| Destination | Allowed | Blocked |
|---|---|---|
| `/dashboard` | `view_own_schedule` permits the verified user's schedule. | A missing session redirects. A failed or invalid permissions response hides the workspace. |
| `/dashboard#tasks` | Both personal permissions show the checklist and focus it on navigation. | A schedule-only response removes the link and skips the task request. Opening the old fragment explains the denial. |
| `/dashboard#support` | A schedule reader can open the dashboard's help section. | Without dashboard access there is no help section or link. |
| Future pages | Test-only entries require their matching permissions. | The production list excludes unpublished routes even when a test supplies their permission names. |

## Session changes

The workspace cancels in-flight reads and clears private content on tab hiding, session change notifications and navigation checks. Login and logout send a signal without credentials to other tabs. Visible workspaces also recheck every 30 seconds. Server-side authorization applies on each request, independently of this interval. A denied API read removes the private workspace and offers a recheck.

[Browser coverage](../../apps/portal/tests/navigation.mjs) holds a session response to check that the previous user's name, schedule, checklist and navigation disappear. It simulates HR with reduced access, a manager with both personal permissions, missing permissions, service failure and a denied task request. The [live journey](../../apps/portal/tests/login.mjs) uses Mailpit, checks logout across tabs, switches from An to Bình and revokes a session from another browser context while the original cookie remains. [PostgreSQL tests](../../tests/integration/test_invitation.py) exercise HR grant removal, account disabling, invitation sessions and object scope.

## Reproduce

Run `make check`, `make up`, `make smoke` and `make seed` from the repository root. Prepare Chromium as described in the [README](../../README.md#sign-in-through-mailpit). Run `npm run test:layout` and `npm run test:status` from `apps/portal`. Run `make test-login` from the root to reissue both synthetic invitations. The browser suite runs separately from CI. Set `NAV_SCREENSHOTS` to an absolute local directory to save the navigation captures.

## Results · December 26, 2026

- `make check` passed the production builds, type checking, Ruff, 13 component tests, 9 API tests and 25 PostgreSQL integration tests. `make up` and `make smoke` passed.
- Chromium passed 8 status tests, 7 public layout cases and the full two-user browser journey. The menu fit on one row at 768 and 1440 px in both themes. The mobile menu preserved keyboard dismissal and focus. See the [360 px dark menu](ui-05/menu-360-dark.png) and [768 px light header](ui-05/dashboard-768-light.png).
- The initial browser assertions included whitespace around icon labels and attempted to open another tab without a shared browser context. The final suite normalizes link text and uses an explicit context for cross-tab sign-out. A separate context revokes the last session. The original cookie remains present while the portal detects the revocation.
- No corporate sign-in, future role pages, physical devices, other browsers or screen readers were tested. Repeat allowed and denied cases when each new route ships.
