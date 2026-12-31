# 0002 · Portal frontend stack

**Adopted · Recorded December 31, 2026** · [Frontend architecture](../specs/09-frontend-architecture.md) · [UI plans](../plans/README.md#ui)

## Context

Employees open invitations on phones. HR edits appointments on larger screens.
Both workflows need Vietnamese text, keyboard access and consistent feedback.
The workspace also needs to check the session before showing private content.

## Decision

Use **Next.js 16 App Router, React 19 and strict TypeScript** in
[`apps/portal`](../../apps/portal/). Keep routing and layouts in `src/app`.
The [workspace layout](../../apps/portal/src/app/%28workspace%29/layout.tsx)
checks the session on the server. Use Client Components for interactions such
as entering a code or editing an appointment. Keep display rules and API
calls in feature modules. See [ADR 0003](0003-portal-api-requests.md) for data access.

Use **Tailwind CSS 4** with semantic variables in
[`globals.css`](../../apps/portal/src/app/globals.css). Define both themes there
so a change to a surface or focus color applies across screens. Use CSS Modules
for feature-specific layouts. Use Be Vietnam Pro for Vietnamese text and
Lucide for icons.

Maintain **shadcn/ui** components as [local source](../../apps/portal/src/components/ui/)
using native controls and Radix primitives. Use `class-variance-authority` for
variants. The [`cn` helper](../../apps/portal/src/lib/utils.ts) combines conditional
classes with `clsx` and resolves conflicting utilities with `tailwind-merge`.
Keep reusable workflows such as `CodeForm` and `ScheduleCard` in
`src/components/shared`.

Use **React Hook Form** for field registration and validation feedback in the
[HR profile and appointment forms](../../apps/portal/src/features/onboarding/hr/forms/).
Define **Zod** schemas in TypeScript so we can test cross-field rules and
office time conversion without rendering a form. Simple actions such as
confirming a revocation use native forms. FastAPI validates every write.

## Consequences

The same Next.js application serves pages and handles same-origin API routes.
This keeps the internal API address on the server and requires a running
Next.js server. A static export alone would lose those request-time checks.

Owning the UI source lets us adapt controls to both themes and Vietnamese
labels. We also own accessibility and upgrade checks. Test keyboard and error
behavior with Vitest and Testing Library, then verify complete browser flows
with Playwright. See the [component checks](../reports/ui-03-ui-component-library.md).

The [manifest](../../apps/portal/package.json) lists direct dependencies.
The [npm lockfile](../../apps/portal/package-lock.json) pins exact versions.
