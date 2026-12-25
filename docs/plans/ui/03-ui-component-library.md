# Build reusable UI components

[UI track](../README.md#ui) · [Frontend architecture](../../specs/09-frontend-architecture.md) · [Sign in by invitation and display the schedule](../02-invitation-login.md)

**Prerequisites** · [Define colors, typography and spacing](02-design-system.md)

**Deliverable** · Components for code entry, appointment cards and status messages.

**Locations** · `apps/portal/src/components/ui/` · `apps/portal/src/components/shared/`

## Tasks

- [ ] Initialize shadcn/ui with the portal configuration. Start with buttons, labels, inputs and cards. Add dialogs and tables when workflows require confirmation.
- [ ] Provide loading, empty, denied and retryable error states. Associate errors with fields. Disable repeated submissions while pending.
- [ ] Test the code form and schedule card with pending, successful and expired fixtures. Pass content to shared components as props. Keep session logic in the sign-in feature.

## Acceptance criteria

- [ ] Submit by keyboard, enter an incorrect code and correct it. Errors must be announced, focus retained and repeated presses submitted only once.
- [ ] Keep component tests next to the UI code. Reuse the components for sign-in and schedules.

**Next** · [Build sign-in and workspace layouts](04-application-layout.md)
