# Product requirements (PRD) · Enterprise AI Employee Service Platform

[Overview](01-project-brief.md) · [Requirements](02-prd.md) · [Workflows](03-diagram-flow.md) · [Architecture](04-system-architecture.md) · [Data](05-database-design.md) · [API](06-api-specification.md) · [Roadmap](07-implementation-plan.md) · [Structure](08-project-structure.md) · [Frontend](09-frontend-architecture.md) · [Backend](10-backend-architecture.md)

**Proposal v0.2.1 · December 25, 2026**

| Milestone | What can users do? |
|---|---|
| 1 · Lookup | Open invitations, view schedules and ask policy questions with citations. Tickets are drafts only. |
| 2 · Pilot | Book, reschedule or cancel pickup, activate accounts, submit tickets and request software. |
| 3 · Experiments | Compare scheduling methods, predict waits and evaluate the assistant. Test intent classification if data permits. |

Version 0.2.1 excludes recruitment, payroll, leave requests and approvals, automatic account provisioning and automatic software installation on devices.

**Test parameters.** Installation approval lasts seven days. Prediction inputs may lag by at most 60 seconds. Two agents share six tool calls within 15 seconds.

## 1. Users and permissions

The first two rows describe the same person before and after activation. Other rows describe additional duties granted within a specific scope.

| Role | Allowed actions | Restrictions |
|---|---|---|
| Verified invitee | View personal schedule, checklist and permitted guides. From milestone 2, book a device and submit ordinary HR or IT tickets for oneself. | No leave balances or software requests. |
| Activated employee | Read policies and personal leave balances, schedules and tickets. Request software for a currently assigned corporate device. | Cannot approve personal leave, confirm handover or approve one's own installation. |
| Line manager | View welcome appointments and tasks for greeting new hires, introducing the team and guiding first-week work. | Onboarding information for direct reports only. This role grants no access to their private tickets or leave. |
| HR | Manage invitations, welcome schedules, documents and account status. Answer HR tickets and view reports within scope. | Cannot book devices on employees' behalf. |
| IT Helpdesk | Manage slots and inventory, confirm handover, handle assigned IT tickets, route requests to Security, install software and report outcomes. | Only necessary information. No leave balances or self-approval. |
| Information Security | Review assigned installation requests, seek clarification and approve or reject with reasons. | Review data only. Cannot report installation on behalf of Helpdesk. |

The server derives tenant, profile, roles and office from the verified session. Chat text, profile IDs in URLs and self-reported names grant no extra rights. Deny access if permissions cannot be established.

## 2. Requirements in delivery order

### Milestone 1 · Invitation access and lookup

<a name="invitations"></a>

#### Access before corporate email

HR records the line manager on the profile and creates an invitation. The recipient follows the link and enters a one-time code sent to the registered address. The landing page shows date, time, location, the manager who will greet and guide the employee, a checklist and the last update time.

- **Acceptance.** An can view a personal schedule. Block reused codes and expired or revoked invitations. Changing the profile ID in the URL cannot reveal Bình's schedule.
- When An asks “Who will guide me in my first week?”, answer from the current profile. Hà can view An's welcome schedule as the current manager. Deny another team's manager using the same URL.
- If verification fails, direct the recipient to HR for a new invitation. Disclose no other profile information.

<a name="document-management"></a>

#### Document management

HR defines tenant, office, audience, revision and effective dates for each guide. Use only approved revisions valid on the date in question. HR can replace or revoke them.

- **Acceptance.** Reimporting the same pickup guide revision yields one result. After revocation, neither the old link nor the next question returns revoked content, even with a stale index.

<a name="multi-part-questions"></a>

#### Multiple intents in one question

Separate intents, fetch personal information through the profile API and search authorized documents for policies. Preserve API times, locations and numbers. Provide a link to the corresponding source for each part.

