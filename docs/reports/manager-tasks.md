# Plan 04 · Who can see An's onboarding checklist?

[Plan and acceptance criteria](../plans/04-manager-tasks.md) · [Access decision](../adr/0004-manager-access.md) · [API](../specs/06-api-specification.md#sign-in)

## What changed

1. Hà opens **Nhóm của tôi** and selects An. The 09:00 welcome meeting and three tasks appear. Hà can confirm the greeting. Reading the guide belongs to An and device pickup belongs to IT.
2. Linh opens An's HR record, chooses **Đổi quản lý** and selects Mai. Leaving the time blank applies the change immediately. A future time uses the employee's office time zone.
3. Once the change takes effect, Hà's next detail request returns `404`. The open page removes An on refresh, and Bình remains visible. Mai can open An and complete the greeting. Choosing an older meeting date cannot recover access.

| Before | HR action | After |
|---|---|---|
| [Hà on desktop](manager-tasks/manager.png) · [Hà on mobile](manager-tasks/manager-mobile.png) | [Transfer form](manager-tasks/transfer.png) | [Hà loses access](manager-tasks/previous-manager.png) · [Mai completes the greeting](manager-tasks/completed.png) |

## Where to change things

### Portal

| File | Responsibility |
|---|---|
| [destinations.ts](../../apps/portal/src/components/navigation/destinations.ts) and [page.tsx](../../apps/portal/src/app/%28workspace%29/manager/page.tsx) | Show the menu link for `view_reports` and render the board at `/manager`. |
| [manager-board.tsx](../../apps/portal/src/features/onboarding/manager/manager-board.tsx) | Lay out the list, date filter, pages, refresh button and empty or denied states with Tailwind. |
| [report-details.tsx](../../apps/portal/src/features/onboarding/manager/report-details.tsx) | Show meetings, progress and tasks grouped by owner. Ask for confirmation before completing a task. |
| [use-reports.ts](../../apps/portal/src/features/onboarding/manager/use-reports.ts) | Use TanStack Query to load the list, recheck selection, refresh every five seconds while visible and update the list after a write. Keep one selected ID so removing the row also removes the detail. |
| [api.ts](../../apps/portal/src/features/onboarding/manager/api.ts) and [route.ts](../../apps/portal/src/app/api/v1/%5B...path%5D/route.ts) | Send list and completion requests through the portal. The Next.js route permits specific paths and methods. The list already contains the detail data. |
| [types.ts](../../apps/portal/src/features/onboarding/manager/types.ts), [time.ts](../../apps/portal/src/features/onboarding/manager/time.ts) and [labels.ts](../../apps/portal/src/features/onboarding/labels.ts) | Define response fields, format office time and share Vietnamese labels with the employee dashboard. |
| [transfer-form.tsx](../../apps/portal/src/features/onboarding/hr/forms/transfer-form.tsx) and [schemas.ts](../../apps/portal/src/features/onboarding/hr/forms/schemas.ts) | Let HR choose a different manager, department and effective time. React Hook Form and Zod validate the inputs. |
| [changes.ts](../../apps/portal/src/features/onboarding/hr/changes.ts) and [use-editor.ts](../../apps/portal/src/features/onboarding/hr/use-editor.ts) | Send the version HR saw, keep the key for an identical retry and handle conflicts in the HR editor. |

### API and database

| File | Responsibility |
|---|---|
| [sessions.py](../../services/api/app/modules/auth/sessions.py) and [local.py](../../services/api/app/modules/auth/local.py) | Resolve office grants and exchange local Mailpit links for sessions. The HR and manager links have different purposes. |
| [manager.py](../../services/api/app/modules/onboarding/manager.py) | Read current direct reports, read one onboarding profile and complete eligible manager tasks. Limit responses to onboarding fields. Leave balances, private tickets and invitation data stay out. |
| [hr.py](../../services/api/app/modules/employees/hr.py) and [transfers.py](../../services/api/app/modules/employees/transfers.py) | Show HR the latest assignment, including a scheduled one. Close the old interval, open the new one and increment the profile version in one transaction. |
| [access.py](../../services/api/app/modules/onboarding/access.py) | Check session and write headers. Serialize completion and transfer for the same employee. Record an accepted operation, audit entry and event once. |
| [008_manager_tasks.py](../../services/api/migrations/versions/008_manager_tasks.py) | Restrict which rows and columns the API database role can update. Recheck manager, task code and ownership on completion. |
| [contracts.py](../../services/api/app/contracts.py) and [main.py](../../services/api/app/main.py) | Describe shared authentication, headers, errors and examples in OpenAPI and register the routes. |

## Try the transfer locally

Follow the [local setup](../../README.md#first-run). The shortest repeatable check is `make test-manager` after installing the [Chromium prerequisites](../../README.md#sign-in-through-mailpit). The [test script](../../tests/security/manager.sh) creates and removes its own Compose project. Override ports with `MANAGER_WEB_PORT`, `MANAGER_API_PORT` and `MANAGER_MAIL_PORT`. Set `MANAGER_SCREENSHOTS` to a local directory to save the five screenshots.

For a manual run, use a fresh synthetic stack. The following commands send separate single-use links to [Mailpit](http://localhost:8025).

```sh
make up
make seed
make hr-login
make manager-login MANAGER=ha
make manager-login MANAGER=mai
```

Open the newest messages for `linh@example.test`, `ha@example.test` and `mai@example.test` in three separate browser profiles. The links expire in 15 minutes. Follow the steps above with `EMP001`. A manual change persists across seeds.

## Swagger UI

Open [Swagger UI](http://localhost:8000/docs) on the same localhost hostname as the signed-in portal. Under **Authentication**, use **Try it out** on `GET /api/v1/me`. The browser sends the session cookie. Use IDs from the signed-in user's list or HR directory. Keep all credentials out of logs and screenshots.

For writes, the browser origin must match the configured portal origin. The default API docs use a different port. For a disposable local test stack, sign in through the normal portal and run this additional API instance in the same Compose project. Stop it with Ctrl+C after testing.

```sh
docker compose run --rm --no-deps -p 127.0.0.1:14824:8000 -e PORTAL_ORIGIN=http://localhost:14824 api
```

Use [the test instance](http://localhost:14824/docs) with the same browser profile. Supply the current `/me` value for `X-CSRF-Token` and one new UUID for `Idempotency-Key` per confirmed action. Send `{}` for an eligible task. For the HR transfer, use the latest profile version, a different manager ID, a department ID and `"now"` for `valid_from_at`.

## Verification on December 31, 2026

| Check | Observed result |
|---|---|
| `make check` | TypeScript, production Next.js build and Ruff passed. All 26 portal, 10 API and 39 integration tests passed. Two HR date format assertions initially failed. Preserving the existing UTC offset format fixed both. |
| [Manager integration tests](../../tests/integration/test_manager.py) | Verified access one microsecond before, at and after the scheduled boundary in PostgreSQL. HTTP checks covered immediate transfer, former manager reads, writes and retries, revoked grants, tenant isolation and blocked device pickup even with an incorrect manager owner. |
| `make test-manager` · [Chromium scenario](../../apps/portal/tests/manager.mjs) | All three users stayed signed in independently. After transfer, Hà received 404 and Mai received 200 for the same record. Both the open detail and a reload excluded An for Hà. Only the greeting was completed by Mai. |
| `make smoke`, `make test-hr`, `make test-login`, `npm run test:layout`, `npm run test:status` | Passed. The login test initially expected Hà on a stack where An had already moved to Mai. Repeating on the original fixture passed. All seven layout and eight status cases passed. |
| [OpenAPI test](../../services/api/tests/test_manager_contracts.py) and Swagger UI | Inspected all 11 affected operations. Try it out returned 200 for session, directory, list and detail reads, 201 for profile creation and transfer, 200 for completion and 401 for intentionally invalid HR and manager links. Valid sign-ins ran through the portal. |

**Limits.** Browser checks used Chromium and local synthetic accounts. Corporate sign-in and other browsers were outside this run. A newly created HR profile starts its first assignment at office midnight on the start date and may have no tasks. A transfer must follow the latest assignment start. This screen completes existing tasks. Creating task templates and recording IT handover are separate workflows.
