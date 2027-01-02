# Database design · Enterprise AI Employee Service Platform

[Overview](01-project-brief.md) · [Requirements](02-prd.md) · [Workflows](03-diagram-flow.md) · [Architecture](04-system-architecture.md) · [Data](05-database-design.md) · [API](06-api-specification.md) · [Roadmap](07-implementation-plan.md) · [Structure](08-project-structure.md) · [Frontend](09-frontend-architecture.md) · [Backend](10-backend-architecture.md)

**Proposal v0.2.1 · December 25, 2026**

An keeps one profile ID from opening the invitation through device pickup and software requests. When managers or devices change, preserve history and recheck profile access.

## 1. Data conventions

PostgreSQL stores business data and change history.

- `tenants` has primary key `id`. Other tables have `tenant_id` referencing `tenants.id`, `id` and `created_at` by default. Unless specified otherwise, the primary key (PK) is `(tenant_id, id)`. The tables below omit common columns.
- All foreign keys (FKs) between tenant tables pair `tenant_id` with the referenced ID. For example, `tickets(tenant_id, requester_id) → employees(tenant_id, id)`. Unique constraints, written as `U(...)`, and indexes start with `tenant_id` unless explicitly stated otherwise.
- Internal IDs and foreign keys use `uuid`. Actor columns such as `created_by`, `confirmed_by` and `verified_by` reference `employees` in the same tenant. Use `*_at` fields with `timestamptz` and `*_date` fields with `date`. Versions are positive integers. Status codes use `text` constrained by `CHECK`. A `?` marks nullable columns. Other descriptive fields default to `text`.
- Mutable objects have `version bigint` starting at 1. Condition updates on the version read. Append history only. Disabling accounts must never cascade into deletion of profiles, decisions or history.
- In diagrams, `||` means exactly one, `o|` zero or one and `o{` zero or more. Diagrams show core relationships. Tables and rules describe additional actor relationships.

**Composite keys.** To verify both object ID and owner, add a unique constraint on the exact referenced columns. For example, `invitations` has `U(id, employee_id)` so `sessions(tenant_id, invitation_id, employee_id)` always references the correct employee's invitation. Apply this pattern to accounts, device holders and approved revisions.

**Tenant isolation.** Derive tenant and actor from the verified session. Use PostgreSQL Row Level Security on business tables with tenant context per transaction. Deny missing context. The application account must neither own tables nor bypass policies. Services must still check each profile, document, ticket and device. Clear session context before returning connections to the pool.

## 2. One profile, two sign-in methods

`employees.id` identifies a new hire even before day one. Invitation expiry leaves An's schedules and tickets intact because they reference this profile.

```mermaid
erDiagram
    tenants ||--o{ offices : "contains"
    offices ||--o{ employees : "current office"
    employees ||--o{ invitations : "receives"
    invitations ||--o{ otp_challenges : "verifies"
    employees ||--o| accounts : "activates"
    employees ||--o{ sessions : "signs in"
    employees ||--o{ role_grants : "receives"
    employees ||--o{ assignments : "employment history"
    departments ||--o{ assignments : "department membership"
```

| Table | Key business columns | Rules |
|---|---|---|
| `tenants` | `code, name` | `code` is globally unique. |
| `offices` | `code, name, timezone` | `U(code)`. For example, HN uses `Asia/Ho_Chi_Minh`. |
| `departments` | `code, name` | `U(code)`. An employee's department may differ from the team receiving a ticket. |
| `employees` | `employee_no, display_name, office_id, lifecycle, start_date, version` | `U(employee_no)`. Proposed stages are `PRE_HIRE`, `ONBOARDING`, `ACTIVE`, `OFFBOARDING` and `INACTIVE`. Access also depends on session and account state. |
| `assignments` | `employee_id, department_id, manager_id?, valid_from_at, valid_to_at?, recorded_at` | Employee and manager both reference `employees`. No self-management or overlapping assignments for an employee. |
| `invitations` | `employee_id, code, recipient, token_digest, expires_at, revoked_at?` | `U(code)`. At most one unrevoked invitation per profile. Close the previous one on reissue. |
| `otp_challenges` | `invitation_id, verifier, expires_at, consumed_at?, failed_count int` | Check expiry and mark consumption atomically. Never store plaintext one-time codes. |
| `accounts` | `employee_id, issuer, subject, activated_at, disabled_at?` | `U(employee_id)`, `U(issuer, subject)`. Link profiles by verified identity. Never match automatically by name. |
| `sessions` | `employee_id, invitation_id?, account_id?, expires_at, revoked_at?` | Require exactly one sign-in source. Include `employee_id` in the composite FK to bind it to the correct profile. |
| `role_grants` | `employee_id, role_code, office_id?, granted_at, revoked_at?` | Tenant or office scope. MVP roles are `EMPLOYEE`, `HR_OPERATIONS`, `LINE_MANAGER`, `IT_HELPDESK` and `SECURITY`. |
| `onboarding_tasks` | `employee_id, task_code, label, responsible_role, due_at?, completed_at?, completed_by?` | `U(employee_id, task_code)`. Only authorized users mark tasks complete. IT handover completes the pickup task. |
| `leave_balances` | `employee_id, period_start_date, remaining_days numeric(7,2), as_of_at` | `U(employee_id, period_start_date)`. Simulated HR data, read-only for the activated account holder. |

