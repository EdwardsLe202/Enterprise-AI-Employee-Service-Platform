# UI-02 · Portal design system verification

[Plan](../plans/ui/02-design-system.md) · [Frontend conventions](../specs/09-frontend-architecture.md#ui-02--design-system) · [Browser tests](../../apps/portal/tests/status.mjs)

## What changed

The running Next.js status page uses the light and dark palettes from the UI-01 studies. The theme control changes the page without initiating a readiness check. Reloading returns to light mode. The status page still calls `/health/ready`. Sign-in, schedules and chat remain separate plans.

## Captures

The captures use a fixed browser clock and intercepted readiness responses. Each shows keyboard focus on the retry control. The last row shows enlarged text and includes content below the fold.

| State | Fixture | Light | Dark |
|---|---|---|---|
| Checking | Pending request, 360 px | [Light](ui-02/light-360-100-checking.png) | [Dark](ui-02/dark-360-100-checking.png) |
| Ready | HTTP 200, 1440 px | [Light](ui-02/light-1440-100-ready.png) | [Dark](ui-02/dark-1440-100-ready.png) |
| Database unavailable | HTTP 503, 360 px | [Light](ui-02/light-360-100-unavailable.png) | [Dark](ui-02/dark-360-100-unavailable.png) |
| API unreachable | HTTP 502, 320 px with 200% root text | [Light](ui-02/light-320-200-unreachable.png) | [Dark](ui-02/dark-320-200-unreachable.png) |

## Reproduce

Start the local stack as described in the [project README](../../README.md). Use Node 24 in `apps/portal`.

```sh
npm ci
npx playwright install chromium
npm run test:status
```

The tests expect `http://127.0.0.1:3000`. Set `PORTAL_URL` to another local portal URL if needed. To capture the full matrix, run `STATUS_SCREENSHOTS=artifacts/status npm run test:status`. The browser suite runs separately from `make check`.

## Results · December 26, 2026

- `make check` passed the Docker builds, TypeScript checks, Python lint and formatting, 8 API tests and 12 integration tests.
- All eight Chromium cases passed. Both themes were tested at 1440 and 360 px with default text, then at 360 and 320 px with the root font size doubled. A fixed-width graphic initially caused horizontal scrolling at 360 px with doubled text. Limiting its width and allowing the main grid to shrink resolved the issue.
- The tests checked Vietnamese headings and font loading, tab order, visible focus, control sizes, reduced-motion layouts, rejection of repeated activation while checking and recovery after both failures. Each theme passed 26 color-pair checks. Text requires at least 4.5 to 1, and control borders and focus indicators require at least 3 to 1 on the tested solid surfaces.
- A separate live browser check received HTTP 200 on first load and on retry after switching to dark mode. No service was stopped to reproduce an error.

These checks do not establish full accessibility conformance. They do not measure every pixel of the decorative artwork or cover screen readers, Safari, Firefox or physical devices.