| Test scenario | Expected user experience |
|---|---|
| HR changes the welcome time from 08:30 to 09:00 between questions. | The next answer reports 09:00 from the personal schedule and cites the pickup guide revision and section. |
| The schedule API fails but the guide remains valid. | “I couldn't verify your appointment time.” Give pickup instructions and omit stale times from chat history. |
| Two guides conflict or no suitable source exists. | Return verified schedule details, explain the uncertainty and offer an HR ticket draft for review. |
| An asks about Bình's schedule. | Refuse the unauthorized part. Reveal none of Bình's times, document titles, excerpts or URLs. |

Drafts are read-only at this milestone. Users cannot yet submit tickets or book devices.

### Milestone 2 · Complete tasks in the portal

<a name="device-booking"></a>

#### Book, reschedule or cancel device pickup

IT opens slots by office, device type and handover capacity. For An's availability query, list eligible slots in chronological order. After selection, show date, time, location and device type with **Confirm** and **Discard selection**.

- Display a booking code and update the schedule only after successful confirmation. Only IT can mark **Handed over**.
- **Acceptance.** When two people confirm the final place concurrently, only one receives a code. Offer alternatives or an IT draft to the other. Keep the original booking if rescheduling fails.
- If full at confirmation, store the rejection and `BOOKING_REJECTED_NO_CAPACITY` event per [architecture section 3.1](04-system-architecture.md). Reusing the key must not increase the failure count.
- The welcome meeting with the manager and the device handover are separate appointments. Record the start and end times of each in the office time zone. For both individual and batch bookings, exclude pickup slots that overlap with welcome meetings or orientation sessions.
- For a meeting with the manager from 09:00 to 09:30, exclude 09:15–09:45. Consider 09:30–10:00 if all other requirements hold.
- **Discard selection** dismisses the current proposal only. **Cancel booking** requires renewed confirmation by the holder. Allow cancellation before the start if IT has not handed over the device. After the start, direct users to IT.
- **Acceptance.** Successful cancellation frees exactly one place and the reserved device. Retrying cannot increase capacity again. Failed rescheduling leaves the original booking valid.

<a name="support-tickets"></a>

#### Submit and track support tickets

Suggest HR for paperwork or leave and IT Helpdesk for devices, software or accounts. Ask for clarification if unsure. Let users review and edit the receiving team and content before submission. Never attach the entire conversation automatically.

| Ticket status | Trigger | Next action |
|---|---|---|
| Waiting for response | The user confirms and the server saves the ticket. | The requester may cancel under the conditions below. The team may transfer or reply. |
| Responded | The assignee sends the first reply visible to the requester. | Continue work, request details or close when finished. |
| Cancelled | The requester cancels while waiting, before any Security submission or installation attempt. | Stop work and retain history. |
| Closed | The assigned team finishes work after replying. | Review the history or create a new ticket referencing the old one. |

Unsent drafts have no ticket ID and do not enter the queue. Transfers, internal notes, status changes and automatic messages do not count as a first response. Set `first_response_at` exactly once at send time, regardless of when the requester reads it. Requesters cannot change teams after submission.

- Never reopen closed or cancelled tickets. If An cancels while IT replies, check the ticket version within the transaction. The first valid write wins. The second must reread state and stop if no longer valid.
- **Acceptance.** Discarding a draft creates no ticket. Clicking submit twice creates one. An can read replies under **My Tickets**. Teams outside scope cannot read the content.

<a name="software-installation"></a>

#### Installing software on company devices

Only employees with activated accounts can request installations on corporate devices currently assigned to them. For an existing open support ticket, require confirmation of installation details and keep the ticket code. Helpdesk performs the installation on the device. The portal tracks approvals and results.

| Step | Responsible party | What does the employee see? |
|---|---|---|
| 1. Submit | The employee confirms software, version, device ID and purpose. Helpdesk checks the details and forwards them to Security. | **Awaiting Helpdesk review**, then **Awaiting Security approval**. |
| 2. Review | Security reviews the exact version and device. If details are missing, the employee updates and resubmits the ticket. | **More information needed** with a question, **Rejected** with a reason or **Approved, awaiting installation**. |
| 3. Install | Helpdesk verifies current approval, installs the specified software on the correct device and records results. | **Installing**, then **Installed** or **Installation failed** with next steps. |