**Activating An's account.** Lock An's profile, link the account, grant employee permissions and revoke invitations and invitation sessions atomically. An signs in again with the corporate account. Before activation, the invitation allows schedule access, authorized guides, device booking and ordinary tickets. A row in `employees` alone grants no employee permissions.

**Manager changes.** Close the previous interval at the effective time and start the next one. Access to welcome schedules and tasks requires both `LINE_MANAGER` and a current direct reporting relationship. For historical reports use the relationship at event time. If An transfers on the 15th, late events from the 14th still belong to the old team.

[Migration 008](../../services/api/migrations/versions/008_manager_tasks.py) restricts HR updates to the profile version and assignment end time. Manager updates can set the completion time and actor once for eligible tasks. [ADR 0004](../adr/0004-manager-access.md) describes how both operations coordinate and why the appointment date never determines current access.

## 3. Documents and citations

```mermaid
erDiagram
    documents ||--|{ document_versions : "has revisions"
    document_versions ||--o{ document_audiences : "grants access"
    document_versions ||--o{ document_sections : "contains sections"
    document_sections ||--o{ turn_citations : "cited by"
    chat_turns ||--o{ turn_citations : "cites"
    chat_turns ||--o{ turn_intents : "identifies intents"
    chat_turns ||--o{ tool_calls : "calls tools"
```

| Table | Key business columns | Rules |
|---|---|---|
| `documents` | `code, title, version` | `U(code)`. Document codes need only be unique per tenant. |
| `document_versions` | `document_id, revision int, file_key, content_digest, status, extraction_status, valid_from_date, valid_to_date?, approved_by?, approved_at?, revoked_at?` | `U(document_id, revision)`. States are `DRAFT`, `APPROVED` and `REVOKED`. Reimporting identical content and revision creates no new record. Content changes require a higher revision. |
| `document_audiences` | `document_version_id, office_id, audience_code` | `U(document_version_id, office_id, audience_code)`. Each row authorizes an audience at one office, including invitees. |
| `document_sections` | `document_version_id, section_code, heading, source_locator, index_status` | `U(document_version_id, section_code)`. `source_locator` points to the exact section in the file. Index by internal section ID and tenant. |
| `document_files` | `object_key?, original_name?, media_type?, byte_count?, content bytea?` | Each revision references a private SeaweedFS object or an older inline Markdown file via `file_key`. UTF-8 Markdown is limited to 512 KiB. PDF and DOCX allow 10 MiB each. |
| `document_faqs` | `document_version_id, clause, question, answer` | One answer per clause. Enforce the supporting revision's access on every read. |
| `document_jobs` | `document_version_id, action, status, attempts` | Unique per revision and action. Queue `INDEX` or `REMOVE` atomically with the decision. |
| `document_imports` | `results` | Scoped operation result with one outcome per submitted row. |

[ADR 0007](../adr/0007-seaweedfs-originals.md) describes object storage and recovery. Migration 011 gives Markdown revisions `NOT_REQUIRED` and keeps `UPLOADED` PDF and DOCX revisions in `DRAFT` with no index job. [ADR 0005](../adr/0005-policy-originals.md) describes publication jobs. Revisions also keep HR evidence, creator, revoking actor and an optional replacement revision in the same document. Sections hold a text body and source locator.

**Example from pickup guide revision 2, section 1.** Keep the original in private storage. Qdrant and the keyword index hold searchable excerpts with section ID, tenant, scope and revision. Before retrieval, the API limits results to approved revisions matching office, audience and date. Recheck in PostgreSQL before sending passages to the model, returning answers and opening links.

When HR revokes revision 2, mark it revoked before requesting index removal. Block subsequent questions and old links immediately. For conflicting revisions or pending indexing, return verified parts and flag missing evidence. Read appointment times and leave balances directly from business records.

