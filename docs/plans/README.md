# Implementation plans by phase

**Start with [project bootstrap](00-project-bootstrap.md).** In the first six hours, get the portal running, verify API and PostgreSQL connectivity and receive a test email. Then [map the UI journey](ui/01-ui-ux-design.md) and [create profiles and welcome appointments](01-employee-data.md).

The [30-week roadmap](../specs/07-implementation-plan.md) contains **8 phases, 90 core plans and 6 detailed UI plans**. Each plan covers an independently testable task. Filename numbers indicate sequence only.

[Project structure](../specs/08-project-structure.md) · [Frontend](../specs/09-frontend-architecture.md) · [Backend](../specs/10-backend-architecture.md) · [UI track](#ui)

| Phase | Weeks | Plans | Estimated hours | Cumulative hours |
|---|---|---:|---:|---:|
| [1. Setup, sign-in and information lookup](#foundation) | 1–4 | 12 | 80 | 80 |
| [2. Accounts, support tickets and device pickup](#services) | 5–8 | 12 | 80 | 160 |
| [3. Software approval](#approvals) | 9–10 | 6 | 40 | 200 |
| [4. Data and reporting](#data) | 11–14 | 12 | 80 | 280 |
| [5. First response time prediction](#forecasting) | 15–18 | 12 | 80 | 360 |
| [6. AI assistant and batch scheduling](#assistant) | 19–22 | 12 | 80 | 440 |
| [7. Infrastructure, load testing and recovery](#operations) | 23–26 | 12 | 80 | 520 |
| [8. Acceptance, evaluation and handover](#handover) | 27–30 | 12 | 80 | 600 |

The estimate assumes one person working 20 hours per week. The three weekly tasks take approximately 6, 6 and 8 hours including tests. The remaining two contingency weeks fall outside the 600 hours. Each file suggests where to put the code.

**Tracking progress.** Check off individual steps in the plan you are working on. After tests pass and you save redacted evidence in `docs/reports/`, check the corresponding box in the [master plan](../specs/07-implementation-plan.md). Record only work actually performed. If resources prevent an experiment, explain why, what you tested instead and how that limits the findings.

Each plan lists prerequisites. Independent work can proceed in parallel once inputs are available. For example, after profiles and sign-in are ready, HR policy work can proceed alongside the manager screen. Each row suggests an order for a solo developer.

<a name="ui"></a>

## Shared UI · Weeks 1–3

These six plans break down first-phase UI work. The 90 core plans already include that time. Check each UI step and verify it again with the corresponding screen. Start as soon as the status page works. Build layouts with fixtures, then connect the API one screen at a time. Revisit estimates after week one if work takes longer than expected.

| When | Task | Ready to proceed when |
|---|---|---|
| Week 1, after setup | [Map An's journey](ui/01-ui-ux-design.md) | Mobile and desktop layouts exist for sign-in, schedules and chat. |
| Week 1, before forms | [Colors, typography and spacing](ui/02-design-system.md) | The status page shows Vietnamese text, errors and focus clearly. |
| Week 1, before session integration | [Component library](ui/03-ui-component-library.md) | Inputs, buttons, appointment cards and errors are reusable. |
| Week 1, before [sign-in](02-invitation-login.md) | [Layouts and navigation](ui/04-application-layout.md) | Sign-in and workspace pages work on small screens. |
| Week 2, before the [HR page](03-hr-onboarding.md) | [Role-based navigation](ui/05-role-based-navigation.md) | Session changes clear old data and direct links enforce permissions. |
| Week 3, before [grounded Q&A](08-grounded-answers.md) | [Chat UI](ui/06-chat-interface.md) | Each part opens its own source and handles errors and revocation. |

Reuse shared components for tickets, devices and approvals in their respective plans. Check loading, empty, error and revoked access states and keyboard navigation on each new page.

<a name="foundation"></a>

## Phase 1 · Setup, sign-in and information lookup

[Weeks 1–4](../specs/07-implementation-plan.md#lookup) · 12 plans · 80 hours

| Week | First task | Second task | Final task |
|---|---|---|---|
| 1 | [Bootstrap the project](00-project-bootstrap.md) | [Create employee profiles and welcome appointments](01-employee-data.md) | [Sign in by invitation and display the schedule](02-invitation-login.md) |
| 2 | [Build the HR onboarding screen](03-hr-onboarding.md) | [Build the line manager's page](04-manager-tasks.md) | [Build the HR policy library](05-policy-publishing.md) |
| 3 | [Index policy documents](06-policy-indexing.md) | [Restrict search results by access rights](07-policy-access.md) | [Answer in Vietnamese with citations](08-grounded-answers.md) |
| 4 | [Split multi-part questions into intents](09-multi-part-chat.md) | [Draft tickets when information is missing](10-ticket-drafts.md) | [Evaluate the first demo](11-first-demo.md) |

**Outcome** · An opens an invitation, sees the correct schedule, asks a two-part question and opens the correct sources. The draft remains unsent.

<a name="services"></a>

## Phase 2 · Accounts, support tickets and device pickup

[Weeks 5–8](../specs/07-implementation-plan.md#transactions) · 12 plans · 80 hours

| Week | First task | Second task | Final task |
|---|---|---|---|
| 5 | [Integrate corporate sign-in](12-company-login.md) | [Let HR activate employee accounts](13-employee-activation.md) | [Show the remaining leave balance](14-leave-balance.md) |
| 6 | [Submit tickets from the form](15-ticket-submission.md) | [Prevent duplicate submissions and recover from network failures](16-safe-retries.md) | [Build the HR and IT support queues](17-support-queue.md) |
| 7 | [Manage device inventory for IT](18-device-inventory.md) | [Let An choose a pickup slot](19-available-slots.md) | [Book a device in one transaction](20-booking-confirmation.md) |
| 8 | [Reschedule and cancel bookings](21-booking-changes.md) | [Let IT confirm device handover](22-device-handover.md) | [Package the 160-hour release](23-local-release.md) |

**Outcome** · An switches to a corporate account, submits a ticket and picks up a device. When two people compete for the last slot, only one booking succeeds.

<a name="approvals"></a>

## Phase 3 · Software approval

[Weeks 9–10](../specs/07-implementation-plan.md#software) · 6 plans · 40 hours

| Week | First task | Second task | Final task |
|---|---|---|---|
| 9 | [Build the DBeaver installation request form](24-software-request.md) | [Build the Helpdesk review screen](25-helpdesk-review.md) | [Build the Security review queue](26-security-review.md) |
| 10 | [Record each IT installation attempt](27-installation-attempts.md) | [Handle revocation during installation](28-installation-recovery.md) | [Verify installation outcomes before closing tickets](29-software-release.md) |

**Outcome** · IT can install software only after Security approval. A mid-installation revocation keeps the ticket open until a final outcome is recorded.

<a name="data"></a>

## Phase 4 · Data and reporting

[Weeks 11–14](../specs/07-implementation-plan.md#data) · 12 plans · 80 hours

| Week | First task | Second task | Final task |
|---|---|---|---|
| 11 | [Generate synthetic activity](30-event-fixtures.md) | [Define the event contract](31-event-contract.md) | [Publish changes to Kafka](32-event-delivery.md) |
| 12 | [Count queued tickets with Flink](33-queue-stream.md) | [Detect repeated booking failures when slots are full](34-capacity-alerts.md) | [Display live metrics in the portal](35-queue-dashboard.md) |
| 13 | [Organize historical storage](36-historical-storage.md) | [Track department history](37-department-history.md) | [Count people without bookings](38-unbooked-report.md) |
| 14 | [Schedule batch jobs with Airflow](39-batch-recovery.md) | [Reconcile two sources with Trino](40-data-reconciliation.md) | [Run a baseline with 100,000 original events](41-baseline-volume.md) |

**Outcome** · Queue counts and numbers of people without appointments match source data even after late delivery or replay.

<a name="forecasting"></a>

## Phase 5 · First response time prediction

[Weeks 15–18](../specs/07-implementation-plan.md#forecasting) · 12 plans · 80 hours

| Week | First task | Second task | Final task |
|---|---|---|---|
| 15 | [Calculate actual response times](42-response-labels.md) | [Split data by time](43-time-split.md) | [Build a historical baseline for each team](44-historical-quantiles.md) |
| 16 | [Publish Flink queue counts to Redis through Feast](45-online-queue.md) | [Capture features just before ticket creation](46-ticket-features.md) | [Check feature consistency for at least 100 cases](47-feature-audit.md) |
| 17 | [Build a reproducible training pipeline](48-training-pipeline.md) | [Compare two LightGBM configurations with the historical baseline](49-quantile-models.md) | [Select a candidate model](50-model-selection.md) |
| 18 | [Connect FastAPI to KServe](51-prediction-service.md) | [Suppress invalid predictions](52-prediction-fallback.md) | [Monitor model quality with Evidently](53-model-monitoring.md) |

**Outcome** · Compare estimates with historical performance. Ticket submission still works with an unavailable model or stale data.

<a name="assistant"></a>

## Phase 6 · AI assistant and batch scheduling

[Weeks 19–22](../specs/07-implementation-plan.md#assistant) · 12 plans · 80 hours

| Week | First task | Second task | Final task |
|---|---|---|---|
| 19 | [Compare three retrieval methods on one document collection](54-retrieval-comparison.md) | [Compare two configurations for answer generation](55-llm-benchmark.md) | [Choose a retrieval and generation setup for the demo](56-retrieval-selection.md) |
| 20 | [Separate policy lookup from support](57-agent-routing.md) | [Limit tool calls and execution time](58-agent-limits.md) | [Test unauthorized actions](59-agent-permissions.md) |
| 21 | [Implement earliest-slot allocation](60-earliest-allocation.md) | [Allocate slots jointly with OR-Tools](61-optimized-allocation.md) | [Show proposed slots in the portal](62-allocation-portal.md) |
| 22 | [Prepare an independent question set](63-intent-dataset.md) | [Compare intent classifiers](64-intent-classification.md) | [Run end-to-end conversation tests](65-chat-regression.md) |

**Outcome** · Measure citation accuracy, block unauthorized tools and compare two scheduling methods on identical data.

<a name="operations"></a>

## Phase 7 · Infrastructure, load testing and recovery

[Weeks 23–26](../specs/07-implementation-plan.md#operations) · 12 plans · 80 hours

| Week | First task | Second task | Final task |
|---|---|---|---|
| 23 | [Package each service](66-service-packaging.md) | [Automate environment provisioning and teardown](67-infrastructure-lifecycle.md) | [Restore the selected model](68-model-restore.md) |
| 24 | [Prepare one million events](69-large-event-fixtures.md) | [Compare two data volumes](70-batch-benchmark.md) | [Test recovery from interruptions](71-pipeline-restart.md) |
| 25 | [Link alerts to logs](72-observability.md) | [Build load scenarios with Locust](73-service-load.md) | [Measure reliability and cost](74-reliability-cost.md) |
| 26 | [Automate pre-release tests](75-release-tests.md) | [Verify deployment artifacts](76-artifact-verification.md) | [Rehearse rollback under load](77-release-rollback.md) |

**Outcome** · Detect an incorrect answer during a test deployment, roll back automatically and preserve recent writes.

<a name="handover"></a>

## Phase 8 · Acceptance, evaluation and handover

[Weeks 27–30](../specs/07-implementation-plan.md#handover) · 12 plans · 80 hours

| Week | First task | Second task | Final task |
|---|---|---|---|
| 27 | [Test the authorization matrix](78-authorization-matrix.md) | [Test unusual timing and event order](79-concurrency-tests.md) | [Replay user journeys in the browser](80-browser-acceptance.md) |
| 28 | [Prioritize one high-impact problem](81-improvement-priority.md) | [Change one factor](82-controlled-improvement.md) | [Freeze the release for evaluation](83-release-freeze.md) |
| 29 | [Evaluate the Vietnamese assistant](84-final-chat-evaluation.md) | [Evaluate forecasting and scheduling](85-final-model-evaluation.md) | [Compare with the manual process](86-user-study.md) |
| 30 | [Document tested commands in the README](87-reproducible-setup.md) | [Compile the evidence index](88-evidence-index.md) | [Record the demo and rehearse the project defense](89-final-handover.md) |

**Outcome** · Reproduce results from a clean checkout, report supporting evidence and complete the ten-minute video.

<a name="completion"></a>

## Handover checklist

- [ ] **Working product.** From a clean checkout, another person can open an invitation, check a schedule, view citations, book a device, submit a ticket and track approval using fixtures.
- [ ] **Authorization and idempotency.** Complete the [14 API scenarios](../specs/06-api-specification.md#acceptance-tests) and [10 data scenarios](../specs/05-database-design.md#acceptance-tests). Resolve every unauthorized read, unconfirmed write and duplicate write.
- [ ] **Reproducible results.** Report samples, inputs, versions, calculations, results, costs and limitations. Compare the [proposed rubric](../specs/02-prd.md#scoring) with official requirements when available.
- [ ] **Recovery.** Test outages, event replay and rollback. Keep procedures in `docs/runbooks/` and important decisions in `docs/adr/`.
- [ ] **Complete handover.** Check the repository, instructions, diagrams, fixtures, test results, video and links. Identify untested items and keep them open.

Follow the [brief](../specs/01-project-brief.md) and [product requirements](../specs/02-prd.md). Automatic Jira or repository provisioning, automated software installation on devices, payroll and leave approvals are outside this release.
