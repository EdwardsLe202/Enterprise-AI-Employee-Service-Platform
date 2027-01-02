# System architecture · Enterprise AI Employee Service Platform

[Overview](01-project-brief.md) · [Requirements](02-prd.md) · [Workflows](03-diagram-flow.md) · [Architecture](04-system-architecture.md) · [Data](05-database-design.md) · [API](06-api-specification.md) · [Roadmap](07-implementation-plan.md) · [Structure](08-project-structure.md) · [Frontend](09-frontend-architecture.md) · [Backend](10-backend-architecture.md)

**Proposal v0.2.1 · December 25, 2026**

An must see HR's updates immediately, even before the end-of-day report runs. Business services therefore read schedules directly from PostgreSQL. Document search, predictions and reports can refresh independently.

The API and worker share [AI libraries and data contracts](08-project-structure.md). Introduce the worker at the first indexing step for background document processing. During chat the API checks access and calls the AI library directly. See [frontend flows](09-frontend-architecture.md) and [backend module boundaries](10-backend-architecture.md).

## 1. Target architecture

Each block represents a responsibility. At the first two milestones, one modular FastAPI application handles business functions. Dashed lines show milestone 3 experiments. The detailed diagram below traces model inputs.

```mermaid
flowchart TD
    U["Employees, managers, HR, IT and Security"] --> W["Next.js portal"]
    W --> A["FastAPI validates sessions and access"]
    A --> B["Schedules, devices, tickets and approvals"]
    A --> R["Split intents and select sources"]
    R --> P["Search authorized policies"]
    R -->|Read profiles| B
    P --> Q[("Qdrant")]
    P --> L["LLM paraphrases verified passages"]
    B --> D[("PostgreSQL and business events")]
    I["Document indexing worker"] -->|Fetch work and verify revision| D
    A -->|Store and verify originals| F[("Private object storage · SeaweedFS locally")]
    I -->|Read revision bytes| F
    I -->|Write validated index entries| Q
    B -.-> O["OR-Tools proposes schedules"]
    R -.-> G["LangGraph and MCP gateway"]
    G -.->|Read or draft only| B
    G -.->|Find and open sources| P
    D -.-> E["Event streams and data storage"]
    E -.-> M["Train and serve prediction models"]
    B -.->|Get estimates when available| M
```

**Reading the diagram.** Arrows represent service calls or data transfers. Answers return through FastAPI, which rechecks permissions, validates sources and inserts original values for each intent. Compare rule-based and LangGraph orchestration on the same questions. Use one approach per turn.

**Policy storage status.** The API validates each new original, streams it to ClamAV and verifies the stored bytes before committing. [ADR 0007](../adr/0007-seaweedfs-originals.md) uses SeaweedFS for local development and CI. Google Cloud Storage is planned for the GCP milestone.

## 2. Components by milestone

