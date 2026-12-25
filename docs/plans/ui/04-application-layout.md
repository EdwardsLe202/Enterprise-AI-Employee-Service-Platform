# Build sign-in and workspace layouts

[UI track](../README.md#ui) · [Frontend architecture](../../specs/09-frontend-architecture.md) · [Sign in by invitation and display the schedule](../02-invitation-login.md)

**Prerequisites** · [Build reusable UI components](03-ui-component-library.md)

**Deliverable** · Two shared layouts and a responsive sample schedule.

**Locations** · `apps/portal/src/app/(auth)/` · `apps/portal/src/app/(workspace)/` · `apps/portal/src/components/layouts/`

## Tasks

- [ ] Create the root layout with language, typography and shared settings. Separate simple authentication routes from workspace navigation. Preserve the status page and health checks.
- [ ] Build the header, collapsible menu, page heading and content area. Ensure logical tab order. Escape closes mobile navigation and restores focus.
- [ ] Put a sample schedule at `/dashboard`. Include loading, error, retry and empty states. Keep An's name and permissions out of production logic.

## Acceptance criteria

- [ ] Open `/invitation` and `/dashboard` directly at 360, 768 and 1440 pixels. Exclude parenthesized route groups from URLs and prevent duplicate routes.
- [ ] Save layout test results. When integrating sessions, block unverified access to private pages.

**Next** · [Sign in by invitation and display the schedule](../02-invitation-login.md)
