# UI-04 · Invitation and workspace verification

[Plan](../plans/ui/04-application-layout.md) · [Architecture](../specs/09-frontend-architecture.md#ui-04--public-and-workspace-layouts) · [Browser tests](../../apps/portal/tests/layout.mjs)

## Try the preview

Open [the invitation](http://localhost:3000/invitation). Request the sample code, enter any incorrect six digits, press Enter, then type `042715` and press Enter again. The field selects the rejected value for replacement. No email is sent and no session is created.

Open [the dashboard](http://localhost:3000/dashboard) directly. The selector below the cards switches between sample data, pending, empty, unavailable and expired states. Retry simulates a successful refresh. The appointment, timestamp, advice and task are synthetic. The questions expand to show static answers. Returning to the invitation only navigates away.

## Files and responsibilities

| Path under `apps/portal/src` | Responsibility |
|---|---|
| `app/layout.tsx` and `app/theme-toggle.tsx` | Use Vietnamese metadata and keep the theme button in sync across routes. |
| `components/layouts` | Share the brand, public backdrop, workspace header and page heading. |
| `app/(auth)` and `features/auth` | Render the invitation and handle the sample code locally with the UI-03 form. |
| `app/(workspace)` and `features/onboarding` | Show the appointment, task, help and state controls. Keep the sample identity in `sample.ts`. |
| `components/shared/code-form.tsx` | Adjust character spacing to fit all six digits in narrow fields. |

## Results · December 26, 2026

| Width | Light | Dark | Example captures |
|---|---|---|---|
| 360 px | Passed | Passed | [Invitation](ui-04/invitation-360-light.png) · [Incorrect code](ui-04/incorrect-360-dark.png) |
| 768 px | Passed | Passed | [Tablet workspace](ui-04/dashboard-768-dark.png) |
| 1440 px | Passed | Passed | [Desktop workspace](ui-04/dashboard-1440-light.png) |
| 360 px, doubled text | Passed | Untested | [Six visible digits](ui-04/code-360-enlarged.png) |

- All seven Chromium layout tests and eight status tests passed against the Docker build. The six standard cases checked direct loads, keyboard correction, theme retention, help navigation, hidden appointment details, refresh and retry. On mobile, Escape returned focus to the menu button. The enlarged case checked page width and the input's own scroll width.
- The initial test checked text across the entire document immediately after selecting a state. The final assertion waits for feedback in the main content and verifies that the greeting, host, task and location have disappeared. Visual inspection caught clipped placeholder marks at doubled text. The input now reduces spacing and the banner uses a solid background on very narrow cards.
- The production route list contains `/`, `/invitation`, `/dashboard` and `/health/ready`. Requests including either parenthesized folder returned 404. Live readiness returned HTTP 200. All four local services were healthy.
- `make check` passed TypeScript, five component tests, the production build, Python checks, eight API tests and twelve integration tests. A separate local build stalled inside the sandbox and passed when rerun outside it.

## Reproduce

Run `make check` at the repository root. Start the local stack per the [README](../../README.md). From `apps/portal` with Node 24, run the following commands.

```sh
npm ci
npx playwright install chromium
npm run test:status
LAYOUT_SCREENSHOTS=artifacts/layout npm run test:layout
```

The browser suites run separately from CI. Set `PORTAL_URL` to override `http://127.0.0.1:3000`. Screen readers, physical devices and browsers other than Chromium were not tested.

## Session integration

These routes intentionally allow direct access to fixtures. Remove the preview controls and sample verification before connecting real accounts. [Core plan 02](../plans/02-invitation-login.md) must deny private reads without a valid session and recheck authorization on the server.
