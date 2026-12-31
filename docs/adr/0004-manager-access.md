# 0004 · Manager access after an HR transfer

**Adopted December 31, 2026** · [Database design](../specs/05-database-design.md) · [Plan 04](../plans/04-manager-tasks.md)

## Context

HR can schedule a change while both managers have the portal open. Hà and Mai
may both have manager permissions for Hanoi. Only one of them manages An at
a given instant. Changing the displayed appointment date must never restore
an earlier manager's access.

## Decision

Use the current office grant and the reporting relationship at database
statement time. Each [manager read](../../services/api/app/modules/onboarding/manager.py)
selects the assignment, appointments and tasks in one query. The old interval
ends exactly when the new one starts. At that instant only the new manager qualifies.

[HR transfers](../../services/api/app/modules/employees/transfers.py) and task
completion take the same transaction lock per tenant and employee. Recheck the
assignment after acquiring the lock. PostgreSQL policies also restrict the
columns and rows that each operation can update. Only manager-owned greeting,
team introduction and first-week tasks qualify for manual completion.

## Consequences

The next request enforces a committed change as soon as it takes effect.
An open [manager view](../../apps/portal/src/features/onboarding/manager/use-reports.ts)
checks every five seconds while visible and also refreshes on selection.
It keeps only the selected ID and derives the detail panel from the latest
successful list. This adds one request per visible board each interval. A
previously rendered record can remain visible until the next refresh finishes.
The API independently rechecks every action, including retries.
