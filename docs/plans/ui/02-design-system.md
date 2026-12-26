# Define colors, typography and spacing

[UI track](../README.md#ui) · [Frontend architecture](../../specs/09-frontend-architecture.md) · [Bootstrap the project](../00-project-bootstrap.md)

**Prerequisites** · [Map An's journey](01-ui-ux-design.md)

**Deliverable** · Shared colors, typography and spacing for sign-in, schedules, tickets and chat.

**Locations** · `apps/portal/src/app/globals.css` · `apps/portal/src/app/layout.tsx`

[Frontend conventions](../../specs/09-frontend-architecture.md#ui-02--design-system) · [Screenshots and test results](../../reports/ui-02-design-system.md)

## Tasks

- [x] Set the page language to Vietnamese. Choose a font supporting all diacritics and define styles for headings, body, labels and captions.
- [x] Define CSS variables for surfaces, text, borders, focus, success, warnings and errors. Apply consistently with Tailwind CSS. Avoid role-specific colors.
- [x] Choose spacing and button sizes. Apply them to the bootstrap status page and check text contrast. Retest every variable in dark mode if supported.

## Acceptance criteria

- [x] Zoom text to 200% and tab through buttons. Preserve Vietnamese diacritics and focus indicators. Convey state beyond color alone.
- [x] Save screenshots of ready, checking and interrupted states. Document conventions in the frontend specification.

**Next** · [Build reusable UI components](03-ui-component-library.md)
