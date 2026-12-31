# Plan 02 · Invitation sign-in and personal schedules

[Plan](../plans/02-invitation-login.md) · [Local setup](../../README.md#sign-in-through-mailpit) · [API contract](../specs/06-api-specification.md#sign-in)

## Request flow

1. `make invite` runs [the local HR fixture](../../fixtures/invite.py) inside the API container. It creates a one-minute session for the seeded HR account, calls `POST /api/v1/hr/employees/{employee_id}/invitations` and revokes that session on exit. The API verifies the account, HR grant, office scope, origin and CSRF token before checking the operation key. Replaying the same key and payload returns the original reference. Changing the content returns 409.
2. The [invitation service](../../services/api/app/modules/auth/invitations.py) closes prior invitations and invitation sessions for that profile. Mailpit receives a link with the secret in the fragment. The [portal](../../apps/portal/src/features/auth/invitation.tsx) removes the fragment and keeps the token in memory. Requesting a code sends a second email to the address stored with the invitation. Unknown, expired, revoked and rate-limited links receive the same 202 response shape with an unusable challenge.
3. [Verification](../../services/api/app/modules/auth/sessions.py) locks the invitation before the challenge. It checks the profile, expiry, attempts and verifier before consuming a code and inserting a session in one transaction. Incorrect attempts commit before the 401 response. A new code supersedes older challenges. Server-side session expiry is capped by invitation expiry.
4. The workspace checks `GET /me` on the server. The [same-origin route](../../apps/portal/src/app/api/v1/[...path]/route.ts) forwards only allowed portal endpoints. The [dashboard](../../apps/portal/src/features/onboarding/dashboard/dashboard.tsx) uses the verified profile to request appointments and the permitted checklist. Each read checks the session and invitation again, using the verified tenant and employee in the same database transaction. The schedule defaults to the office's current date when the API receives no date. The portal selects the start date for a future hire. Tasks span the full onboarding period.
5. Sign-out sends `DELETE /auth/session` with the session's CSRF token. The API revokes the session and expires its `HttpOnly`, `Secure`, `SameSite=Lax` cookie. The portal returns to the invitation page. Direct access without a valid session redirects there too.

## Data and settings

[Migration 005](../../services/api/migrations/versions/005_invitation_login.py) adds tenant-scoped invitations, challenges, sessions, operations and append-only audit records. [Migration 006](../../services/api/migrations/versions/006_invitation_events.py) records issuance events. No code, link or recipient goes into the event payload. Database credentials and the independent `AUTH_SECRET` stay in local configuration. The API stores keyed verifiers for codes and bearer credentials. Mailpit contains the actual test messages. Treat inbox access as privileged.

| Setting | Local default |
|---|---|
| `INVITATION_TTL_HOURS` | 72 hours |
| `OTP_TTL_SECONDS` | 300 seconds |
| `OTP_MAX_FAILURES` | 5 incorrect attempts per challenge |
| `OTP_SEND_LIMIT` and `OTP_WINDOW_SECONDS` | 3 messages per invitation in 600 seconds |
| `SESSION_TTL_SECONDS` | 28,800 seconds, capped by invitation expiry |

These values are configurable local choices. Use `localhost` for the portal because browser writes must match the configured origin. For custom host ports, set `PORTAL_URL` and `MAILPIT_URL` to the corresponding loopback origins for browser tests.

## Verification · December 26, 2026

| Command | Result |
|---|---|
| `make check` | Docker builds, TypeScript, Ruff, 5 component tests, 9 API tests and 24 PostgreSQL integration tests passed. |
| `make up` and `make smoke` | Migrations applied, health checks passed and Mailpit received the smoke message. |
| `npm run test:status` and `npm run test:layout` in `apps/portal` | 8 status cases and 7 public layout cases passed in Chromium. |
| `make test-login` | One browser scenario passed with two real local email exchanges and two signed-out profiles. |

[Integration tests](../../tests/integration/test_invitation.py) use the restricted database login and intercept SMTP. Simultaneous verification returned one 200 and one 401 with exactly one session. Tests also cover wrong codes, resend, replay, expiry, revocation, reissue, role scope, activation, stale session context, CSRF, unauthorized profile selection and schedule failure. The same employee UUID in a second tenant resolved to David and Minh.

The [browser test](../../apps/portal/tests/login.mjs) uses Mailpit and PostgreSQL. An corrected an incorrect code, saw Hà and the 09:00 appointment, checked an empty day, recovered from a simulated 503 and signed out. Bình then saw the 10:00 appointment in meeting room B in the same tab. This exposed a fragment-only navigation bug. The invitation screen now handles hash changes. The test also covers 360, 768 and 1440 px, both themes, mobile Escape focus and enlarged code input.

## Limits and rollback

This build targets local Mailpit and synthetic data. Corporate sign-in, a full HR interface and role-based navigation are separate plans. Delivery uses SMTP directly for invitations and a background task for codes. A process failure can interrupt delivery. PostgreSQL and SMTP do not share an atomic commit. The outbox records issuance only. There is no durable mail worker or external mail integration. Browser tests run separately from the Docker checks. Other browsers and screen readers remain untested.

To roll back the application, restore the previous portal and API together and keep the additive tables. Downgrading the schema drops authentication history. Rehearse that only on a disposable database.
