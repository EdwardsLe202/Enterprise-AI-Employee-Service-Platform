# Integrate corporate sign-in

[Phase 2 · Accounts, support tickets and device pickup](README.md#services) · [Week 5](../specs/07-implementation-plan.md#week-5) · Estimated time · 6 hours

**Deliverable** · A test corporate sign-in flow and identity isolation tests.

**Prerequisites** · [Sign in by invitation and display the schedule](02-invitation-login.md)

**Suggested locations** · `services/api/app/modules/auth/` · `apps/portal/src/app/(auth)/login/` · `apps/portal/src/features/auth/`

## Implementation steps

- [ ] Set up a development-only mock identity provider and two accounts with the same name.
- [ ] Connect the sign-in page and callback. Validate the login request and match the verified issuer and identifier.
- [ ] Create account sessions distinct from invitation sessions. Test logout, locked accounts and mismatched login responses.

Check both `GET /auth/login` and `GET /auth/callback`. Link profiles only by the verified `issuer` and `subject` pair.

## Acceptance criteria

- [ ] Test two people with identical names. Never merge accounts automatically. Block tenant changes and identities already linked to someone else.

**References** · [Sign-in and profiles](../specs/06-api-specification.md#sign-in) · [Database design](../specs/05-database-design.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md)

**Next** · [Let HR activate employee accounts](13-employee-activation.md)
