# Backend architecture · Enterprise AI Employee Service Platform

[Overview](01-project-brief.md) · [Requirements](02-prd.md) · [Workflows](03-diagram-flow.md) · [Architecture](04-system-architecture.md) · [Data](05-database-design.md) · [API](06-api-specification.md) · [Roadmap](07-implementation-plan.md) · [Structure](08-project-structure.md) · [Frontend](09-frontend-architecture.md) · [Backend](10-backend-architecture.md)

**Proposal v0.2.1 · December 25, 2026**

Start with **one FastAPI application organized by business domain**. Move deferrable work such as document indexing to a worker when needed. PostgreSQL is the source of truth for authorization, transactions and current state.

## API structure

```text
services/api/
├── app/
│   ├── main.py
│   ├── health.py
│   ├── core/                 # Settings, authentication, errors and logging
│   ├── db/                   # Connections, sessions and transactions
│   ├── middleware/           # HTTP request tracing
│   ├── events/               # Transactional event recording
│   ├── modules/
│   │   ├── auth/
│   │   ├── employees/
│   │   ├── onboarding/
│   │   ├── documents/
│   │   ├── chat/
│   │   ├── bookings/
│   │   ├── inventory/
│   │   ├── tickets/
│   │   ├── software_requests/
│   │   ├── approvals/
│   │   ├── leave/
│   │   ├── reports/
│   │   └── predictions/
│   └── shared/               # Small shared utilities such as idempotency checks
├── migrations/
├── tests/
├── alembic.ini
├── pyproject.toml
└── Dockerfile
```

`main.py` mounts business routers under `/api/v1`. Keep `/health/live` and `/health/ready` outside that prefix. Public routes follow the [API specification](06-api-specification.md) even when internal directory names differ.

### Which files does a module need?

For `modules/tickets/`, start with the first three files. Add others when rules or queries warrant separation.

| File | Responsibility | Example |
|---|---|---|
| `router.py` | Handle HTTP, read sessions, call business logic and return responses. | Accept `POST /tickets`. |
| `schemas.py` | Validate inputs and restrict output fields. | Reject browser-supplied sender identity. |
| `service.py` | Coordinate operations and transaction boundaries. | Allow cancellation only for eligible tickets. |
| `permissions.py` | Check caller and current scope. | The old team loses access on transfer. |
| `repository.py` | Read, lock and write within the tenant and service transaction. | Lock a ticket when IT replies as An cancels. |
| `models.py` | Map tables and relationships. | Tickets, messages and version history. |
| `exceptions.py` | Define domain errors for shared HTTP handling. | Return 409 for a stale version. |
| `events.py` | Build minimal event payloads. | Transfers need only status and relevant teams. |

## Coordination between modules

| Workflow | Owner | Coordination |
|---|---|---|
| Invitation and activation | `auth` manages sessions and accounts. `employees` owns profiles and relationships. | Activation closes invitation sessions and preserves the profile. |
| Device booking | `bookings` manages bookings and batch proposals. `inventory` tracks devices and assignments. | Read welcome appointments from `onboarding` before reserving. |
| Software installation | `software_requests` manages revisions and attempts. `approvals` owns Security decisions. | `tickets` owns conversation and closure rules. Separate first response from approval and installation. |
| Q&A | `chat` coordinates requests. `documents` verifies current sources. | Personal data modules supply only authorized information. |
| Reports and predictions | `reports` limits scope. `predictions` reads features and retrieves predictions. | Ticket submission continues during model failure. |

Call the owning module's public functions. Never bypass rules by writing directly to another module's tables. Use one transaction in the coordinating service for multi-table changes. Repositories must never commit independently.

### When two people book the last place

1. The router reads the session and validates the payload. `bookings` checks current access and looks up the idempotency key.
2. Lock the profile, schedule, relevant slots and device in the order specified by the [database design](05-database-design.md). Recheck versions, welcome appointments, capacity and device holder.
3. If eligible, save the booking, attempt and event. If full, commit the failed attempt and corresponding event before returning 409. Roll back the entire transaction on technical errors.
4. Return the booking code only after commit. On retry, recheck permission and read the saved result without emitting another event.

## Boundaries between API, worker and AI

- `services/api/app/modules/documents/` determines approved revisions, effective dates and readership. The API creates an indexing request atomically with the document change.
- `services/worker/` consumes a durable queue. PostgreSQL suffices at the first milestone without Kafka. Track attempts, retry safely and skip revoked revisions. The worker may reuse backend data access through a declared dependency. The API must never import worker startup code.
- `packages/contracts/` describes exchanged tasks and events. Version each contract and supply test examples. Avoid copying full database models into this package.
- `packages/ai/src/employee_ai/` contains `rag/` for chunking, embedding, retrieval, ranking, generation and citation. Add `agents/`, `tools/`, `guardrails/`, `providers/`, `prompts/` and `observability/` as their features arrive.
- The API passes authorization filters to queries and verifies sources before model input, answer delivery and citation access. Agents use only approved tools through an authorization gateway. Only authorized users can confirm writes.

## Checks before UI integration

| Level | Location | Required evidence |
|---|---|---|
| Module | `services/api/tests/` | Reject invalid permissions, versions, expiry and transitions. |
| Shared libraries | `packages/ai/tests/`, `tests/contracts/` | Packages work independently of applications. Producers and consumers agree on data. |
| Integration | `tests/integration/` | Verify locking, duplicate writes and worker recovery against test PostgreSQL. |
| End to end | `tests/e2e/`, `tests/security/` | The browser, API and stored records reflect the same authorized outcome. |

Start [basic automated checks](../plans/00-project-bootstrap.md) in week one. Extend [release tests](../plans/75-release-tests.md) to cover data, permissions, upgrades and rollback.
