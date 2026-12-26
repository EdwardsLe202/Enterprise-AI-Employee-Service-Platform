# UI-03 · Component verification

[Plan](../plans/ui/03-ui-component-library.md) · [Design conventions](../specs/09-frontend-architecture.md#ui-03--component-boundaries)

## Scope

- `components.json` and `tsconfig.json` configure the registry and source aliases. `src/lib/utils.ts` combines conditional Tailwind classes.
- `src/components/ui` contains the four themed controls. The status page uses the shared button for retry.
- `src/components/shared` contains the verification form, feedback panel and appointment card. Each takes data and callbacks from its caller. No component calls an authentication service or stores session data.
- The portal Docker build runs the adjacent component tests before the production build. The test runner stays in the build stage.

## Reproduce

In `apps/portal` with Node 24, run `npm ci`, `npm run test:components` and `npm run typecheck`. Run `make check` from the repository root for the Docker and backend checks.

| Component | Fixture | Expected behavior |
|---|---|---|
| Code form | Incorrect, then correct | Announce the field error, select the code and preserve a leading zero on replacement. |
| Code form | Pending, then expired | Repeated Enter presses and clicks submit once. Restore focus for a new code. |
| Code form | Malformed input and a failed request | Skip the callback on malformed input and allow retry after a failed request. |
| Schedule | Ready, loading, denied or empty | Render only the current state's content. Discard the previous appointment on expiry. |
| Schedule | Recoverable error | Expose an alert and a keyboard-accessible retry action. |

All five Vitest cases passed in jsdom. These checks cover focus and accessibility markup. They cannot confirm spoken output on a screen reader. Route integration and responsive browser checks belong to UI-04. Live authentication belongs to [core plan 02](../plans/02-invitation-login.md).

The first Docker dependency download stopped on a connection reset. A clean retry of `make check` passed the portal tests and build, lint, eight API tests and twelve integration tests. All eight `npm run test:status` cases passed against the local production build with simulated readiness responses.
