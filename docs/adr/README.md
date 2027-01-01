# Architecture decision records

| Record | Decision | Implementation |
|---|---|---|
| [0001 · Local development environment](0001-local-bootstrap.md) | Run the portal, API, database and test mailbox with Compose. | In use |
| [0002 · Portal frontend stack](0002-portal-frontend-stack.md) | Build the portal with Next.js App Router, React, TypeScript, Tailwind CSS and local shadcn/ui components. Use React Hook Form and Zod for multi-field forms. | In use |
| [0003 · Portal API requests and server state](0003-portal-api-requests.md) | Use TanStack Query over same-origin `fetch` for workspace data. | In use on the dashboard, HR and manager screens |
| [0004 · Manager access](0004-manager-access.md) | Check the effective assignment on every onboarding read and write. | In use |
| [0005 · Policy originals and publication](0005-policy-originals.md) | Keep small Markdown originals private and enqueue indexing with each publication decision. | API implemented, worker pending |
| [0006 · MinIO policy originals](0006-minio-originals.md) | Keep new originals in private MinIO storage and revision metadata in PostgreSQL. | Superseded by 0007. |
| [0007 · SeaweedFS policy originals](0007-seaweedfs-originals.md) | Use SeaweedFS locally and in CI through an S3 adapter. Add native Google Cloud Storage support at the cloud milestone. | Implemented locally and configured for CI. |

Add a numbered record when a choice affects multiple features or changes an
existing architectural decision. Explain the problem, the choice and its
trade-offs. Link the relevant specification and distinguish what runs today
from work still planned. If a decision changes, link its replacement from the
original record so readers can trace the reasoning.