## 4. Appointments, pickup slots and handover

```mermaid
erDiagram
    employees ||--o{ appointments : "has welcome appointments"
    employees ||--o{ batch_members : "participates"
    onboarding_batches ||--o{ batch_members : "includes"
    batch_members ||--o{ bookings : "books"
    handover_slots ||--o{ bookings : "offers places"
    devices ||--o{ bookings : "reserved for"
    bookings o|--o{ booking_attempts : "associated with"
    devices ||--o{ device_assignments : "assignment history"
    employees ||--o{ device_assignments : "receives device"
```

| Table | Key business columns | Rules |
|---|---|---|
| `appointments` | `employee_id, office_id, kind, starts_at, ends_at, location, cancelled_at?, version` | `kind` is `WELCOME` or `ORIENTATION`. An's invitation identifies the profile. Read the welcome time here. |
| `onboarding_batches` | `code, office_id, start_date, end_date` | `U(code)`. One onboarding batch at one office. |
| `batch_members` | `batch_id, employee_id, device_type` | `U(batch_id, employee_id)`. Identifies who needs which type of device. |
| `availability_windows` | `batch_member_id, starts_at, ends_at` | Each person may declare multiple availability intervals. |
| `handover_slots` | `office_id, starts_at, ends_at, capacity int, version` | Positive capacity. MVP slots at one office never overlap and serve all device types. |
| `devices` | `asset_tag, office_id, device_type, service_status, version` | `U(asset_tag)`. Use only serviceable devices outside maintenance and retirement. |
| `bookings` | `code, batch_id, employee_id, slot_id, device_id, status, confirmed_at, cancelled_at?, handed_over_at?, version` | `U(code)`. Reference `batch_members` by batch and employee. `CONFIRMED` reserves the device, `HANDED_OVER` records handover and `CANCELLED` records cancellation. Preserve the code on rescheduling. |
| `booking_attempts` | `operation_id, employee_id, batch_id, requested_slot_id, booking_id?, outcome, occurred_at` | `U(operation_id)`. One confirmation to book or reschedule. An initial capacity failure may lack a `booking_id`. |
| `device_assignments` | `device_id, employee_id, booking_id?, assigned_at, returned_at?` | Only one current holder per device. For booked handovers, device and employee must match the booking. Retain previous records on return. |
| `allocation_runs` | `batch_id, method, input_ref, solver_status, elapsed_ms int, created_by` | Store method, inputs, outcome and runtime for each milestone 3 comparison. |
| `allocation_results` | `run_id, batch_member_id, slot_id?, reason?, wait_minutes int?` | `U(run_id, batch_member_id)`. The member must belong to the batch. Store the slot and waiting minutes if assigned, otherwise the reason. |

### 4.1. Calculating availability

