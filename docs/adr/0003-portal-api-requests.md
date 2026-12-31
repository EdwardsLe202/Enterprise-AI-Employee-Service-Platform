# 0003 · Portal API requests and server state

**Adopted December 31, 2026** · [Frontend stack](0002-portal-frontend-stack.md) · [API specification](../specs/06-api-specification.md)

## Context

The dashboard and HR screens previously managed loading, errors and refreshes locally.
As more screens share data, a change to an appointment can leave a list and
its detail view out of sync. An account switch or a change in office access
can also make previously loaded data private to someone else.

## Decision

Use **TanStack Query** (`@tanstack/react-query`) for workspace data in the
browser and **`fetch`** for HTTP. The [dashboard](../../apps/portal/src/features/onboarding/dashboard/use-dashboard.ts)
keys appointments by date and shares one checklist across dates. The
[HR hooks](../../apps/portal/src/features/onboarding/hr/queries.ts) separate
the directory, filtered employee lists and individual records.

| Layer | Responsibility |
|---|---|
| Feature hooks | Use `useQuery` for reads and `useMutation` for writes. Include filters, dates and pagination in query keys. Keep unsaved form values in the component. |
| Feature API functions | Pass the query cancellation signal to [`workspaceJson`](../../apps/portal/src/lib/http.ts). It supplies `X-CSRF-Token` and throws `ApiError` on HTTP failure. Use `Idempotency-Key` for HR writes. |
| Next.js route handler | Forward only [allowed methods, paths and headers](../../apps/portal/src/app/api/v1/%5B...path%5D/route.ts) from same-origin `/api/v1` requests to FastAPI. Keep `API_INTERNAL_URL` on the server. |
| FastAPI | Authorize each read and write against current permissions and enforce version and idempotency checks. |

Keep [authentication](../../apps/portal/src/features/auth/api.ts), workspace revalidation and
[readiness probe](0001-local-bootstrap.md#connection-checks) independent of the
query cache. These checks determine whether the portal can show content.

## Consequences

TanStack Query centralizes loading, refresh and cancellation logic that each
screen would otherwise implement separately. The trade-off is maintaining
query keys and deciding when to discard cached results. For example, after
saving an appointment, invalidate both the employee detail and any list
showing appointment counts. On a version conflict (`409`), reload the current
record and require confirmation before resubmitting. Disable automatic write
retries to avoid replaying an action without the user's knowledge.

HTTP `no-store` and the in-memory query cache need separate controls. Scope
the query client to the [verified workspace](../../apps/portal/src/features/auth/workspace.tsx).
On sign-out, account change or loss of access, hide private views, cancel
pending reads and discard the old cache. Ignore late results from the old
session. Keep private data in memory and credentials out of query keys.

The [provider](../../apps/portal/src/providers/workspace-queries.tsx) owns a
[query client](../../apps/portal/src/lib/query-client.ts) for each verified
workspace. The [regression tests](../../apps/portal/src/features/onboarding/queries.test.tsx)
cover delayed responses across sessions, denied reads and refreshes after writes.
A [manual retry](../../apps/portal/src/features/onboarding/hr/changes.ts)
reuses the original idempotency key and payload while the form intent is unchanged.

See TanStack's guides to [query functions](https://tanstack.com/query/latest/docs/framework/react/guides/query-functions)
and [invalidation after mutations](https://tanstack.com/query/latest/docs/framework/react/guides/invalidations-from-mutations).
