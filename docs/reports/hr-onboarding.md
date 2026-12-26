# Plan 03 · HR onboarding

[Plan](../plans/03-hr-onboarding.md) · [API](../specs/06-api-specification.md#sign-in) · [Session menu](ui-05-role-based-navigation.md)

## Try the workflow locally

1. Run `make up` and `make seed`. Use `make hr-sample` for an optional cohort of 30 synthetic hires.
2. Run `make hr-login`. In [Mailpit](http://localhost:8025), open the newest HR message for `linh@example.test` and use its link within 15 minutes. Confirm the account on the landing page. Open [HR onboarding](http://localhost:3000/hr) in another tab to share that session.
3. Search by name, employee number or manager. Office and start date narrow the server query. The progress filters count matches across pages. A hire can need both an invitation and a meeting.
4. Create a profile with a unique number. Search for Hà by entering `ha`. Select the manager and save. The assignment starts at midnight on the start date in the selected office.
5. Issue an invitation to a synthetic address. Reissuing it invalidates the previous link and derived sessions. Revoking it also blocks pending verification codes. Use a separate browser profile for the invitee.
6. Add a welcome meeting or orientation. Open the same appointment in two windows. Save a new time in one, then try changing the location in the other. Reload the profile after the conflict, review the saved time and explicitly apply any remaining edits.

## Screens

The [TeamHub employee directory preview](https://dribbble.com/shots/26817998-TeamHub-Employees-Page-HR-Management-Dashboard-UI-Figma) informed the green palette and table and grid views. The portal retains its Vietnamese labels, typeface, theme switch and navigation permissions. These captures use synthetic local data.

[Directory](hr-onboarding/directory.png) · [Grid](hr-onboarding/grid.png) · [Profile creation](hr-onboarding/new-profile.png) · [Concurrent edit](hr-onboarding/conflict.png) · [Mobile dark theme](hr-onboarding/dark-360.png)

## How the pieces fit

| Component | Responsibility |
|---|---|
| [Workspace](../../apps/portal/src/features/auth/workspace.tsx) | Gate the menu and direct navigation using `GET /me`. Hide an unsaved HR draft during a tab switch. Check the session and office scope before restoring it. |
| [Directory](../../apps/portal/src/features/onboarding/hr/board.tsx) and [editor](../../apps/portal/src/features/onboarding/hr/editor.tsx) | Filter, sort and page profiles. Handle invitations and appointment changes in a modal panel. Retain the request key for a retry of the same form submission. |
| [Profile API](../../services/api/app/modules/employees/hr.py) | Limit directory options and profiles to the acting HR account. Create a profile and initial assignment in one transaction. |
| [Access checks](../../services/api/app/modules/onboarding/access.py) and [migration](../../services/api/migrations/versions/007_hr_onboarding.py) | Check session, grant, CSRF token and request key. Apply PostgreSQL office policies and record successful changes in the audit log and outbox. |
| [Appointments](../../services/api/app/modules/onboarding/appointments.py) | Lock the current appointment, compare versions and return `409 stale_version` on a conflict. Store instants and display them in office time. |
| [Invitations](../../services/api/app/modules/auth/issuance.py) | Check the target office, issue or revoke an invitation and invalidate affected sessions. The existing local delivery path sends email to Mailpit. |

## Verification and limits

- `make check` builds the portal and runs 16 component and utility tests, 9 API tests and 33 PostgreSQL integration tests. Coverage includes an office transfer with unchanged role, revoked access, request replay, invalid managers and stale updates for both meeting types.
- `make smoke` checks the local services. The Mailpit inbox contained all 30 distinct sample recipients. A second `make hr-sample` sent zero additional invitations. Active invitations are skipped even if someone clears the inbox.
- [`make test-hr`](../../apps/portal/tests/hr.mjs) uses Chromium with a New York browser time zone and a Hanoi office. It creates a QA profile, sends, reissues and revokes a message, then checks two editors. The first changes 09:00 to 09:15. The second receives 409, reloads the saved time and original room, then applies a new room. Each run leaves a synthetic QA profile and its appointment in the local database.
- [`make test-login`](../../apps/portal/tests/login.mjs) checks that an invitee opening `/hr` sees a denial and makes no HR data requests. Direct API access returns 403. The existing layout and service status suites cover the personal portal.
- The one-use HR link is a local fixture. Only the local CLI can issue it. The exchange is disabled outside `APP_ENV=local`. Treat Mailpit as a private development inbox. Corporate sign-in and later assignment changes are separate milestones.