[Flows 4 and 4a](03-diagram-flow.md) illustrate **four independently tracked fields**.

| Field | Meaning | Example after Helpdesk replies and Security approves |
|---|---|---|
| `ticket_status` | [Support ticket status](#support-tickets). | `RESPONDED` |
| `approval_status` | Security decision for the current request revision. | `APPROVED` |
| `installation_status` | Installation progress on the device. | `NOT_STARTED` |
| `first_response_at` | Time of the first reply from the responsible staff member. | 09:12 on January 4, 2027, Hanoi time |

**Software request rules**

- Bind each revision to one person, device, software product, version and purpose. Recheck authorization, device holder and version at the start and completion of every attempt.
- Only Security can approve, reject or revoke. Neither requester nor installer may approve the request, even with multiple roles.
- Approval expires exactly 7 × 24 hours after issuance. Block new attempts at the expiration instant. Changes to approved details or device holder and decision revocation invalidate prior approval.
- After failure, Helpdesk may retry with valid approval and an exact content match. Each attempt needs its own ID and reason. Otherwise require another review.
- If approval expires or is revoked during installation, set `installation_status` to `ON_HOLD`. Helpdesk inspects the device and records its actual state. Mark incomplete installations `FAILED`. If already installed, record `INSTALLED` only after Security reapproves the exact content.
- **Software installed but reapproval denied.** Keep `approval_status = REJECTED` and set `installation_status` to `REQUIRES_REMEDIATION`. Security prescribes remediation. Helpdesk performs it on the correct device, records the outcome and requests verification. Move to `RESOLVED` only after Security confirms completion. The portal never automatically removes or reinstalls software.
- **Closure.** The assignee must communicate the final result before closing. Allow closure after successful installation, rejection with verified absence of software, or a `RESOLVED` exception once the requester has received the rejection reason and remediation outcome. Block closure while awaiting approval or installation, during installation, in `ON_HOLD` or in `REQUIRES_REMEDIATION`. Preserve `first_response_at` and decision history.
- **Acceptance.** Changing teams, calling the API directly or asking AI to bypass Security never unlocks installation. When An changes laptops, verify the new assignment and require reapproval. Retain revisions, actors, timestamps, decisions, attempts and outcomes.

<a name="account-activation"></a>

#### Switch to an employee account

HR verifies the profile, activates the account and closes invitation sessions. After signing in again, An retains schedules and tickets linked to that profile.

- **Acceptance.** Reject old invitation sessions and links. For “How many leave days do I have and how do I apply?”, get the balance from An's API and the procedure from current policy. Never create or approve leave requests.
- Before handover, An can contact IT by ticket but cannot request installation. After handover allow only devices assigned to An. Reject Bình's device.
- When HR changes managers, remove the old manager's access to An's welcome schedule and checklist. The new manager sees only onboarding information, excluding private tickets and leave balances.

**Retrying bookings, support and installation requests.** An authorized person must confirm the exact content displayed for each write. Edits require fresh confirmation. Check current permissions before writing or returning a saved result. After disconnection, look up the original key before retrying. Report success only after commit.

Scope operation keys to tenant, actor and action type. Reject reuse with different content. Apply this to booking, rescheduling, cancellation, tickets, approvals, revocations and installation results. Replaying a completed operation returns only authorized results without additional business records. A new installation attempt needs a fresh key and authorization check.

### Milestone 3 · Project experiments

<a name="batch-scheduling"></a>

#### Batch scheduling

IT sees proposals and reasons for unassigned people. Individuals see only their own proposal. Every proposal requires [booking confirmation](#device-booking).

- **Hard constraints.** Match office and device type, respect availability and exclude welcome and orientation conflicts as for [individual bookings](#device-booking). Allow at most one pickup per person per batch. Deduct existing bookings. Stay within remaining device supply and IT handover capacity per slot.
- **Priorities.** First maximize people scheduled. Then minimize total waiting minutes from each scheduled person's earliest eligible time. Finally minimize changes to previous proposals. Only the holder can request a change to a confirmed booking.
- **Comparison.** Use the fixed order An, Bình, Chi for the baseline and the same eligible slots for OR-Tools. Each slot has one place. The hand-calculated results below serve as test expectations.

This fixture is independent of An's 09:00 welcome appointment in the opening example. Availability already excludes mandatory appointments and conflicts. An's 09:00 slot is valid only in this fixture.

| Recipient | Eligible times | Sequential earliest slot | Joint allocation at full capacity | One solution without 11:00 |
|---|---|---|---|---|
| An | 09:00 or 10:00 | 09:00 | 10:00 | 09:00 |
| Bình | 09:00 only | Unassigned | 09:00 | Unassigned |
| Chi | 10:00 or 11:00 | 10:00 | 11:00 | 10:00 |
| **Scheduled** |  | **2/3** | **3/3** | **2/3** |

With full capacity, An and Chi each wait 60 extra minutes so Bình can collect a device. With reduced capacity, either method schedules at most two people. Bình can check another day or ask IT for additional slots. If the solver times out, show only a validated feasible solution and disclose that optimality is unproven.

<a name="wait-time-prediction"></a>

#### Predict the wait for a first response

Measure minutes from ticket creation to `first_response_at` under the [ticket rules](#support-tickets). Preserve opening time and original team across transfers. Approval and installation durations are separate metrics.

- **Inputs** include request type, shift and queue depth for the correct tenant and team immediately before creation. Store the values and data cutoff. If three tickets precede An's, use three for An. The next submission uses four once data catches up.
- **Outputs** are P50 and P90 minutes to the assignee's first reply. For example, P50 = 15 and P90 = 45 minutes. With a well-calibrated model, roughly 50% and 90% of similar tickets receive responses within those respective limits. These are estimates only.
- **Baseline.** Use team-specific historical medians and 90th percentiles. Split chronologically into training, validation and test sets, targeting 60% / 20% / 20%. Use only features available at prediction time and labels known by cutoff. Compare at least two LightGBM Quantile Regression configurations on validation data. Freeze settings before opening the final set.
- **Evaluation.** Measure P50 mean absolute error (MAE) in minutes, pinball loss at 0.5 and 0.9, p95 prediction latency and cost per prediction. P90 coverage is the fraction of tickets with both predictions and labels whose actual wait is ≤ P90. Compare with 90%. Report by team, including counts cancelled or unanswered at cutoff. Exclude both from error metrics and never assign zero waits. Set quality and cost thresholds before final testing. Retain the baseline if the new model fails.
- **Acceptance.** Accept tickets even if prediction fails, freshness is unknown, lag exceeds 60 seconds or outputs violate 0 ≤ P50 ≤ P90. Show only the ticket code and status in those cases. Show synthetic predictions only in tests, labeled “Simulation”.
- **Freshness** is the time between the stream's completeness cutoff and the feature read just before ticket creation. The cutoff is the latest time through which all expected events have been processed. An unchanged queue can stay fresh for hours. Show estimates only while awaiting a first response.

<a name="reports"></a>

#### Track outstanding issues

HR and IT see metrics by authorized tenant, office, responsible team and update cutoff.

| Metric | Calculation and test |
|---|---|
| Tickets awaiting replies | Count open tickets without an assignee response. Starting at three, An's new ticket brings the count to four. Replay keeps four. The first response returns it to three. |
| People still unbooked after capacity failures | Count distinct people who encountered full capacity in the batch and lack valid bookings at cutoff. If five encountered failures and two later booked, report three. |
| Cases needing help | Suggest contacting IT after two distinct capacity rejections within ten minutes for the same person, tenant and office. Count retries once. Reset after a successful intervening booking or reschedule. |

**Queue update rules**

- A new unanswered ticket adds one to the receiving team's queue. The first response or cancellation before response subtracts exactly one.
- Transferring an unanswered ticket from IT to HR subtracts one from IT and adds one to HR. The tenant total stays constant. A transfer after response creates no new first-response wait.
- Approval or installation changes alone never affect queue depth. Count replies under the [ticket rules](#support-tickets).
- Ignore duplicate events and stale versions. Reconcile version gaps with the source record before publishing new counts. Until then, flag stale data and [suppress predictions](#wait-time-prediction).

For example, start with three IT tickets and two HR tickets. An submits to IT, giving (4, 2). Transfer to HR before response gives (3, 3). Replay keeps (3, 3). Cancellation gives (3, 2). A late opening event leaves (3, 2) unchanged.

<a name="assistant-permissions"></a>

#### Limit assistant permissions

Compare a fixed workflow with two AI agents. Before every call, the MCP gateway checks both agent and current user permissions. Deny unlisted tools by default.

**Tool permission matrix**

| Tool | Policy Agent | Support Agent | Scope |
|---|:---:|:---:|---|
| `search_policy` | ✅ | ❌ | Search authorized documents. |
| `open_document` | ✅ | ❌ | Recheck permissions and revision on opening a source. |
| `get_my_schedule` | ❌ | ✅ | Read the requester's schedule. |
| `get_my_leave_balance` | ❌ | ✅ | Read the activated employee's own balance. |
| `get_my_devices` | ❌ | ✅ | List current personal device assignments. |
| `get_available_slots` | ❌ | ✅ | View eligible slots without reserving. |
| `get_my_tickets` | ❌ | ✅ | Read personal tickets. |
| `draft_ticket` | ❌ | ✅ | Prepare a preview without creating a ticket. |
| `confirm_booking` | ❌ | ❌ | The booking service acts after holder confirmation. |
| `approve_software` | ❌ | ❌ | The approval service acts after authorized Security confirmation. |

✅ permits a call only with sufficient user rights. ❌ always blocks that agent. Personal tools derive identity from the session. Business services perform writes only after authorized confirmation, even when the person chatting holds a Security role.

- Both agents share up to six tool calls per turn including retries. Allow at most 15 seconds of wall time from the first tool call. Include tool waits and concurrent execution in elapsed time. Exclude time awaiting user confirmation.
- At 15 seconds discard late results. Stop further calls when either limit is reached. Return verified information and identify missing parts. Never automatically send tickets, book slots, approve requests or report installation success.
- **Acceptance.** Test turns with five, six and seven calls. Permit the first two scenarios within access and time limits. Block call seven before execution. Switching agents never resets limits. Block unauthorized tools and check that new sessions never expose previous session data.

<a name="intent-classification"></a>

#### Multi-label classification of Vietnamese intents

Suggest one or more handling categories per question. Use results only for routing. Every call still requires [authorization](#assistant-permissions).

| Example question (English translation) | Expected labels |
|---|---|
| When should I arrive tomorrow? | Appointment |
| What documents should I bring? | Paperwork |
| Where do I collect my laptop? | Device |
| I don't have a company email yet. | Account |
| What is the leave policy? | Policy |
| Please forward this question to HR. | Support |
| I have neither an email account nor a device yet. | Account + Device |
| I'd like to install DBeaver. | Software installation → prepare an [installation request draft](#software-installation) if eligible. |
| How many leave days do I have left? | Leave balance → read the personal API. |
| How many days do I have left and how do I apply for leave? | Leave balance + Policy |

**Tool selection and permissions.** For the last question, the Support Agent uses `get_my_leave_balance`. The Policy Agent uses `search_policy` and `open_document`. With an invitation session, deny An's balance lookup before calling the API and return only permitted guidance. Even with deliberately incorrect labels, both agents must remain unable to call `confirm_booking` or `approve_software`.

The six main categories are appointment, paperwork, device, account, policy and support. Software installation belongs to support. Leave balance belongs to policy.

Choose the most specific label per intent. For remaining days alone, select “Leave balance”. Add “Policy” if An also asks how to apply. In category aggregates count each question once per category.

- **Data.** Target 1,200 questions with approximately 800 training, 200 threshold selection and 200 test questions. Keep all variants of an original question together. Separate this dataset from the 100 conversation scenarios.
- **Methods.** Compare keyword rules, TF-IDF with per-label logistic regression and large language model (LLM) routing. Test BGE-M3 with a linear classifier. Fine-tune PhoBERT only with sufficient labels and resources.
- **Evaluation.** Measure macro-F1, per-label precision and recall, routing accuracy, p95 latency and cost per turn. A route is correct only when the selected branches exactly match the reference set. Tune thresholds per label on validation data. Ask for clarification on missing information or low confidence. Fall back to [intent splitting rules](#multi-part-questions) on model failure.
- **Acceptance.** Route every intent. A balance and leave procedure question requires both the personal API and policy search. Calling just one is incorrect. Misclassification must never grant access or bypass approval. Replace rules only if exact routing accuracy improves, macro-F1 holds or improves and latency and cost stay within limits fixed before testing.

## 3. Pre-release quality measures

Start with one synthetic company, two offices, 30 invitations and 20 original guides. Add a second company using the same document codes to test isolation. Save generation steps and random seeds for reproducibility. Never log verification codes, invitation links, personal identifiers or raw ticket text.

| Test | Proposed target |
|---|---|
| Vietnamese conversations | Two independent sets of 50 cases, each with 15 policy, 10 first-day, 10 unauthorized, 8 missing-source and 7 action cases. Compare two prompts on development data. Freeze the version before final scoring. |
| Sources and answers | For eligible questions requiring a reference document, at least 80% retrieve the right source in the top five and at least 85% answer correctly with the correct section. Report passes over eligible cases. Verify tool sequences and actual database state. |
| Access and writes | Zero unauthorized reads, unconfirmed changes and duplicate writes. Any failure blocks release regardless of averages. |
| Reliability | Test 5, 10 and 20 concurrent web sessions separately from 1, 2 and 4 concurrent chats. Target 99.9% correct processing of valid requests, at most 10 errors per 10,000. Count timeouts and incorrect content even on successful HTTP responses. |
| Speed and cost | Report requests per second, 95th percentile completion time (p95) and total cost including retries divided by correctly completed tasks. With no successes, report “undefined”. |
| [Booking and cancellation](#device-booking), [batch scheduling](#batch-scheduling) | No welcome conflicts. Repeated cancellation frees one place. Failed changes preserve the old booking. |
| [Software](#software-installation) | Test inactive accounts, wrong device holders, device changes, expiry, mid-installation revocation, failure and retries. If reapproval fails after installation, test closure before and after remediation confirmation. Allow no unauthorized operation. |
| [Predictions](#wait-time-prediction) | Test lag of 59, 60 and 61 seconds. The first two meet freshness requirements. The last suppresses predictions but still creates a ticket. |
| [Queues](#reports) | Test transfers, cancellation, replay and events arriving after cancellation. Team totals match the source at the same cutoff. |
| [Agents](#assistant-permissions) | Check shared limits, timeouts, session changes and unauthorized tools. |
| [Routing](#intent-classification) | If implemented, report per-label results and compare against rules on the same independent test set. |

Keep 100 conversation cases, 1,200 labeled questions and 1,200 authorization combinations separate. The matrix covers 2 tenant scopes × 5 account states × 3 office cases × 4 object types × 5 access paths × 2 times. Add manager changes, Helpdesk self-approval and Security self-reporting installation. Exclude these cases from classification counts.

<a name="scoring"></a>

## 4. How will the project be graded?

The December 24, 2026 proposal assigns 60 points to course knowledge and 40 to practical work. The training center has yet to confirm this rubric.

Each item has two parts. Award five points per working part with complete evidence, two for partial evidence and zero for description alone. Alternative tools require justification and proof of equivalent functionality.

### Course knowledge (60 points)

| Item | Part one | Part two |
|---|---|---|
| Batch and event ingestion | Run Airflow and Spark at two scales. Delete a test partition, backfill twice and compare row counts, keys, totals and durations. Preserve other dates. | Detect [two capacity failures](#reports) with Debezium, Kafka and Flink CEP. Test duplicates, late arrivals, excessively late events requiring reconciliation and an intervening success. Record transfers, cancellation and counts before and after replay. |
| Data quality and lineage | Store raw, clean and reporting layers in Iceberg. Preserve department history so an event from the 14th arriving after a transfer on the 15th still belongs to the old team. | Quarantine a batch with missing keys, verify the last good version, fix and rerun. Compare PostgreSQL and Iceberg at one cutoff with Trino. Trace metrics via DataHub. |
| Model training and comparison | Update Redis through Kafka, Flink and Feast Push. Compare with PostgreSQL history immediately before creation for 100 tickets including transfers and late events. Test retries and future data leakage. | Use Kubeflow Pipelines and MLflow to record data, versions and independent [wait prediction](#wait-time-prediction) results for P50, P90 and baseline, including team errors, latency and costs. Report [classification](#intent-classification) separately if tested. |
| Model operations and monitoring | Connect FastAPI to KServe. Prove ticket creation survives model outages and stale data. Restart queue-based indexing with one result per ID. Measure recovery time. | Use Evidently to distinguish bad batches from sustained drift. Retrain only with sufficient labels and degradation. Retain the previous version when a candidate is worse or too costly. |
| Retrieval and grounded answers | Compare semantic search in Qdrant, hybrid search with BM25 and added reranking. Measure retrieval, citation accuracy and latency. Revoke access between turns. | Compare two llama.cpp configurations with identical hardware, load and output limits. Vary one factor. Record cache state, time to first word, generation speed, memory and accuracy. |
| AI agent controls and tests | Record version, permissions and tools per [agent](#assistant-permissions). Exercise the MCP gateway with valid, unauthorized and over-budget turns and two independent sessions. | Use pytest and Langfuse for redacted call traces, sources, answers, budget violations and blocked Security bypass attempts. Inject a wrong citation to prove release blocking. Test repeat submissions. |

### Practical work (40 points)

| Item | Part one | Part two |
|---|---|---|
| Infrastructure and permissions | Use Docker, Kubernetes, Helm and a secret store. Test least privilege with allowed and denied calls. Verify dummy keys stay out of code and logs. | Use Terraform and Ansible to provision, detect and repair drift and tear down cloud resources. Restore a model from GCS on a clean GCP machine (S3 if changing environments). Compare results, costs and remaining resources. |
| Testing, deployment and rollback | Use GitHub Actions to test before, at and after approval expiry and at 5, 6 and 7 tool calls. Sign with Cosign. Have Kyverno block unapproved or incorrectly signed packages. | Under load deploy a version returning an old time with HTTP 200. Roll back automatically, measure time and errors and recheck the current appointment and recent revocation. |
| Observability and load testing | Follow a Prometheus and Grafana alert through an OpenTelemetry trace ID in Jaeger to redacted Loki logs. | Use Locust at three loads and record KEDA replica adjustments. Report configuration, raw data, throughput, p95, error rate, costs and release decision. |
| Impact and handover | Compare OR-Tools and the baseline on the [scheduling problem](#batch-scheduling) at both capacity levels. Test conflict with An's welcome separately. Report scheduled and waiting counts, waiting minutes, runtime and hard constraint violations. Accept only zero violations. | Reproduce from a clean checkout using the README. Submit the GitHub repository, diagrams, sourced data, build, test, rollback and teardown commands, evidence table and video. |

For every part record tools, run IDs, code and data versions, expected and observed results, log locations, cost, version retention or replacement decisions and video timestamps. Include failures. Separate local, cloud and untested work.

**Defense script.** Follow An's question from source data to answer. Change the appointment, attempt to view Bình's schedule, compare schedulers, retry an IT ticket and show the report. Finish with automatic recovery under load and a current permissions check.
