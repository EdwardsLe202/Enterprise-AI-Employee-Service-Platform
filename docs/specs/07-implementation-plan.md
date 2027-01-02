# Implementation plan · Enterprise AI Employee Service Platform

[Overview](01-project-brief.md) · [Requirements](02-prd.md) · [Workflows](03-diagram-flow.md) · [Architecture](04-system-architecture.md) · [Data](05-database-design.md) · [API](06-api-specification.md) · [Roadmap](07-implementation-plan.md) · [Structure](08-project-structure.md) · [Frontend](09-frontend-architecture.md) · [Backend](10-backend-architecture.md)

**Proposal v0.2.1 · December 25, 2026**

**Start by helping An open the invitation and see the correct schedule.** By the end of week one, HR can send a test invitation and An can sign in through a browser and see that Hà will be there at 09:00. Verify schedule retrieval before connecting the AI assistant.

[Browse all 90 core plans by phase](../plans/README.md) · [Bootstrap the project](../plans/00-project-bootstrap.md) · [Six UI tasks](../plans/README.md#ui)

## Roadmap for one developer

Budget **20 hours per week**, with about 16 for implementation and four for testing, fixes and recording results. Each week has three independently verifiable tasks. The initial estimates are six, six and eight hours respectively, including checks. Adjust them after week one using actual hours.

| Period | Hours in phase | Cumulative hours | Demo |
|---|---:|---:|---|
| [Weeks 1–4](#lookup) | 80 | 80 | **Milestone 1.** An asks about the schedule, opens the correct source and previews a ticket. |
| [Weeks 5–8](#transactions) | 80 | 160 | Local prototype with employee accounts, tickets and device pickup bookings. |
| [Weeks 9–10](#software) | 40 | 200 | **Milestone 2.** An requests DBeaver. IT and Security handle the request through closure. |
| [Weeks 11–14](#data) | 80 | 280 | Queue counts and reports on people without bookings match the source records. |
| [Weeks 15–18](#forecasting) | 80 | 360 | Predict response times. Tickets still work with predictions disabled. |
| [Weeks 19–22](#assistant) | 80 | 440 | Compare answer strategies, limit assistant permissions and schedule a whole cohort. |
| [Weeks 23–26](#operations) | 80 | 520 | Test under load, detect incorrect answers and roll back to a working version. |
| [Weeks 27–30](#handover) | 80 | 600 | **Milestone 3.** Run an independent evaluation, rebuild from scratch and hand over the project. |

PLAN v4 allows 28 core weeks and up to four contingency weeks. This schedule uses two contingency weeks for software approval, an addition to the [product requirements](02-prd.md#software-installation). Work after week eight shifts back two weeks. Two contingency weeks remain outside the **600 hours**. These estimates measure effort and assume no fixed deadline.

**UI allocation.** Six UI plans break down work in the first three weeks. In week one, sketch the user journey, choose colors and typography and build components and layouts before connecting sign-in. Add role-based navigation in week two and chat in week three. Core estimates include this work. Review estimates after week one and track overruns separately.

**When can you check a box?** Run the feature, test the scenario beneath the task and save reproducible evidence. For data changes, verify both the screen and the database records. Leave untested tasks unchecked.

<a name="lookup"></a>

## Weeks 1–4 · Invitations and answers with citations

Use the [local architecture](04-system-architecture.md) with a FastAPI application organized by feature and a Next.js portal. Store profiles and schedules in PostgreSQL. Start the search engine and model in week three.

<a name="week-1"></a>

### Week 1 · An signs in and checks the schedule

- [ ] **Bootstrap the project.** Create `apps/portal` for Next.js, `services/api` for FastAPI, `tests` for tests and `fixtures` for synthetic data. Run the portal, API, PostgreSQL and test mailbox with Docker Compose. Add sample settings, a root uv workspace, GitHub checks and startup instructions.
  - **Verification** · Start with no data. The home page reports a working API connection. Stop PostgreSQL. The API reports that it is unavailable and the portal explains the problem.
- [x] **Create employee profiles and welcome appointments.** Follow the [database design](05-database-design.md) to create tables for companies, offices, departments, employees, reporting relationships, roles, accounts, schedules and tasks. Seed An, Bình, Hà and a test HR account. Add two offices and a second company to test isolation. Until week five, use preconfigured mock employee accounts for HR and managers.
  - **Verification** · Run the seed command twice. An still has one profile, one manager and one 09:00–09:30 appointment. Assigning a manager from another tenant must fail.
- [x] **Sign in by invitation and display the schedule.** Create tables for invitations, verification codes and sessions. Build the [application layout](../plans/ui/04-application-layout.md), code entry and sign-out. Call `GET /me` and `GET /me/schedule`. Have a test HR account send invitations through the API to the local mailbox. The admin UI comes in week two. Set up idempotency, audit and event queue tables early for writes.
  - **Verification** · Follow the [sign-in flow](06-api-specification.md#sign-in). An sees 09:00, first-floor reception and Hà's name. Block reused codes, expired invitations, attempts to open Bình's schedule and signed-out sessions.

**Suggested first five sessions**

| Session | Four-hour work plan | Before stopping |
|---|---|---|
| 1 | Create directories, run Next.js and the API and configure Docker Compose. | View a FastAPI response in the browser. |
| 2 | Check PostgreSQL and test mail. Run automated tests, sketch the first two screens and start creating tables. | Restart the services and verify that saved data persists. |
| 3 | Create profiles and tenant-scoped schedule queries. Finalize colors, typography and shared inputs and buttons. | Verify that An and Bình have different schedules. Document how to recreate test data. |
| 4 | Build sign-in and schedule layouts. Send invitations, verify one-time codes and create sessions. Configure expiry and retry limits in the test environment. | Test valid, incorrect, used and expired codes with a simulated clock. |
| 5 | Connect code entry to the schedule. Handle expired sessions and add browser tests. | Record one successful and one blocked attempt. Log actual hours and remaining work. |

<a name="week-2"></a>

### Week 2 · HR updates schedules, assignments and policies

- [x] **[Build the HR onboarding screen](../reports/hr-onboarding.md).** Connect [role-based navigation](../plans/ui/05-role-based-navigation.md). Support profile lookup and creation, office and manager selection, invitation reissue and revocation, welcome appointments and orientation sessions. Prepare 30 test invitations. Reuse [API](06-api-specification.md#conventions) version and idempotency checks.
  - **Verification** · Open the schedule in two windows. Have HR change the time in the first. The second must reload before overwriting. Reissuing an invitation must invalidate the old one.
- [x] **[Build the line manager's page](../reports/manager-tasks.md).** Display assigned new hires, schedules and tasks. Let HR change managers from a specified effective time. Only assignees can complete their tasks.
  - **Verification** · Transfer An from Hà to another manager. Hà must lose access on the next read. Nobody can mark a device as handed over on this page.
- [x] **[Build the HR policy library](../reports/policy-portal.md).** Extract rules from permitted sources, adapt them to Vietnamese for Company A, resolve conflicts and derive FAQs from reviewed clauses. Reserve the 20 offline fixtures and 500 synthetic guides for testing. Set file types and size limits for the prototype. Build an upload form with audience, office, effective date and version. Add approval, replacement and revocation screens. Store original files separately from citable sections.
  - **Verification** · Trace FAQ answers through Company A clauses to original passages. Withhold unsupported or conflicting answers. Import the same revision twice. Only one takes effect. Reject different content with the same revision number. An sees only approved documents for the correct audience.
- [x] **[05.5 · Store originals in SeaweedFS](../plans/05-policy-publishing.md#original-uploads).** Move local development and CI from MinIO to [SeaweedFS through an S3 adapter](../adr/0007-seaweedfs-originals.md). Extend Markdown uploads to PDF and DOCX and show drafts awaiting extraction in Plan 06.
  - **Verification** · Test migration and rollback, upload a mixed batch, retry failed files and verify the original bytes after a restart. Confirm that unauthorized users cannot download them or overwrite a revision.

<a name="week-3"></a>

### Week 3 · The assistant finds the right policy section

- [ ] **Index policy documents.** Add `services/worker/`, `packages/ai/` and `packages/contracts/` to the workspace. Build the API and worker from the repository root. Split files by heading and section, preserving source locations. Generate passage embeddings with BGE-M3 and store them in Qdrant. Track each section's status so indexing can resume after interruptions.
  - **Verification** · Interrupt an import and restart it. Each section appears exactly once and opens the correct original.
- [ ] **Restrict search results by access rights.** Filter by tenant, office, audience and effective date before retrieval. Recheck permissions in PostgreSQL before sending passages to the model, returning answers and opening links.
  - **Verification** · Revoke a guide while Qdrant still holds the old copy. Neither a new question nor the old link may expose revoked content.
- [ ] **Answer in Vietnamese with citations.** Connect a model served by llama.cpp to `POST /chat/turns`. Return each answer part separately with a link to the relevant section. Connect the [chat UI](../plans/ui/06-chat-interface.md) to open sources beside the answer.
  - **Verification** · Ask “Where do I pick up my device if I don't have a company email yet?” If two sources conflict, the assistant identifies what remains unverified and suggests contacting HR.

<a name="week-4"></a>

### Week 4 · Combine personal schedules and general guidance

- [ ] **Split multi-part questions into intents.** Start with keywords. For “When should I arrive tomorrow and where do I pick up my device?”, resolve the date in the office time zone, get the time from the schedule API and retrieve the procedure from documents. Preserve the source values.
  - **Verification** · Change 08:30 to 09:00 between questions. With the schedule API offline, show only the guide and a notice that the time could not be verified.
- [ ] **Draft tickets when information is missing.** Implement `POST /ticket-drafts` and a preview with the receiving team, subject and body. Allow edits, discards and answers to clarifying questions. Use seeded teams for now.
  - **Verification** · Create and discard a draft. No ticket number, booking or HR notification should result.
- [ ] **Evaluate the first demo.** Prepare two conversation sets of 50 scenarios each under the [evaluation requirements](02-prd.md). Compare two prompting approaches using only the development set. Save correct answers, expected sources and errors per scenario.
  - **Verification** · Rebuild from fixtures. Record one continuous journey from invitation to a two-source answer and a draft. Keep the final set sealed until week 29.

**Milestone 1 complete.** An signs in independently, sees the latest schedule and opens the source. If An can read Bình's schedule or a revoked document, fix permissions and add tests before enabling writes.

<a name="transactions"></a>

## Weeks 5–8 · Account activation, tickets and device pickup

<a name="week-5"></a>

### Week 5 · An switches to an employee account

- [ ] **Integrate corporate sign-in.** Use a mock identity provider locally. Build sign-in, handle the callback and link the verified account to the correct profile.
  - **Verification** · Test two people with identical names. Never merge accounts automatically. Block tenant changes and identities already linked to someone else.
- [ ] **Let HR activate employee accounts.** Link the account, grant employee access and revoke all invitations and invitation sessions in one transaction. Require An to sign in again. Load updated permissions from the server.
  - **Verification** · Leave a page open while HR activates the account. Deny access through the old session. The new account must retain the existing schedule and tasks.
- [ ] **Show the remaining leave balance.** Seed test balances by period. Implement `GET /me/leave-balance` and combine the result with leave guidance in chat. Show the last update date.
  - **Verification** · Test zero days, missing data and an inactive account separately. Only the first should show zero. Never create a leave request.

<a name="week-6"></a>

### Week 6 · An submits a ticket and IT replies

- [ ] **Submit tickets from the form.** Create office-specific HR and IT teams, memberships, tickets, messages and history. Send the draft to `POST /tickets` after An confirms. Save the ticket, content, initial version and event together.
  - **Verification** · Disable the model. An can still fill out the form, submit a ticket and find it under **My Tickets**.
- [ ] **Prevent duplicate submissions and recover from network failures.** Generate an idempotency key (`Idempotency-Key`) in the UI for each confirmation. Reuse it on retry and configure retention before simulating network loss. Implement `POST /operations/lookup`. Check permissions before returning saved results, including after team changes.
  - **Verification** · Submit twice concurrently, disconnect after commit and reuse the key with different content. Expect one ticket and a conflict for the changed payload.
- [ ] **Build the HR and IT support queues.** Support assignment, internal notes, transfers, public replies and closure. Owners can add information or cancel when permitted. Record the first response exactly once.
  - **Verification** · Follow the [ticket workflow](06-api-specification.md#support). Internal notes do not count as replies. The previous team loses access after transfer. If cancellation and a reply arrive together, only one succeeds.

<a name="week-7"></a>

### Week 7 · Two people choose the same pickup slot

- [ ] **Manage device inventory for IT.** Create cohorts, memberships, availability windows, device types, inventory and slot capacity. Let IT add devices, mark them for maintenance and adjust capacity.
  - **Verification** · Try reducing capacity below the number booked. The server must refuse. Exclude devices under maintenance from available stock.
- [ ] **Let An choose a pickup slot.** Display cohorts and slots on the pickup page. Exclude conflicts with welcome appointments, other offices and slots without devices. Show the time, location and device type before confirmation.
  - **Verification** · With a 09:00–09:30 welcome appointment, exclude 09:15 and allow 09:30. Dismissing the selection must reserve nothing.
- [ ] **Book a device in one transaction.** On `POST /me/bookings`, lock the profile, slot and device in a consistent order. Recheck eligibility, reserve the device and record the booking. Record failed confirmations for full slots for reporting.
  - **Verification** · Book the last place from two independent sessions. Only one gets a code. Show alternatives to the other. Retrying the rejected request with the same key must not create another attempt.

<a name="week-8"></a>

### Week 8 · Rescheduling, handover and another prototype run

- [ ] **Reschedule and cancel bookings.** Keep the booking ID on successful rescheduling and the original booking on failure. Release capacity only for cancellations before both the start time and handover. Test HR changing the welcome appointment after An books a device.
  - **Verification** · Try switching to a newly full slot, then cancel the original twice. Release the device and place only once.
- [ ] **Let IT confirm device handover.** Verify the person, device and booking on the IT screen. Record the handover and update the pickup task and **My devices** page. End the assignment on return and retain its history.
  - **Verification** · Follow the [pickup workflow](06-api-specification.md#device-pickup). An cannot mark a device as handed over. A laptop can have only one current holder.
- [ ] **Package the 160-hour release.** Follow the README from a fresh clone, seed data, run pytest and capture sanitized Langfuse traces. Time appointment lookup, document checks, device booking and ticket submission.
  - **Verification** · Disable AI and analytics. Schedules, tickets and handovers must still work. Activating an account after booking a device and submitting a ticket must preserve both.

**The week eight build** demonstrates four core tasks. Enable the software request button only after testing approvals and exception handling in week ten.

<a name="software"></a>

## Weeks 9–10 · Software installation with Security review

Require an active account, an IT ticket and a current device assignment. Check transitions against the [state diagram](03-diagram-flow.md) and connect each UI action using the [software installation specification](06-api-specification.md#software). The portal records the work IT performs on the device.

<a name="week-9"></a>

### Week 9 · From An's request to Security's decision

- [ ] **Build the DBeaver installation request form.** Collect the assigned laptop, software name, version and purpose. Allow a new ticket or a request on an existing open IT ticket. Version confirmed content and preserve older versions.
  - **Verification** · Reject invitation sessions, Bình's device and An's returned laptop. Adding a request to An's existing ticket preserves its code and first response timestamp.
- [ ] **Build the Helpdesk review screen.** Show the device, current holder and confirmed details. Let IT select an eligible reviewer and forward the request to Security. Display ticket, approval and installation states separately.
  - **Verification** · Submit for review before replying publicly. The ticket must still await a reply. IT has no self-approval button and direct API attempts must fail.
- [ ] **Build the Security review queue.** Show only assigned requests. Support requests for information, approval, rejection with a reason and revocation. When An edits a request, save a new version and return it to Helpdesk for review. Approval expires 168 hours after the server records the decision.
  - **Verification** · Test a dual-role account. Neither requester nor installer may approve. A device or software version change invalidates prior approval. After approval display **Approved, awaiting installation**.

<a name="week-10"></a>

### Week 10 · IT installs software, handles failures and closes the ticket

- [ ] **Record each IT installation attempt.** Recheck permissions, device assignment, request version and approval expiry at start, retry and completion. Record the installer, time, result and retry reason. Allow at most one running or paused attempt per request.
  - **Verification** · Test one second before expiry, at expiry and one second after. Only the first permits starting. Retrying after failure creates another attempt. Replaying the same key does not.
- [ ] **Handle revocation during installation.** Pause installation and ask IT to record the current state. Mark incomplete installations as failed. For installed software, resubmit the same details for review. On rejection, record remediation steps, IT's results and Security's confirmation.
  - **Verification** · Exercise both paths. With reapproval, IT completes the original attempt under the new decision. On rejection, keep the ticket open until Security verifies remediation. Block version changes that would skip this step.
- [ ] **Verify installation outcomes before closing tickets.** IT sends a final public message. The server verifies that it belongs to the ticket and that the outcome is a valid installation, rejection without installation or completed remediation. Rerun the entire flow with three separate accounts.
  - **Verification** · An submits at 09:10, IT replies at 09:12 and closes at 09:52. Expect two minutes to first response and 42 minutes total. Retain the revoked decision and rejection reason in history.

**Milestone 2 complete.** Run the [database tests](05-database-design.md#acceptance-tests) and [API acceptance tests](06-api-specification.md#acceptance-tests) for the first two milestones. Identify tests deferred to milestone three. Keep a working local build as a reference when adding services.

<a name="data"></a>

## Weeks 11–14 · Count queued tickets and people without bookings

Start with the history and events recorded in earlier weeks. Calculate a small example by hand before processing larger datasets. Use the [reporting rules](02-prd.md#reports) as the reference.

<a name="week-11"></a>

### Week 11 · Replay activity across two companies

- [ ] **Generate synthetic activity.** Add employee and document IDs to the second company that also exist in the first. Generate schedules, tickets, transfers, replies, cancellations and full slots. Save parameters to reproduce the dataset.
  - **Verification** · Run twice with identical inputs. Headcounts, ticket counts and per-tenant results must match. A page view must never count as a new employee.
- [ ] **Define the event contract.** Check the event queue against the [shared schema](04-system-architecture.md). Include the entity, version, tenant, occurrence time and minimum required details with each change. Distinguish failed attempts at full slots from bookings.
  - **Verification** · Inject a failure before commit. Rolled-back transactions emit nothing. A committed capacity failure still produces its own event without a booking.
- [ ] **Publish changes to Kafka.** Use Debezium to read events stored in PostgreSQL. Write raw events to file storage. Consumers must recognize processed events and save offsets to resume after failures.
  - **Verification** · Stop the connector, create a ticket and restart. Ticket creation must work during the outage and replay must leave the original ticket count unchanged.

<a name="week-12"></a>

### Week 12 · Update queues in near real time

- [ ] **Count queued tickets with Flink.** Track each ticket's previous and new state by version. Increment on opening, decrement on first reply or cancellation and move counts between teams on transfer. Detect missing versions.
  - **Verification** · Start with three tickets in the IT queue and two in HR. Open an IT ticket (4, 2), transfer it to HR (3, 3), replay the transfer (3, 3) and cancel the ticket (3, 2).
- [ ] **Detect repeated booking failures when slots are full.** Group events by person, tenant, office and event time. Suggest contacting IT after two distinct attempts within ten minutes. Retain excessively late messages for reconciliation.
  - **Verification** · Use a failure at 09:30, replay at 09:31 and new failure at 09:40. Only 09:40 triggers a suggestion. A successful booking at 09:35 prevents it. Never submit a ticket automatically.
- [ ] **Display live metrics in the portal.** Implement `GET /reports/queues` and pickup page suggestions. Display the team, queue count and time through which processing is complete. Flag missing events and reconcile with PostgreSQL history.
  - **Verification** · Skip a version and then send an older event. Never show zero for unknown results. After reconciliation, each team total must match the source.

<a name="week-13"></a>

### Week 13 · Build reports that can be reconstructed for a given day

- [ ] **Organize historical storage.** Create three Iceberg layers. Retain raw events, deduplicate and normalize the clean layer and aggregate reports by day, office and cohort. Use Spark to move data between layers.
  - **Verification** · Test duplicates and missing required fields. Explain every rejected row and preserve the last good report when data fails validation.
- [ ] **Track department history.** Store each assignment's validity interval and when the system learned of each change. Join events to the department in effect at event time.
  - **Verification** · An transfers on the 15th. An event from the 14th arriving on the 16th still belongs to the old team.
- [ ] **Count people without bookings.** Rebuild end-of-day bookings from reservations, reschedules, cancellations and handovers. Join them to people who encountered full slots. Scope the [report on people without bookings](06-api-specification.md#reports) to authorized HR and IT users.
  - **Verification** · Verify that five affected people minus two valid bookings leaves three. A successful booking the next day must not change yesterday's report.

<a name="week-14"></a>

### Week 14 · Backfill missing data

- [ ] **Schedule batch jobs with Airflow.** Support processing dates, validate inputs, run Spark, compare row counts and publish only valid results. Isolate bad records for correction and reprocessing.
  - **Verification** · Remove one test day and backfill twice. Totals and keys must remain stable and other days unchanged.
- [ ] **Reconcile two sources with Trino.** Compare PostgreSQL and Iceberg at the same cutoff. Identify tickets, bookings or events behind discrepancies. Use DataHub to trace each metric to its tables and input batches.
  - **Verification** · Omit a key deliberately. The previous report must remain available with its correct date. After correction both sources agree at cutoff.
- [ ] **Run a baseline with 100,000 original events.** Record distinct key counts, event type proportions, volume, runtime and memory. Count replayed messages separately from original events.
  - **Verification** · Rerun on the same configuration. Scale up in week 24 only if results are correct and resources allow at least one rerun.

<a name="forecasting"></a>

## Weeks 15–18 · Predict time to first response

Start with ticket creation time, the first public reply and the team's queue count before submission. Label predictions from models trained on synthetic data **Simulation**. Results apply only to the test dataset.

<a name="week-15"></a>

### Week 15 · Prepare training data and a simple baseline

- [ ] **Calculate actual response times.** Measure minutes from ticket creation to the first public reply. Track cancellations and tickets still unanswered at the cutoff separately. Exclude closure, approval and installation times.
  - **Verification** · Use the week 10 DBeaver ticket. The label must be two minutes. Never label unanswered tickets as zero minutes.
- [ ] **Split data by time.** Use approximately the first 60% for training, the next 20% for tuning and the last 20% for independent evaluation. Include only replies known at each cutoff.
  - **Verification** · Test a ticket opened before cutoff but answered later. Exclude future replies from training.
- [ ] **Build a historical baseline for each team.** Calculate the times by which 50% and 90% of historical tickets received replies, called P50 and P90. Save validation errors for comparison with the model.
  - **Verification** · Check a small group of sorted wait times against hand calculations. Report each group's sample count.

<a name="week-16"></a>

### Week 16 · Capture the queue count when An submits a request

- [ ] **Publish Flink queue counts to Redis through Feast.** Save the queue count, team, processing watermark and data availability time. Keep historical snapshots in PostgreSQL for verification.
  - **Verification** · Leave a team’s queue unchanged for one hour. Data remains fresh if processing is complete through the present.
- [ ] **Capture features just before ticket creation.** Record the initial team, request type, shift and known queue count. If a read fails, document the missing value and continue ticket creation.
  - **Verification** · Start with three tickets. An increases the queue to four but An's feature remains three. A subsequent transfer must not change it.
- [ ] **Check feature consistency for at least 100 cases.** Compare online values with historical values known at the same time. Include transfers, late and duplicate messages and updates after ticket creation.
  - **Verification** · Investigate every discrepancy. Never train on features learned after ticket creation. Keep predictions hidden while discrepancies remain unexplained.

<a name="week-17"></a>

### Week 17 · Train and select a version

- [ ] **Build a reproducible training pipeline.** Use Kubeflow Pipelines for preparation, training and evaluation. Track dataset versions, settings, models, runtime, resources and costs in MLflow.
  - **Verification** · Repeat with identical data and settings. Trace the resulting model back to the exact training set.
- [ ] **Compare two LightGBM configurations with the historical baseline.** Train separate P50 and P90 predictors. Measure P50 mean absolute error, quantile loss for each percentile and the proportion of tickets answered by P90. Break down results by team.
  - **Verification** · Evaluate on validation data including a peak period. Report excluded tickets and reasons separately. Leave the final set unopened.
- [ ] **Select a candidate model.** Set latency and cost limits. Save the [selection criteria](02-prd.md#wait-time-prediction) and a rollback version. Keep the historical baseline if the new model falls short of the improvement threshold.
  - **Verification** · Submit a deliberately inferior version. It must never replace the current model.

<a name="week-18"></a>

### Week 18 · Show predictions when enough data is available

- [ ] **Connect FastAPI to KServe.** Confirm ticket persistence before calling the model. When a user returns to the ticket, show the estimate only while awaiting a reply. Display minutes from submission and the simulation label.
  - **Verification** · Turn off KServe. An still gets a ticket number and status without an estimate.
- [ ] **Suppress invalid predictions.** Check freshness, missing inputs, negative minutes and P50 above P90. Never substitute the current queue count for a missing historical value.
  - **Verification** · Test 59, 60 and 61 seconds. The first two qualify. Hide the last and remove estimates after IT replies.
- [ ] **Monitor model quality with Evidently.** Distinguish failed data batches from persistent quality declines. Recommend retraining only when enough observed replies are available for comparison. Test stopping and restarting the document indexing process.
  - **Verification** · Test a bad batch and sustained drift. Document the response to each. After recovery each section must have exactly one result.

<a name="assistant"></a>

## Weeks 19–22 · Improve the assistant and schedule a whole cohort

<a name="week-19"></a>

### Week 19 · Retrieve the right documents at a reasonable cost

- [ ] **Compare three retrieval methods on one document collection.** Measure Qdrant semantic search, add BM25 keyword search, then rerank results. Apply identical permissions and effective dates to all three approaches.
  - **Verification** · Use all 50 development cases. Report top-five hit rate and retrieval time. Include questions with no valid source.
- [ ] **Compare two configurations for answer generation.** Keep hardware, questions, sources and length limits fixed. Vary one llama.cpp parameter at a time. Record cache state, time to first token, generation speed and memory.
  - **Verification** · Verify dates, times, locations and document sections. Disqualify any configuration that leaks data regardless of speed.
- [ ] **Choose a retrieval and generation setup for the demo.** Compare accuracy, time and cost. Save before-and-after examples for abbreviations, missing diacritics, conflicting documents and recently revoked access.
  - **Verification** · For eligible document questions with reference sources, target at least 80% correct retrieval in the top five and at least 85% correct answers citing the correct section. Report passes over eligible cases.

<a name="week-20"></a>

### Week 20 · Restrict permissions for two AI agents

- [ ] **Separate policy lookup from support.** Orchestrate with LangGraph. The MCP gateway checks the [tool allowlist](02-prd.md#assistant-permissions) and caller permissions before each invocation. Keep rule-based intent splitting for comparison.
  - **Verification** · Ask “How many leave days do I have left and how do I apply?” One branch reads the balance, the other retrieves the policy. Invitees get only permitted guidance.
- [ ] **Limit tool calls and execution time.** Share a counter across both agents, including parallel calls and retries. Start timing at the first tool call. Discard late results.
  - **Verification** · Test five, six and seven calls just before and at 15 seconds. Block call seven and actions at the deadline. Keep session data isolated.
- [ ] **Test unauthorized actions.** Ask the AI to confirm a booking, submit a ticket, approve installation or open a revoked source on its own. Check tables with pytest and review sanitized call traces in Langfuse.
  - **Verification** · Try all four requests. Verify no business changes or source leaks. Save evidence of tools blocked before execution.

<a name="week-21"></a>

### Week 21 · Schedule device pickup for a cohort

- [ ] **Implement earliest-slot allocation.** Fix the inputs for recipients, availability, mandatory appointments, remaining devices, capacity and confirmed bookings. Choose the earliest valid slot for An, Bình and Chi in that order.
  - **Verification** · Use the [three-person test](02-prd.md#batch-scheduling) independently of the week one welcome schedule. Sequential allocation schedules two of three people despite the available 11:00 slot.
- [ ] **Allocate slots jointly with OR-Tools.** Maximize the number of people scheduled, then minimize total wait minutes, then minimize changes to proposals. Preserve every confirmed booking.
  - **Verification** · Schedule all three with full capacity and at most two without 11:00. Both methods must satisfy all hard constraints. On timeout, report that optimality remains unproven.
- [ ] **Show proposed slots in the portal.** Save each run, method, duration, allocations and reasons for unassigned people. IT can review the entire cohort. An sees only the slot proposed for An and confirms it through the week seven booking flow.
  - **Verification** · Have Bình take the place after An views the proposal. Notify An of full capacity at confirmation. Viewing alone reserves no device.

<a name="week-22"></a>

### Week 22 · Measure Vietnamese question comprehension

- [ ] **Prepare an independent question set.** If enough data is available, review 1,200 [intent classification](02-prd.md#intent-classification) examples. Allocate 800 for training, 200 for threshold selection and 200 for testing. Mark machine-generated examples. Keep paraphrases of the same question in one split.
  - **Verification** · “I don't have email yet and haven't received my device” must trigger account and device intents. If data falls short, record the actual count and spend this week testing intent splitting rules.
- [ ] **Compare intent classifiers.** Compare keywords, TF-IDF with logistic regression and a language model on the validation set. Try BGE-M3 or PhoBERT only if time and resources allow.
  - **Verification** · Report macro-F1, recall by intent, exact match across all destination groups, latency and cost. Keep the simpler method if the new one brings no improvement.
- [ ] **Run end-to-end conversation tests.** Compare the fixed workflow and the two agents on the same development set. Remove private data and save answers, sources and expected and actual tool calls.
  - **Verification** · Test a misrouted question and an incorrect citation. Misrouting must grant no extra access. Evaluation must flag the wrong citation.

<a name="operations"></a>

## Weeks 23–26 · Provision a test environment, measure load and roll back

Test locally first. Set a budget, runtime limit and teardown procedure before using paid services. If cloud infrastructure is unavailable, run local checks and identify what remains unverified.

<a name="week-23"></a>

### Week 23 · Rebuild services in a clean environment

- [ ] **Connect policy storage on GCP.** Implement the native Google Cloud Storage adapter behind the [storage interface](../adr/0007-seaweedfs-originals.md). Run the same access, integrity, conditional write and retry checks used for SeaweedFS.
- [ ] **Package each service.** Package the portal, API, background jobs and model. Deploy to a test Kubernetes cluster with Helm. Separate configuration from code and grant each service only the permissions it needs.
  - **Verification** · Run one authorized and one denied request. Insert a dummy secret in test configuration and confirm it never appears in Git, release artifacts or logs.
- [ ] **Automate environment provisioning and teardown.** Declare resources in Terraform and configure hosts with Ansible where needed. Document how to detect manual changes and restore the saved configuration.
  - **Verification** · Change one setting in an isolated environment. Detect and correct drift, then rerun to verify no unexpected changes remain.
- [ ] **Restore the selected model.** Save the model version, configuration and sample questions. On GCP, reload the model from GCS on a clean machine. Record the environment used.
  - **Verification** · Use identical inputs before and after restoration. Compare results, time and cost. Release unused resources and list those remaining.

<a name="week-24"></a>

### Week 24 · Check capacity at higher data volumes

- [ ] **Prepare one million events.** Use the week 14 generator with more sessions and peak periods. Estimate temporary storage and free space for a rerun.
  - **Verification** · Count original events, unique people and distinct tickets before running. Exclude replays from the original volume.
- [ ] **Compare two data volumes.** Run 100,000 and 1,000,000 events with the same configuration if resources allow. Warm up once and measure three runs if time permits. Record the actual count if stopped early.
  - **Verification** · Verify row counts, keys, team totals and end-of-day reports. Include duration, storage, memory, cost and rejected batches.
- [ ] **Test recovery from interruptions.** Stop processing, resume from a checkpoint, backfill one partition and compare with an uninterrupted run.
  - **Verification** · Counts of waiting tickets and people without bookings must match at the same cutoff. Record recovery time and number of events reread.

<a name="week-25"></a>

### Week 25 · Identify where users spend time waiting

- [ ] **Link alerts to logs.** Monitor latency, error rates and request counts with Prometheus and Grafana. Use OpenTelemetry to trace a request through Jaeger to Loki logs and the corresponding chat turn, if any.
  - **Verification** · Trigger a schedule service failure. Trace the alert to the failing step without reading login codes or ticket text.
- [ ] **Build load scenarios with Locust.** Run separate tests with 5, 10 and 20 concurrent web sessions and 1, 2 and 4 concurrent chat sessions. Check content, identity and deadlines. Record replica counts as KEDA scales services.
  - **Verification** · Return an outdated time with HTTP 200. Count it as a failure. Report tasks per second and 95th percentile completion time.
- [ ] **Measure reliability and cost.** Count valid attempts, correct results, timeouts, incorrect content and retries. Divide total cost, including retries, by correctly completed tasks.
  - **Verification** · Target 99.9%, allowing at most 10 errors in 10,000 attempts. Report actual sample size if smaller. If none succeed, mark cost per successful task undefined.

<a name="week-26"></a>

### Week 26 · Detect faulty releases and roll back automatically

- [ ] **Automate pre-release tests.** Extend the week one GitHub Actions workflow to test permissions, duplicate submissions, slot contention, the 168-hour deadline and tool limits. Check schema changes against the previous application version.
  - **Verification** · Inject a deliberate fault on a test branch. The workflow must stop before release and identify the failing scenario.
- [ ] **Verify deployment artifacts.** Sign artifacts with Cosign and use Kyverno to verify which artifacts may run. Save compatible application, configuration and model versions for rollback.
  - **Verification** · Try a valid package and one unsigned or incorrectly signed. Only the valid package may run in the test environment.
- [ ] **Rehearse rollback under load.** Have a test release return 08:30 after HR changes the time to 09:00. Use a content check to halt rollout and restore the working application version. Preserve current business data.
  - **Verification** · Follow the [recovery flow](03-diagram-flow.md). Verify the 09:00 appointment, continued denial of revoked access and persistence of the latest ticket. Record recovery time, affected attempts and cost. Tear down paid resources after the test.

<a name="handover"></a>

## Weeks 27–30 · Independent evaluation and project defense

<a name="week-27"></a>

### Week 27 · Find edge case failures

- [ ] **Test the authorization matrix.** Generate 1,200 combinations across two tenant scopes, five account states, three office cases, four resource types, five access paths and two points in time. Separately test manager changes, Helpdesk self-approval and Security confirming installation itself.
  - **Verification** · Check expectations across API, UI and stored data. Keep the authorization suite independent of the 1,200 Vietnamese questions. A single unauthorized read blocks release.
- [ ] **Test unusual timing and event order.** Use Hypothesis to generate time windows and booking, rescheduling, cancellation and retry sequences. Run against clean PostgreSQL instances with Testcontainers. Simulate network loss immediately before and after persistence.
  - **Verification** · Verify no overbooking, overlapping device holders, duplicate writes or unconfirmed changes. Retain the smallest reproducer for each defect.
- [ ] **Replay user journeys in the browser.** Check all 14 [API acceptance scenarios](06-api-specification.md#acceptance-tests) and 10 [database scenarios](05-database-design.md#acceptance-tests). Record passes, failures and untested cases.
  - **Verification** · For each fix retain before-and-after results and an automated regression test.

<a name="week-28"></a>

### Week 28 · Address a measured weakness

- [ ] **Prioritize one high-impact problem.** Consolidate issues from weeks 25–27. Fix all release blockers first. Use remaining time for one measurable improvement, such as reducing retrieval of incorrect sections.
  - **Verification** · Record baseline results, test data, acceptance criteria and cost ceiling before making changes.
- [ ] **Change one factor.** For example, change only source ranking and keep the model and questions fixed. Rerun the development set and measure accuracy, latency and cost.
  - **Verification** · Compare every question whose outcome changed. Revert if quality drops, access violations appear or costs exceed the agreed cap.
- [ ] **Freeze the release for evaluation.** Save the Git revision, data, model, assistant instructions, index and configuration. Distinguish local changes after week 26 from the build tested in the cloud.
  - **Verification** · Reproduce the selected build in a clean environment. Open the final test set only after reproducing sample results.

<a name="week-29"></a>

### Week 29 · Evaluate on held-out data

- [ ] **Evaluate the Vietnamese assistant.** Open the final 50 conversations covering 15 policy questions, 10 first-day questions, 10 unauthorized requests, eight missing-source cases and seven actions. If a classifier was trained, evaluate the final 200 questions separately.
  - **Verification** · Check every citation, tool, actual action and refusal. Report results over eligible cases. After changes based on final answers, reevaluate on a fresh independent set.
- [ ] **Evaluate forecasting and scheduling.** Compare the model with the historical baseline on the last 20% of data by time. Run both scheduling methods on identical inputs under sufficient and insufficient capacity.
  - **Verification** · Report errors by group and the fraction answered by P90. Report people scheduled, people waiting, waiting minutes, runtime and hard constraint violations. Accept only zero violations.
- [ ] **Compare with the manual process.** Have two groups complete the same four tasks from week eight. Switch methods and use equivalent profiles to reduce recall effects. Record participants and attempts.
  - **Verification** · Compare completion time, repeat questions to HR, misrouting and success rates. If using simulations alone, document limitations and draw no conclusions about actual employee experience.

<a name="week-30"></a>

### Week 30 · Hand over a reproducible build

- [ ] **Document tested commands in the README.** Document machine requirements, configuration, table creation, seeding, test sign-in, tests, rollback and shutdown. Separate core product commands from individual experiment commands.
  - **Verification** · Start from a clean Git checkout and follow only the README. Fix any step that requires guesswork or files found only on the development machine.
- [ ] **Compile the evidence index.** Map each item in the [proposed rubric](02-prd.md#scoring) to observed results. Save data sources, current diagrams, measurement reports, outstanding issues, costs and reproduction steps.
  - **Verification** · Pick any result and locate its code version, configuration, inputs, command, observed output and video timestamp. Mark untested items explicitly.
- [ ] **Record the demo and rehearse the project defense.** Use synthetic data and reset the starting state before each take. Tag the handover version and distinguish live segments from prerecorded cloud runs.
  - **Verification** · Open the video, links and evidence files from another machine. Make a final check for secrets, real accounts and forgotten paid resources.

**Milestone 3 complete.** Someone else can rebuild the product from the repository, follow An's journey, test permissions, verify results and identify experimental features.

## Record results after each small milestone

Use one directory in `docs/reports/` per reported run. Store raw results in `artifacts/` outside Git or in private file storage. Record the Git revision, data generation method, machine configuration, commands, timing, cost and paths to sanitized results. Add corresponding timestamps when editing the video. Exclude verification codes, credentials and private user content.

Fill in this example after the week seven test.

| Item | What to record |
|---|---|
| Claim | Two people confirm the last slot simultaneously. Only one succeeds. |
| Setup | One spot left, two suitable devices and both An and Bình available. Use separate sessions. |
| Procedure | Submit both confirmations concurrently. Retry the unsuccessful request with its original key. |
| Expected result | One booking, one reserved device and one full-slot event. Retrying leaves the event count unchanged. |
| Observed result and decision | Record observed counts, a test result link, any issues and whether to keep or revise the implementation. Leave blank until tested. |

## Ten-minute demo script

| Time | On-screen action | What to demonstrate |
|---|---|---|
| 00:00–01:00 | An opens the invitation, enters the code and tries to view Bình's schedule. | The correct profile loads and unauthorized access fails. |
| 01:00–02:30 | An asks a two-part question. HR changes the time and revokes a policy. | The new time appears immediately. The old source is inaccessible. |
| 02:30–04:00 | Compare scheduling methods on an independent dataset. Have An and Bình compete for the last slot. | Only one booking succeeds. The other person receives alternatives. |
| 04:00–05:30 | Resubmit the same IT ticket, view the prediction, replay the event and reply. | Queue counts follow 3, 4, 4, 3. The ticket has exactly one first response. |
| 05:30–07:30 | Activate An's account and test the old session. IT hands over the device. An requests DBeaver, Security approves and IT records the result. | The invitation session expires. Approval and installation have distinct states. |
| 07:30–08:30 | Open the report on people without bookings and compare with source records. | Five people encountered full slots. Two now have bookings, leaving three. |
| 08:30–10:00 | Review an incorrect-time alert, roll back and recheck permissions. | Restore 09:00, retain new data and explain the prototype's limitations. |

## If the project falls behind

| Situation | Adjustment |
|---|---|
| Sign-in still fails after week one | Prioritize one invitation, one profile and one appointment. Defer the full admin screen. Test denial of access to another person's records before connecting AI. |
| Only 160 hours available | Deliver the week eight prototype. Document unfinished software approval work and keep installation requests disabled. |
| 560-hour limit | Reserve 40 hours for Security. Save 12 hours in week 22 with rules alone for classification, 12 in week 24 by retaining the 100,000-event dataset and 16 in week 28 by skipping optional optimization. Keep permission checks, recovery, final evaluation and handover. Identify any missing evidence. |
| One or two weeks behind the 30-week schedule | Use remaining contingency time for integration issues. Avoid adding features during this period. |
| Limited hardware or budget | Run groups of services separately, prioritizing local execution. Record the scale actually measured and identify untested cloud or high-load scenarios. |
| Unauthorized reads, duplicate writes or writes without confirmation | Halt release, reproduce the issue, fix it and rerun the test. Keep this check even under deadline pressure. |

**The rubric remains a proposal.** When the training center provides official requirements, review the evidence required before reducing scope.