Use half-open intervals `[start, end)` with end after start. Display office-local times. Overlap requires `start_a < end_b` and `start_b < end_a`. An can pick up a device at 09:30 after meeting the manager from 09:00 to 09:30. The [three-person allocation example](02-prd.md#batch-scheduling) uses a separate fixture.

- **Remaining places** equal capacity minus `CONFIRMED` and `HANDED_OVER` bookings in that slot. Count completed handovers to prevent reusing a place in the same slot.
- **Available devices** must match type and office, be serviceable and have neither a reservation nor a current holder. A laptop reserved for 09:30 is unavailable to someone else at 10:00.
- **Batch scheduling.** Run earliest-slot allocation and OR-Tools on identical inputs. Store each proposal for comparison. Proposals reserve neither devices nor places.

### 4.2. Contention for the final place

1. Validate session and operation key under section 7. Lock the employee profile, existing appointments, affected slots in fixed ID order and then the target device. Welcome changes, capacity changes and handovers must follow the same locking order.
2. Under lock, reread mandatory appointments, availability, device state and capacity. Exclude the booking being rescheduled. Keep the original device until a valid replacement exists.
3. On success, save booking, attempt outcome and `BOOKING_CONFIRMED` or `BOOKING_RESCHEDULED`. When full, still commit `booking_attempts` and `BOOKING_REJECTED_NO_CAPACITY` for the `BOOKING_ATTEMPT` aggregate. Preserve bookings. Permission failures and time conflicts are distinct from capacity failures.
4. For cancellation before start and handover, change state once and record `BOOKING_CANCELLED`. Counts automatically release the place and device. At IT handover, set the booking to `HANDED_OVER` and create `device_assignments` in the same transaction.

The next three indexes illustrate constraints PostgreSQL can enforce directly. Slot-wide capacity and cross-table ownership still require the transaction above.

```sql
CREATE UNIQUE INDEX uq_booking_person_batch
    ON bookings (tenant_id, batch_id, employee_id)
    WHERE status IN ('CONFIRMED', 'HANDED_OVER');

CREATE UNIQUE INDEX uq_device_reservation
    ON bookings (tenant_id, device_id)
    WHERE status = 'CONFIRMED';

CREATE UNIQUE INDEX uq_device_holder
    ON device_assignments (tenant_id, device_id)
    WHERE returned_at IS NULL;
```

## 5. Support tickets and first responses

```mermaid
erDiagram
    employees ||--o{ tickets : "submits"
    service_groups ||--o{ tickets : "owns"
    tickets ||--o{ ticket_messages : "contains"
    tickets ||--|{ ticket_history : "records state or team changes"
    tickets ||--o| ticket_features : "features at creation"
    ticket_features ||--o{ ticket_predictions : "predicts"
```

| Table | Key business columns | Rules |
|---|---|---|
| `service_groups` | `code, office_id, team_type` | `U(code)`. HR or IT support group per office. |
| `group_memberships` | `group_id, employee_id, valid_from_at, valid_to_at?` | Ticket handling requires both the correct role and current group membership. |
| `tickets` | `code, requester_id, office_id, category, subject, initial_group_id, current_group_id, assignee_id?, parent_ticket_id?, ticket_status, opened_at, first_response_at?, cancelled_at?, closed_at?, final_message_id?, version` | `U(code)`. Requester and assignee reference `employees`. Preserve the initial group for prediction. `parent_ticket_id` links follow-up requests to earlier tickets. |
| `ticket_messages` | `ticket_id, author_id?, message_type, body, sent_at, operation_id` | `U(operation_id)`. Separate questions, public assignee replies, internal notes and automated notices. Only system processes may omit the author. |
| `ticket_history` | `ticket_id, ticket_version, group_id, ticket_status, first_response_at?, occurred_at, recorded_at, operation_id` | `U(ticket_id, ticket_version)`. Snapshot each change including creation. Process in version order. |

**Writes.** A draft creates no `tickets` row. After requester confirmation, save the `WAITING` ticket, initial content, version 1 history and event atomically. Users can read their own tickets. Transfer revokes old team access and clears the previous assignee. A parent ID grants no access to that ticket.

| Change | Conditions and results | Queue impact |
|---|---|---|
| First reply | Lock the `WAITING` ticket, write the assignee's public reply, set `first_response_at = sent_at` and transition to `RESPONDED`. | Subtract one from the current team. |
| Notes, automated messages or later replies | Never set or replace the first response timestamp. | None. |
| Transfer | Preserve `opened_at` and `initial_group_id`. Change `current_group_id` and increment version. | While waiting, subtract one from the old team and add one to the new team. No change after a reply. |
| Cancellation | Only the requester can cancel while waiting, before review submission and installation. Set `CANCELLED` and record `cancelled_at`. | Subtract one exactly once. |
| Closure | From `RESPONDED` verify the final outcome under section 6 for software requests. Set `CLOSED` and record `closed_at`. | None. |

If An cancels while IT replies, both operations lock the ticket row and check its version. Only the first valid operation commits. `WAITING` and `CANCELLED` require `first_response_at IS NULL`. For `RESPONDED` and `CLOSED` the timestamp must be at or after opening. Never reopen a cancelled or closed ticket.

**Current reconciliation query.** Start from groups so empty queues still show zero. `$1` is the session tenant. Return only authorized groups.

```sql
SELECT g.id AS group_id, count(t.id) AS waiting_count
FROM service_groups AS g
LEFT JOIN tickets AS t
  ON t.tenant_id = g.tenant_id
 AND t.current_group_id = g.id
 AND t.ticket_status = 'WAITING'
 AND t.first_response_at IS NULL
WHERE g.tenant_id = $1
GROUP BY g.id;
```

For historical reconciliation, first select the latest version of **each ticket** known at cutoff from `ticket_history`, then filter for waiting status. Filtering `WAITING` first could count an earlier version of a cancelled ticket.

## 6. Software installation and exception handling

A ticket can begin as an ordinary IT question. When An confirms installation details, create the software request under the existing ticket code. The proposed MVP allows one software request per ticket with multiple revisions and attempts.

```mermaid
erDiagram
    tickets ||--o| software_requests : "originates"
    software_requests ||--|{ software_revisions : "confirmed details"
    device_assignments ||--o{ software_revisions : "assigned to correct employee"
    software_revisions ||--o{ approval_decisions : "decision history"
    software_revisions ||--o{ installation_attempts : "installation attempts"
    approval_decisions ||--o{ installation_attempts : "authorizes start"
    installation_attempts ||--o| remediations : "remediation"
```

| Table | Key business columns | Rules |
|---|---|---|
| `software_requests` | `ticket_id, current_revision int, approval_status, installation_status, reviewer_id?, version` | `U(ticket_id)`. `reviewer_id` identifies the assigned reviewer. Change the current revision only after saving its content. |
| `software_revisions` | `request_id, revision int, device_assignment_id, software_name, software_version, purpose, confirmed_by, confirmed_at` | `U(request_id, revision)`. Confirmed rows are immutable. The confirmer must be the activated requester currently holding that device. |
| `approval_decisions` | `revision_id, actor_id, decision, reason, decided_at, expires_at?, prior_decision_id?, operation_id` | `U(operation_id)`. Record requests for details, approvals, rejections and revocations. A revocation references an earlier decision on the same revision. |
| `installation_attempts` | `revision_id, start_approval_id, completion_approval_id?, installer_id, operation_id, attempt_no int, retry_reason?, started_at, finished_at?, result, observed_state?` | `U(operation_id)`, `U(revision_id, attempt_no)`. Reference both starting and completion decisions to accommodate reapproval. |
| `remediations` | `attempt_id, rejection_id, instructed_by, action_required, performed_by?, performed_at?, actual_result?, verified_by?, verified_at?` | `U(attempt_id)`. Security specifies and confirms remediation. IT records actions and actual results. |

### 6.1. Four independent fields

| Location | Valid values |
|---|---|
| `tickets.ticket_status` | `WAITING`, `RESPONDED`, `CANCELLED`, `CLOSED` |
| `tickets.first_response_at` | Null until the first qualifying reply. Security decisions never change it. |
| `software_requests.approval_status` | `HELPDESK_REVIEW`, `SECURITY_REVIEW`, `NEED_MORE_INFO`, `APPROVED`, `REJECTED`, `INVALIDATED`, `CANCELLED` |
| `software_requests.installation_status` | `NOT_STARTED`, `INSTALLING`, `FAILED`, `ON_HOLD`, `INSTALLED`, `REQUIRES_REMEDIATION`, `RESOLVED` |

State pairs must follow [diagram 4a](03-diagram-flow.md). For instance, `APPROVED` with `NOT_STARTED` is valid. Lock the ticket and request, then verify the device assignment and decision before transitioning. Save the current version, operation history and event atomically. Allow at most one active or paused installation attempt per request.

- **Eligibility.** The Security reviewer must differ from both requester and installer. Recheck when assigning an installer after approval. Match the decision to the exact revision and active assignment. Returning and reissuing the same asset creates a new assignment row.
- **Validity.** Before starting, retrying or reporting success, check `decided_at ≤ now < expires_at`, the 168-hour validity period, revocation and exact content match. Enforce expiry independently of background jobs. Device, version or purpose changes require a fresh revision, invalidation of the previous decision and resubmission.
- **Retries.** After a `FAILED` attempt, reuse a decision only if still valid. Record a new attempt with a reason and fresh operation key. Replaying the same key only reads the previous result. Preserve failure history.
- **Mid-installation revocation.** Move to `ON_HOLD` and retain observed device state. Record `FAILED` if incomplete. For a completed and reapproved installation, save the new decision in `completion_approval_id` before moving to `INSTALLED`. Prevent revision changes from bypassing unresolved exceptions.

### 6.2. Installing DBeaver on An's laptop

| Time | Event | Approval | Installation | Ticket |
|---|---|---|---|---|
| 09:10 | An submits a request | `HELPDESK_REVIEW` | `NOT_STARTED` | `WAITING` |
| 09:12 | IT replies to An and forwards to Security | `SECURITY_REVIEW` | `NOT_STARTED` | `RESPONDED` |
| 09:20 | Security approves | `APPROVED` | `NOT_STARTED` | `RESPONDED` |
| 09:25 | IT starts installation | `APPROVED` | `INSTALLING` | `RESPONDED` |
| 09:27 | Security revokes before IT reports completion | `INVALIDATED` | `ON_HOLD` | `RESPONDED` |
| 09:28 | IT finds the software installed and reopens review | `HELPDESK_REVIEW` | `ON_HOLD` | `RESPONDED` |
| 09:30 | IT finishes verification and forwards to Security | `SECURITY_REVIEW` | `ON_HOLD` | `RESPONDED` |
| 09:35 | Security declines reapproval | `REJECTED` | `REQUIRES_REMEDIATION` | `RESPONDED` |
| 09:50 | IT completes remediation and Security confirms | `REJECTED` | `RESOLVED` | `RESPONDED` |
| 09:52 | IT informs An of the reason and outcome and closes the ticket | `REJECTED` | `RESOLVED` | `CLOSED` |

Time to first response is **two minutes**, although closure takes 42 minutes. Security can still view the full rejection decision and remediation outcome later.

**Closure requirements.** Reference the final outcome message in `tickets.final_message_id`, nullable until closure. It must belong to the ticket and be visible to the requester. Accept authorized installation, rejection with verified absence of the software, or confirmed remediation. After installation and denied reapproval, keep the ticket open until the exception is resolved.

## 7. Safe retries, tracing and events

Three identifiers serve distinct purposes. `operation_id` identifies a user operation for retries. `event_id` lets consumers recognize processed events. `correlation_id` connects steps in one request for troubleshooting.

| Table | Key business columns | Rules |
|---|---|---|
| `operations` | `actor_id, action, client_key, request_digest, result_code, result_ref?, completed_at?` | `U(actor_id, action, client_key)`. `actor_id` is the stable profile ID. The fingerprint covers resource, version and confirmed content. |
| `audit_log` | `actor_id?, actor_kind, operation_id?, action, object_type, object_id, object_version?, decision, reason_code?, correlation_id, occurred_at` | Append-only history distinguishes people from processes. Record denial reason codes without copying sensitive content. |
| `outbox_events` | `event_id, event_type, aggregate_type, aggregate_id, aggregate_version, schema_version, occurred_at, correlation_id, payload jsonb` | Use globally unique `event_id` as PK in place of `id`. Propose one event per aggregate version with `U(aggregate_type, aggregate_id, aggregate_version)`. |
| `processed_events` | `consumer, event_id, received_at, processed_at` | `U(consumer, event_id)` for PostgreSQL consumers. Flink tracks deduplication and version state by stream key. |

### 7.1. Processing a write

1. Validate session, tenant, object permissions and confirmed content. Create or locate the `operations` row inside the transaction. A unique constraint handles concurrent requests.
2. For stored results, recheck access before returning data. Reject a reused key with different content. For new keys lock the object and validate business rules and version.
3. Save results, changes, history and necessary outbox rows and commit. One operation can affect several objects with independent version sequences. A capacity rejection has attempt version 1. Message-only writes preserve ticket version when state and group stay unchanged. Technical rollbacks emit no business events. Commit capacity failures as described in section 4.2.
4. Debezium publishes committed records to Kafka. Consumers persist one result per event across replays. PostgreSQL consumers write the processed marker and result atomically. If publishing fails, stored bookings and tickets remain authoritative for users.

`aggregate_id` and `result_ref` can reference multiple object types and cannot use a single target FK. Validate type, ID, tenant and version at write time. Business tables still use explicit FKs. Only relevant events require ticket IDs.

### 7.2. Which objects emit events?

| Aggregate | Events | Minimum payload |
|---|---|---|
| `BOOKING_ATTEMPT` | `BOOKING_REJECTED_NO_CAPACITY` | Employee, office, batch and requested slot IDs. Store the attempt ID in `aggregate_id`. |
| `BOOKING` | `BOOKING_CONFIRMED`, `BOOKING_RESCHEDULED`, `BOOKING_CANCELLED` | Employee, office, batch, old or new slot and status. |
| `TICKET` | Open, transfer, first response, cancel, close | Old and new teams, status and first response timestamp. Use ticket ID as `aggregate_id`. |
| `APPROVAL` | Submit for review, approve, revoke, reject | Use `software_requests.id` and `version` as aggregate key and version. Include content revision, decision and expiration. |
| `EMPLOYEE`, `DOCUMENT` | Manager change, document update or revocation | Object ID, version and effective time. Check PostgreSQL permissions even with events in transit. |

Follow the [event schema in architecture section 4.1](04-system-architecture.md). Distinguish object `aggregate_version`, message `schema_version` and content `revision`. `occurred_at` is event time and consumers record `received_at`. Replaying old events must never reduce versions or inflate queues.

- **Flink CEP.** After deduplication group by tenant, employee and office. Suggest IT help for two distinct capacity failures within ten minutes of event time. An intervening successful booking or change resets the sequence. Retain very late arrivals for reconciliation.
- **Ticket transfers.** Start with three waiting in IT and two in HR. Open an IT ticket → (4, 2). Transfer to HR → (3, 3). Replay → (3, 3). Cancel → (3, 2). Late opening event → (3, 2). On a version gap mark data incomplete and reconcile against `ticket_history` before publishing counts.

## 8. Predictions, assistant and analytics

### 8.1. Capturing inputs before ticket creation

| Table | Key business columns | Rules |
|---|---|---|
| `queue_snapshots` | `group_id, waiting_count int, complete_through_at, available_at, is_complete boolean` | Keep known history by group. Counts are nonnegative. Completeness can advance while the count remains constant. |
| `ticket_features` | `ticket_id, initial_group_id, category, shift_code, snapshot_id?, waiting_before int?, read_at, complete_through_at?, quality` | `U(ticket_id)`. Freeze inputs at creation. On source failure record a reason and leave missing values null. |
| `ticket_predictions` | `feature_id, model_version, p50_minutes numeric, p90_minutes numeric, latency_ms int, predicted_at, simulated boolean` | `U(feature_id, model_version)`. Save only predictions satisfying `0 ≤ P50 ≤ P90`. Use separate error codes for model failures. |

1. Before opening the ticket, read queue depth through Feast for the correct tenant and team. With three waiting, use **3** for An. Store the snapshot with the ticket before emitting the event that raises the count to four. Acknowledge receipt without waiting for KServe.
2. Reconstruct features using only snapshots available at `read_at` with `complete_through_at ≤ available_at ≤ read_at ≤ opened_at`. Never backfill the captured value using later data. Lag equals `read_at − complete_through_at`. Exactly 60 seconds is valid. Suppress predictions above 60 seconds or for version gaps, unknown freshness or service failure.
3. The training label is minutes from `opened_at` to `first_response_at`. Use replies known at cutoff. Report cancelled and unanswered counts separately and exclude both from error calculations. Never use final assignee, closure status or installation outcome as features.
4. Display P50 and P90 only while waiting. Label synthetic results “Simulation”. Reconcile at least 100 cases with PostgreSQL history including transfers and late arrivals.

### 8.2. Multiple intents in a single turn

| Table | Key business columns | Rules |
|---|---|---|
| `chat_turns` | `session_id, correlation_id, router_version, prompt_version, started_at, first_tool_at?, calls_used int, finished_at?` | Each turn belongs to exactly one session. Both agents share the counter. |
| `turn_intents` | `turn_id, label, confidence numeric?, route` | `U(turn_id, label)`. For a balance and leave policy question store two rows for one turn. |
| `turn_citations` | `turn_id, section_id, answer_part, rank int` | Reference the exact document revision and section. Recheck current access on every view. |
| `tool_calls` | `turn_id, sequence_no int, agent, agent_version, tool_name, decision, started_at, finished_at?, reason_code?` | `U(turn_id, sequence_no)`. Log blocked calls too. Exclude raw arguments, private content and results containing personal data. |

The MCP gateway applies the versioned [tool permission matrix](02-prd.md#assistant-permissions) and current user permissions. Check and increment `calls_used` atomically before execution, allowing six calls including retries. Set `first_tool_at` once. Block call seven or any call reaching 15 seconds. Discard late results. Logs can exceed six rows because denied calls never execute.

For “How much leave remains and how do I apply?”, the Support Agent uses `get_my_leave_balance` and the Policy Agent uses `search_policy` and `open_document`. Block balance reads for invitation sessions. Allow drafting only. Neither agent may write directly to booking, ticket or approval tables.

### 8.3. Storage boundaries

| Store | Contents | When stale |
|---|---|---|
| PostgreSQL | Profiles, permissions, transactions, history, traces and prediction inputs used. | Never infer authorization or confirm a transaction from another copy. |
| File storage and Qdrant | Originals and section-level indexes. | Recheck permissions and revisions in PostgreSQL. |
| Feast and Redis | Online queue depth and completeness cutoff. | Suppress predictions with insufficient evidence. |
| Iceberg | Raw events, deduplicated data joined with history and reports aggregated by day, tenant, office and batch. | Quarantine bad batches, retain the last good version and display its cutoff. |
| MLflow and Langfuse | Model versions, evaluation results and redacted call traces. | Never use logs to restore access or confirm completion. |

At day end, Trino compares employees who encountered full slots in a batch with active bookings or completed handovers at **the same cutoff**. Rebuild historical state from persisted booking, rescheduling and cancellation events. Avoid today's schedule when recalculating prior days. If five people encountered capacity failures and two booked, three still need help.

## 9. Implementation and testing

### Indexes by access pattern

Alongside primary, foreign and unique keys, prioritize these indexes. The table lists columns following `tenant_id`. Inspect query plans before adding more indexes.

| Table | Columns and conditions | Purpose |
|---|---|---|
| `assignments` | `manager_id, valid_from_at, valid_to_at` | List new hires reporting to a manager at a given time. |
| `document_audiences` | `office_id, audience_code, document_version_id` | Filter audiences before retrieval. |
| `appointments` | `employee_id, starts_at` where `cancelled_at IS NULL` | Check welcome and orientation conflicts. |
| `bookings` | `slot_id, status` | Count occupied places under the slot lock. |
| `tickets` | `requester_id, opened_at DESC` and a separate `current_group_id, opened_at` index for `WAITING` | My Tickets and the team queue. |
| `ticket_history` | `ticket_id, recorded_at DESC, ticket_version DESC` | Reconcile at cutoff. |
| `queue_snapshots` | `group_id, available_at DESC` | Find the queue count known at creation. |
| `audit_log` | `correlation_id, occurred_at` | Trace a request across steps. |

### Sensitive data and retention

Restrict email addresses, ticket content, installation purposes and leave balances to their relevant workflows. Link events with object IDs. Keep verification codes, invitation links, ticket text and raw conversations out of the outbox, audit records and training data. The [intent classification](02-prd.md#intent-classification) dataset has separate sources and labels. Remove identifiers from analytics exports.

Cleanup jobs delete only expired verification material or temporary data under tenant policies. Before using real data, define retention, anonymization and replay windows. Keep idempotency keys as long as old requests may be replayed.

### Suggested table creation order

1. **Milestone 1.** Create tenants, offices, departments and profiles. Add permissions, sessions, invitations, welcome appointments, tasks, documents and citations. Create `operations`, `audit_log` and the outbox early to capture HR changes.
2. **Milestone 2.** Add bookings, devices, support groups, tickets and software. Add the final message FK after both ticket and message tables exist. For the two-way link between a software request and its current revision, create a composite FK after both tables exist and defer checks until commit (`DEFERRABLE INITIALLY DEFERRED`). Test two tenants before UI integration.
3. **Milestone 3.** Add scheduling comparisons, queue snapshots, predictions and agent logs. Reconcile replays on fixtures before scaling. Preserve business history and local operation with experimental services disabled.

<a name="acceptance-tests"></a>

### 10 database test scenarios

| Feature | Action | Required outcome |
|---|---|---|
| [Invitations](02-prd.md#invitations), [activation](02-prd.md#account-activation) | Reuse employee numbers across tenants A and B. Try cross-tenant links and an old invitation session after activation. | FK blocks cross-links. Old sessions fail. New accounts retain the right schedules and tickets. |
| [Documents](02-prd.md#document-management), [Q&A](02-prd.md#multi-part-questions) | Revoke a pickup guide while its old index remains. Change An's manager. | Block the old link and former manager. An still sees the API time. |
| [Booking](02-prd.md#device-booking), [allocation](02-prd.md#batch-scheduling) | Two people compete for the last place. The winner retries cancellation. | One booking, one capacity failure, one place released. Failed changes preserve bookings. |
| [Support tickets](02-prd.md#support-tickets) | Submit twice with one key and race an IT reply against cancellation. | One ticket, one valid outcome and one queue decrement. |
| [Software](02-prd.md#software-installation) | Switch devices, test exact 168-hour expiry, self-approval and replaying an attempt. | Block wrong owners, expired approvals, self-approval and duplicate writes. Give each valid new attempt its own ID. |
| [Software](02-prd.md#software-installation) | Approve, install, revoke, discover installation and deny reapproval. | Block closure until remediation is verified. After `RESOLVED` save the final notice and retain rejection. |
| [Predictions](02-prd.md#wait-time-prediction) | Start with three waiting. Test 59, 60 and 61 seconds of lag and a model outage. | Valid input stays three. The first two qualify. At 61 seconds or model failure, create the ticket without a prediction. |
| [Reports](02-prd.md#reports) | Transfer, replay, cancel, deliver old events and introduce a version gap. | Totals match section 7.2. Suspend unreconciled counts. |
| [Reports](02-prd.md#reports) | Record capacity failures at 09:30 and 09:40 and replay the first. Also test an intervening success. | Only distinct failures trigger help. Success resets the sequence. Never create a ticket automatically. |
| [Assistant access](02-prd.md#assistant-permissions), [classification](02-prd.md#intent-classification) | Call both agents concurrently, request a balance as an invitee and attempt a write tool. | At most six executions within shared limits. No unauthorized reads or business changes. |

This design defines data and validation requirements. SQL examples illustrate individual constraints and queries. Schema creation, concurrency testing and PostgreSQL performance measurement belong to implementation.
