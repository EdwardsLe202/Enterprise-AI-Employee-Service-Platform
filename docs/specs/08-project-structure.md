# Project structure · Enterprise AI Employee Service Platform

[Overview](01-project-brief.md) · [Requirements](02-prd.md) · [Workflows](03-diagram-flow.md) · [Architecture](04-system-architecture.md) · [Data](05-database-design.md) · [API](06-api-specification.md) · [Roadmap](07-implementation-plan.md) · [Structure](08-project-structure.md) · [Frontend](09-frontend-architecture.md) · [Backend](10-backend-architecture.md)

**Proposal v0.2.1 · December 25, 2026**

Code and documentation share one Git repository. Start with the portal, one FastAPI application, PostgreSQL and a test mailbox. Add the worker and AI library when you implement document search. Create directories as work requires them.

## Target directory tree

```text
.
├── .github/workflows/       # Automated checks and later releases
├── apps/portal/             # Next.js portal
├── services/
│   ├── api/                 # API and business rules
│   └── worker/              # Background tasks such as indexing
├── packages/
│   ├── ai/                  # Retrieval, answer generation and tool orchestration
│   └── contracts/           # Shared message schemas
├── data-platform/
│   ├── ingestion/           # Event ingestion
│   ├── streaming/           # Stream processing
│   ├── batch/               # Batch processing
│   ├── orchestration/       # Scheduling and backfills
│   ├── lakehouse/           # Table definitions and partitioning
│   ├── quality/             # Input validation
│   └── reconciliation/      # Reconciliation with operational data
├── ml/
│   ├── datasets/            # Dataset generation, splitting and documentation
│   ├── features/            # Training and inference features
│   ├── training/            # Training, baselines and model registration
│   ├── evaluation/          # Prediction and classification evaluation
│   ├── serving/             # Inference code
│   ├── monitoring/          # Model monitoring
│   └── notebooks/           # Reproducible exploratory analysis
├── evaluations/             # Assistant response and action evaluation
│   ├── datasets/
│   ├── rag/
│   └── agents/
├── infra/                   # Infrastructure provisioning and service configuration
├── deploy/                  # Application, model and policy deployment
├── tests/                   # Cross-component tests
├── fixtures/                # Small synthetic datasets and generators
├── scripts/                 # Repeatable development commands
├── docs/                    # specs, plans, adr, runbooks, reports
├── .dockerignore
├── .editorconfig
├── .env.example
├── .gitignore
├── .pre-commit-config.yaml
├── compose.yaml
├── Makefile
├── pyproject.toml
├── uv.lock
└── README.md
```

## When to add each component

| Stage | Create or extend | First test |
|---|---|---|
| [Bootstrap](../plans/00-project-bootstrap.md) | Web, API, tests, configuration and GitHub checks | Open the status page, stop PostgreSQL and restart it. |
| [Shared UI](../plans/README.md#ui) | Layouts, forms and visibility rules | Use the keyboard to enter the portal and view a schedule on a small screen. |
| [Indexing](../plans/06-policy-indexing.md) | `services/worker/`, `packages/ai/` and task contracts in `packages/contracts/` | API and worker read the same task schema. Reruns create no duplicates. |
| [Answer evaluation](../plans/11-first-demo.md) | `evaluations/datasets/` and `evaluations/rag/` | Detect an answer citing the wrong section. |
| [Event data](../plans/31-event-contract.md) | Event contracts and `data-platform/` | Replaying an event leaves queue depth unchanged. |
| [Prediction](../plans/42-response-labels.md) | `ml/` | A ticket opened at 09:10 and answered at 09:12 has a two-minute wait. |
| [Release](../plans/66-service-packaging.md) | Extend `infra/`, `deploy/` and existing tests | Rebuild a clean environment and rehearse rollback. |

## Packaging and code sharing

- **Web** uses npm and `apps/portal/package-lock.json`. Build the image from `apps/portal/`. Browser requests use same-origin API paths.
- **Python** uses one root uv workspace. Start with `services/api`. Add `services/worker`, `packages/ai` and `packages/contracts` as you create them. Members have individual `pyproject.toml` files and share the root `uv.lock`. Declare internal dependencies explicitly and install only the groups each process needs.
- **Docker** builds the API and worker from the repository root to access the lockfile and shared packages. Give each service a Dockerfile. Copy only required code and configuration. Exclude secrets, large datasets, outputs and local environments from build contexts.
- **Data and ML jobs** use separate environments for conflicting libraries or Python versions. Communicate via defined contracts. Ticket creation in the API requires neither Spark nor training libraries.
- **Avoid circular dependencies.** API and worker can share packages. AI and contract packages must never import application code. The API has final authority over user actions.

## Where should files go?

| Question | Location |
|---|---|
| Testing a function, component or router in isolation? | Alongside its component, for example `services/api/tests/`, `packages/ai/tests/`, `ml/tests/` or `apps/portal/src/features/chat/`. |
| Need PostgreSQL, multiple processes or a browser? | Choose `tests/integration/`, `tests/contracts/`, `tests/e2e/`, `tests/security/`, `tests/load/` or `tests/smoke/` according to the test goal. |
| Measuring answer quality, intent classification or predictions? | Keep citation and tool evaluations in `evaluations/` and classifier and prediction metrics in `ml/evaluation/`. |
| Provisioning infrastructure or releasing applications? | Terraform, Ansible and observability in `infra/`. Helm, KServe and deployment policies in `deploy/`. |
| Which reports belong in Git? | Only redacted handover material in `docs/reports/`. Put generated files in local `artifacts/` or separate storage. Record versions and reproduction steps. Keep real employee data out of Git. |
| Documenting decisions or incidents? | Record rationale in `docs/adr/` and operating and recovery procedures in `docs/runbooks/`. |

**End-to-end example.** HR approves a guide in the portal. The API stores the decision and pending job. The worker reads the job and calls the AI library to index the document. When An asks a question, the API authorizes the request, retrieves sources through the library and returns a response. An independent evaluator checks whether the citation points to the correct section.
