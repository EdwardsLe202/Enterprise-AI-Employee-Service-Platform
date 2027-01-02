# Frontend architecture · Enterprise AI Employee Service Platform

[Overview](01-project-brief.md) · [Requirements](02-prd.md) · [Workflows](03-diagram-flow.md) · [Architecture](04-system-architecture.md) · [Data](05-database-design.md) · [API](06-api-specification.md) · [Roadmap](07-implementation-plan.md) · [Structure](08-project-structure.md) · [Frontend](09-frontend-architecture.md) · [Backend](10-backend-architecture.md)

**Proposal v0.2.1 · December 25, 2026**

[ADR 0002 · Portal frontend stack](../adr/0002-portal-frontend-stack.md) · [ADR 0003 · API requests and server state](../adr/0003-portal-api-requests.md)

An opens an invitation on a phone, checks the schedule and asks about device pickup. IT uses the same portal on a desktop to confirm handover. Both see consistent forms and status indicators. Current permissions determine navigation and actions.

## UI-01 · Screen map and interaction notes

Follow [An from invitation to Q&A](../design/ui-01/README.md#an-opens-an-invitation) or [IT from the handover list to a receipt](../design/ui-01/README.md#it-verifies-a-device). Each map identifies permission checks, data changes and [recovery actions](../design/ui-01/README.md#recovery-and-accessibility).

### Wireframes by viewport

[Open the local prototype](../design/ui-01/README.md#try-the-wireframes) to try the interactions. Use the [theme comparison](../design/ui-01/compare.html) from a local checkout to see both styles. The screenshots below show the light theme. Use the selector at the bottom of the prototype to switch scenarios.

| Screen and design intent | 360 px | 1440 px |
|---|---|---|
| **A1 · Invitation.** Explain what verification unlocks. Keep the request button and expired invitation help together. | [Mobile](../design/ui-01/screens/invite-360.png) | [Desktop](../design/ui-01/screens/invite-1440.png) |
| **A2 · Verification.** Keep the code in one field. Place resend and HR help below the main action. | [Mobile](../design/ui-01/screens/code-360.png) | [Desktop](../design/ui-01/screens/code-1440.png) |
| **A3 · Schedule.** Show the local time, location and manager before the task list. Place suggested questions below the meeting on small screens. | [Mobile](../design/ui-01/screens/schedule-360.png) | [Desktop](../design/ui-01/screens/schedule-1440.png) |
| **A4 · Q&A.** Keep each citation beside the answer it supports. Preserve verified parts if another source disappears. | [Mobile](../design/ui-01/screens/chat-360.png) | [Desktop](../design/ui-01/screens/chat-1440.png) |
| **I1 · IT list.** Keep each person's time, code and asset together when the row stacks. | [Mobile](../design/ui-01/screens/it-360.png) | [Desktop](../design/ui-01/screens/it-1440.png) |
| **I2 · Device check.** Keep the reserved codes beside the form on desktop and above it on mobile. | [Mobile](../design/ui-01/screens/match-360.png) | [Desktop](../design/ui-01/screens/match-1440.png) |
| **I3 · Confirmation.** Repeat the details in a dialog. Put initial focus on returning to the checks. | [Mobile](../design/ui-01/screens/review-360.png) | [Desktop](../design/ui-01/screens/review-1440.png) |

![Desktop schedule showing An's 09:00 appointment with Hà at first-floor reception and links to questions](../design/ui-01/screens/schedule-1440.png)

**Test scenarios.** Include expired invitations, retries, empty and unavailable schedules, lost citation access, swapped asset tags, stale reservations and duplicate confirmation. The [walkthrough report](../reports/ui-01-ui-ux-design.md) records the steps and separates prototype observations from server checks planned for integration.

## UI-02 · Design system

[Shared CSS](../../apps/portal/src/app/globals.css) defines the portal's visual conventions. Tailwind CSS 4 reads the same variables through `@theme inline`. Light is the default. The theme control sets `data-theme="dark"` on the document root for the current page. Keep roles independent of employee permissions.

| Use | Convention |
|---|---|
| Page and panels | Use `bg-page`, `bg-surface` and `bg-raised` with `text-ink` or `text-muted`. Use `border-line` for decorative dividers and `border-field` for essential control outlines. |
| Type | The Vietnamese document loads the Latin and Vietnamese subsets of Be Vietnam Pro at weights 400 and 600. Use `text-heading` for the page title, `text-body` for prose, `text-label` for controls and `text-caption` for secondary information. Allow wrapping and preserve the space above diacritics. |
| Spacing | The base step is 0.25rem. Use `gap-2` inside controls, `gap-3` or `gap-4` for related content and `px-gutter` for responsive page edges. Let controls wrap or stack on narrow screens. |
| Actions | Buttons have a minimum target of 2.75rem in each dimension. Pair `bg-action` and `hover:bg-action-hover` with `text-on-action`. Keep the visible focus outline. When using `aria-disabled` to preserve focus, block activation in the handler. |
| Status | Pair `text-info`, `text-success`, `text-warning` and `text-error` with distinct symbols and Vietnamese messages. Announce updates through a status region. Limit nonessential animation to `motion-safe`. |

The [verification report](../reports/ui-02-design-system.md) includes screenshots and keyboard checks for both themes.

## UI-03 · Component boundaries

The [portal configuration](../../apps/portal/components.json) uses the [manual shadcn/ui setup](https://ui.shadcn.com/docs/installation/manual) with Tailwind 4 and the existing portal palette. The local button, label, input and card in `src/components/ui` use native elements or Radix. Keep their visible names, focus indicators and control sizes when adding variants. Add dialogs and tables when a workflow needs them.

Use `CodeForm` for six-digit input. The caller supplies the instructions, action label and asynchronous verification callback. The form keeps leading zeros, associates errors with the field and guards pending submissions. Session creation, expiry rules and navigation belong to the feature. Pass either an appointment or a feedback state to `ScheduleCard`. Only recoverable errors accept a retry callback.

See the [component test report](../reports/ui-03-ui-component-library.md).

## UI-04 · Public and workspace layouts

The Vietnamese root layout supplies fonts, theme variables and page titles. The status page at `/` and invitation preview at `/invitation` share a public layout. The workspace at `/dashboard` has a separate header, collapsible navigation and content area. Parenthesized folders group routes without adding URL segments. The theme survives client navigation and resets on reload.

The [UI-04 report](../reports/ui-04-application-layout.md) records the earlier fixture layouts. [Plan 02](../reports/invitation-login.md) replaced those previews. The invitation reads a token from the URL fragment once and clears the fragment. The workspace layout checks the cookie against `GET /me` before rendering. The browser fetches personal data through a same-origin allowlist. The API checks authorization in each transaction.

The dashboard opens the later of the office's current date and the employee's start date. Choosing another date filters appointments. Tasks belong to the entire onboarding checklist. A failed read offers retry and a successful empty response shows an empty day. Clear private state when the tab is hidden and reload on return.

## Web application structure

```text
apps/portal/src/
├── app/                         # App Router pages, layouts and route handlers
│   ├── (auth)/invitation/
│   ├── (workspace)/             # dashboard/, hr/ and manager/
│   ├── api/v1/[...path]/        # Same-origin allowlist
│   └── health/ready/
├── components/                  # ui/, shared/, layouts/ and navigation/
├── features/
│   ├── auth/                    # Session checks, invitation flow and context
│   ├── documents/
│   │   ├── library.tsx          # HR search, filters and cursor navigation
│   │   ├── import-panel.tsx     # File selection, results and failed rows
│   │   ├── draft-form.tsx       # Shared applicability and file previews
│   │   ├── review.tsx           # History, revision uploads and decisions
│   │   ├── evidence.tsx         # Clause sources and dependent FAQs
│   │   ├── queries.ts           # TanStack Query reads, writes and refresh
│   │   ├── api.ts               # Same-origin document requests
│   │   ├── use-draft.ts         # React Hook Form and file selection
│   │   └── validation.ts        # UTF-8, evidence and form schemas
│   └── onboarding/
│       ├── dashboard/           # Date-specific schedules and shared tasks
│       ├── labels.ts            # Shared onboarding labels
│       ├── manager/
│       │   ├── manager-board.tsx  # List, filters and selection
│       │   ├── report-details.tsx # Meetings and tasks by owner
│       │   ├── use-reports.ts     # Refresh and task completion
│       │   ├── api.ts             # List and completion requests
│       │   ├── types.ts           # Response and mutation types
│       │   └── time.ts            # Office time formatting
│       └── hr/
│           ├── board.tsx        # Directory and filters
│           ├── editor.tsx       # Dialog and actions
│           ├── forms/           # Form components and schemas.ts
│           ├── api.ts           # Typed endpoint calls
│           ├── types.ts         # Directory, employee and appointment types
│           ├── queries.ts       # Query keys, mutations and invalidation
│           ├── changes.ts       # Request bodies and idempotency keys
│           └── use-editor.ts    # Editor state and conflict handling
├── lib/
│   ├── api.ts                   # Readiness probe
│   ├── http.ts                  # Same-origin fetch, timeout, CSRF and HTTP errors
│   └── query-client.ts          # Query and mutation defaults
└── providers/
    └── workspace-queries.tsx    # One cache per verified workspace
```

Route groups `(auth)` and `(workspace)` allow different layouts. Add future workspace pages such as chat, bookings, devices, tickets, leave, support, IT, security and reports under `(workspace)` as their plans land. For example, `src/app/(workspace)/chat/page.tsx` appears at `/chat`. Server requests follow the [API specification](06-api-specification.md).

## Building a new screen

1. A page in `app/` selects the layout, reads route parameters and renders feature components. Use Server Components for initial content where appropriate. Run interactions such as code entry, dialogs and message submission in the browser.
2. Keep JSX in `.tsx` components. Put feature-specific types, API functions, hooks, validation and data transformations in adjacent `.ts` files. Follow the [dashboard](../../apps/portal/src/features/onboarding/dashboard/) for a read-only screen or [HR](../../apps/portal/src/features/onboarding/hr/) for editable records.
3. Call [`workspaceJson`](../../apps/portal/src/lib/http.ts) from the feature's `api.ts`. Include server-side filters in query keys and pass the query signal to the request. Use mutations for writes. Refresh affected lists and details after success. Keep credentials out of keys and authentication requests outside the cache.
4. Move components shared across screens to `components/`. Share the confirmation button but keep cancellation eligibility in `features/bookings/`.
5. Test loading, populated, empty, partial response, offline and revoked access states before connecting another feature. Place tests next to the code they cover.

## Shared UI

| Component | Approach | Verification |
|---|---|---|
| Colors, typography and spacing | Use semantic CSS variables for background, text, errors, warnings and success. Reuse them in Tailwind CSS. | Show all Vietnamese diacritics. Pair colors with labels or icons. |
| UI library | Use shadcn/ui for buttons, inputs and dialogs. Add components only as screens need them. | Closing a dialog returns focus to its trigger. Keyboard controls work. |
| Forms | Use React Hook Form and Zod for multi-field validation. Preserve input after a server conflict. | Identify the field to fix. Save only after renewed confirmation. |
| Server data | Use [TanStack Query over `fetch`](../adr/0003-portal-api-requests.md) for dashboard, HR and manager requests. Clear the query client when the workspace unmounts. | After An signs out and Bình signs in using the same browser, Bình sees none of An's schedules or tickets. |
| Mobile and desktop | Collapse navigation on narrow screens. Keep key information, confirmation and errors visible without horizontal page scrolling. | Test at 360, 768 and 1440 pixels, with enlarged text and keyboard input. |

## Navigation by session

| User | Main destinations | Key restrictions |
|---|---|---|
| Invitee | Schedule, tasks and Q&A. Add bookings and tickets at milestone 2. | No leave balance or software requests. |
| Activated employee | Also personal leave and assigned devices. | Software requests require an active device assignment. |
| Line manager | Direct reports, welcome appointments and onboarding tasks. | Management alone grants no access to private tickets. |
| HR | Assigned profiles, appointments, documents, tickets and reports. | Stay within current scope. |
| IT Helpdesk | Inventory, handovers, IT tickets and installation. | Installation requires valid approval. |
| Security | Review queue and remediation verification. | Cannot report installation on IT's behalf. |

**Current behavior.** The table describes destinations planned across milestones. UI-05 uses `GET /me` capabilities to filter a fixed list of implemented links. Schedule and Help require `view_own_schedule`. The Tasks section also requires `view_own_tasks`. [HR onboarding](../reports/hr-onboarding.md) requires `manage_onboarding`. [HR policy management](../reports/policy-portal.md) at `/hr/documents` requires `manage_documents`. Uploads and previews stay in the active workspace. A rejected version triggers a fresh preview and history before another decision. Changes to `hr_offices` invalidate open HR forms. [My team](../reports/manager-tasks.md) requires `view_reports`. The visible board rechecks direct reports every five seconds and when opening a record. The list and details use the same response so a lost assignment removes both together. See [ADR 0004](../adr/0004-manager-access.md). Missing permissions hide the workspace. Add each new destination with both an allowed case and a denied case. The API must reauthorize every object read and write.

The workspace clears private content before checking a changed session. Other tabs receive a signal on sign-in and sign-out. A visible tab checks for server-side revocation every 30 seconds. See the [session and menu matrix](../reports/ui-05-role-based-navigation.md) for live and simulated coverage.

## Example of An asking about the schedule and pickup

- Show one copy of the question with a pending indicator. Prevent repeat submissions until the response arrives.
- Match each part to its own source. Display office-local times. If the schedule API fails, show only verified guidance.
- Refetch cited sections from the server. If HR revoked a document, remove stale content and notify An.
- Retain temporary session history only. Define separate API contracts before implementing streaming or long-term history.

See the [six UI plans](../plans/README.md#ui) for sequencing and tests.