| Milestone | Running components | Checks before proceeding |
|---|---|---|
| 1 · Lookup | Docker Compose runs Next.js, FastAPI, PostgreSQL, a test mailbox, [SeaweedFS](../adr/0007-seaweedfs-originals.md), indexing worker, Qdrant, BGE-M3 encoder and llama.cpp. Split intents with rules. | Change An's appointment and ask again. Try another person's schedule and a revoked source. Verify drafts create no tickets. |
| 2 · MVP | Enable scheduling, inventory, ticket and approval modules in FastAPI. Save changes and events atomically. Run pytest and capture redacted conversation traces in Langfuse. | Start with fixtures. Test contention for the last slot, repeated cancellation and revocation during installation. Ticket submission survives a full analytics outage. |
| 3 · Experiments | Enable event processing, batch jobs, training, agents, optimization and test deployments independently. Evaluate [question classification](02-prd.md#intent-classification) separately if data permits. | Compare with baselines. Record settings, cost, errors and decisions to retain or replace components under the [scoring rubric](02-prd.md#scoring). |

## 3. Data sources and decision authority

| Question | Authoritative source | Missing data or revoked permission |
|---|---|---|
| “Who will meet me tomorrow and when?” | The profile service reads the current schedule and reporting relationship from PostgreSQL. | Report that verification failed. Never reuse a time from earlier chat. |
| “How do I pick up my device?” | Private object storage holds new originals. PostgreSQL holds earlier inline Markdown, scope, revisions and effective dates. Qdrant finds relevant sections. | Exclude invalid sources and suggest HR if conflicts persist. |
| “Is my pickup booked?” | The booking service checks stored codes. OR-Tools only [suggests pickup times](02-prd.md#batch-scheduling). | Show a proposal until a code exists. Never claim a confirmed booking. |
| “Is DBeaver installed?” | The ticket service reads Helpdesk's recorded result for that device independently of Security's decision. | After approval show “Approved, awaiting installation”. After denied reapproval on an installed device show “Remediation required” until resolved. |
| “How soon will IT reply?” | The prediction service uses data from immediately before creation. | Show only status for missing queue depth, lag over 60 seconds or invalid predictions. |

**Reads and writes.** Identify users from sessions and recheck relationships for every object. When HR changes a manager, deny the former manager access on the next read. Check the current document revision even on an old link.

### 3.1. Commit booking results and events together

On confirmation, verify access and operation keys for bookings, tickets and installation decisions. In one PostgreSQL transaction check version and capacity, save the result, update history and write an outbox event. Debezium publishes only committed events.

| Outcome | Event aggregate | Persisted change |
|---|---|---|
| `BOOKING_CONFIRMED` | `BOOKING` | Create the booking, reserve the device and consume one place. |
| `BOOKING_REJECTED_NO_CAPACITY` | `BOOKING_ATTEMPT` | Record the rejected confirmation and reason. Preserve existing booking, inventory and capacity. |
| `BOOKING_CANCELLED` | `BOOKING` | Cancel and release the device and place exactly once. |
| `BOOKING_RESCHEDULED` | `BOOKING` | Reserve the new place and release the old one atomically. Record one rescheduling event. |

**Capacity failures are persisted outcomes.** When two people confirm the final place, one gets a code. The other transaction still commits one rejection and an event for Flink. Apply the same rule to rescheduling. Browsing, denied access and welcome conflicts never count as capacity failures.

**Technical errors.** On rollback, discard both business and outbox writes. After an uncertain disconnect, look up the original operation key. Replaying a saved operation rechecks access and returns its result without new attempts or events. A fresh booking attempt requires a new confirmation.

## 4. Data, predictions and reporting at milestone 3

```mermaid
flowchart TD
    DB[("PostgreSQL and outbox")] --> CDC["Debezium reads changes"]
    CDC --> K["Kafka delivers events"]
    K --> F["Flink validates versions and deduplicates"]
    F --> FE["Feast Push and Redis"]
    F --> CEP["Flink CEP detects two capacity failures"]
    K --> RAW["Raw event store"]
    RAW --> SP["Airflow orchestrates Spark"]
    SP --> ICE[("Iceberg stores three layers")]
    ICE --> TR["Trino reconciles both stores"]
    DB --> TR
    TR --> RP["Report at cutoff"]
    ICE --> T["Kubeflow Pipelines and MLflow"]
    DB -->|History known at prediction time| T
    T -->|Approved model| KS["KServe"]
    API["FastAPI creates a ticket"] --> P["P50 and P90 prediction"]
    P --> FE
    P --> KS
```

### 4.1. Shared event structure

Each event identifies the changed object. Reuse this envelope for `TICKET`, `BOOKING`, `BOOKING_ATTEMPT`, `APPROVAL`, `EMPLOYEE` and `DOCUMENT`. Ticket IDs are needed only for ticket events. In this example An confirms a newly full slot before contacting IT. Text inside `< >` describes values to supply.

```json
{
  "event_id": "<capacity rejection event>",
  "event_type": "BOOKING_REJECTED_NO_CAPACITY",
  "tenant_id": "<An's tenant>",
  "aggregate_type": "BOOKING_ATTEMPT",
  "aggregate_id": "<An's booking attempt>",
  "aggregate_version": 1,
  "schema_version": 1,
  "occurred_at": "2027-01-04T09:30:00+07:00",
  "correlation_id": "<booking operation sequence>",
  "payload": {
    "employee_id": "<An's profile>",
    "office_id": "<Hanoi office>"
  }
}
```

| Field | Convention |
|---|---|
| `event_id`, `event_type` | Unique event ID and outcome name. Preserve the ID on replay for consumer deduplication. |
| `tenant_id`, `aggregate_type`, `aggregate_id` | Together identify an object within a tenant. For `TICKET` use the ticket ID. For a capacity rejection use the attempt ID even without a booking. |
| `aggregate_version`, `schema_version` | The first increases with each change to the object. The second identifies the schema for decoding the event. |
| `occurred_at`, `correlation_id` | Time with zone and a trace identifier linking request steps. Consumers add `received_at` to measure lag. Use the correlation ID for tracing only. |
| `payload` | Minimal event-specific data. Booking events include employee and office IDs. Use the new pickup office to identify successful rescheduling. |

### 4.2. Detecting two capacity failures

After deduplicating by `event_id`, Flink CEP groups by `tenant_id`, `payload.employee_id` and `payload.office_id`. Use `occurred_at` as event time. Two `BOOKING_REJECTED_NO_CAPACITY` events with distinct attempt IDs at most ten minutes apart trigger an IT suggestion. An intervening `BOOKING_CONFIRMED` or `BOOKING_RESCHEDULED` resets the sequence. Cancellation is not a capacity failure.

**Test.** Attempt A fails at 09:30. Replay at 09:31 counts only once. Failure B at 09:40 qualifies for a suggestion. If An booked or rescheduled at 09:35, B starts a new sequence. Neither case creates a ticket automatically.

### 4.3. Ticket processing and prediction

1. **Online counts.** For `TICKET` events, Flink compares each ticket's previous and current states. A transfer before response decreases the old team's count and increases the new team's. Flag affected counts as unavailable on version gaps and reconcile with source data. Booking events have no effect on ticket counts.
2. **Per-ticket snapshots.** Immediately before saving, the API reads queue depth through Feast when available. Store the value, original team and completeness cutoff with the ticket. Request KServe inference on the snapshot after commit. When a new ticket increases the count from three to four, its model input is three. Skip prediction if reading fails.
3. **Reporting.** Iceberg stores raw data, clean historical data and report tables. Quarantine batches missing keys before publication. Trino reconciles with PostgreSQL at the same cutoff. DataHub traces metrics to the batch and original source.
4. **Model training and selection.** Join history known at creation with first responses observed by cutoff. Compare LightGBM against two historical quantiles under the [prediction evaluation method](02-prd.md#wait-time-prediction). MLflow records versions, metrics and costs. Evidently distinguishes bad batches from sustained drift. Retrain only with sufficient labels and observed degradation. Retain the previous model if the candidate fails.

## 5. Vietnamese assistant

- **Source selection.** “How many days of leave do I have and how do I apply?” needs both the balance API and policy documents. Compare [multi-intent classification](02-prd.md#intent-classification) with the original rules. Predictions grant no access. Ask for clarification before proposing actions at low confidence.
- **Document retrieval.** Filter by tenant, office, audience and date before retrieval. Test semantic search, hybrid BM25 search and reranking in sequence. Verify each passage before model input. Replay indexing by document ID and revision. HR revocation takes effect even if the queue stops.
- **Assistant permissions.** LangGraph selects the policy or support agent. The MCP gateway applies the [tool permission matrix](02-prd.md#assistant-permissions) and checks current user rights. Support uses `get_my_leave_balance` for the balance. Policy uses `search_policy` and `open_document` for procedures. Both share one turn budget. Tools only read authorized data or prepare drafts. Business services require the correct actor for submissions, approvals and outcome confirmations.

## 6. Release and recovery

GitHub Actions checks API and web from week one. Extend it with boundary and authorization tests before release. Sign artifacts with Cosign and enforce deployment policy with Kyverno. Provision the GCP test environment with Terraform and Ansible, deploy to Kubernetes with Helm, supply credentials from a secret store and save the selected model in GCS. Restore on a clean machine, record costs and release resources.

Under Locust load, track replica counts adjusted by KEDA. Follow a Prometheus alert in Grafana through an OpenTelemetry trace ID in Jaeger to Loki logs and redacted Langfuse call sequences. Never store invitation codes, verification codes or raw ticket text.

If a release reports 08:30 after the time changed to 09:00, stop rollout and automatically restore a compatible application and configuration. Recheck the time, revoked permissions and saved tickets before resuming traffic. Preserve current business data. Record affected requests, recovery duration and results in the [evidence index](02-prd.md#scoring).
