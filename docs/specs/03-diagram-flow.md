# Business workflows · Enterprise AI Employee Service Platform

[Overview](01-project-brief.md) · [Requirements](02-prd.md) · [Workflows](03-diagram-flow.md) · [Architecture](04-system-architecture.md) · [Data](05-database-design.md) · [API](06-api-specification.md) · [Roadmap](07-implementation-plan.md) · [Structure](08-project-structure.md) · [Frontend](09-frontend-architecture.md) · [Backend](10-backend-architecture.md)

**Proposal v0.2.1 · December 25, 2026**

Follow An from the first invitation to device pickup and support. The final two sections cover reporting and recovery when a release returns an incorrect time.

## 1. How does An sign in and who meets An on day one?

HR updates the welcome schedule. Hà, An's line manager, greets An, introduces the team and guides the first week. After account activation, An must sign in again to use the new permissions.

```mermaid
flowchart TD
    A["HR invites An using the employee profile"] --> B["An opens the invitation and enters a one-time code"]
    B --> C{"Are invitation and code valid?"}
    C -->|No| D["Deny access and refer to HR"]
    C -->|Yes| E["Open a session limited to the invited profile"]
    E --> F["An sees the appointment, manager and tasks"]
    F --> K["Hà greets An and introduces the team"]
    K --> L["Hà guides An through the first week"]
    F --> G["HR verifies the profile and activates the account"]
    G --> H["Close invitation sessions and invalidate the old link"]
    H --> I["An signs in with a corporate account"]
    I --> J["Review the schedule, earlier tickets and personal leave"]
```

**Retest after access changes.** Open the invitation link in a different browser. Require a fresh sign-in and return no data through the old session.

## 2. One question, two sources

“What time should I arrive tomorrow?” requires An's own schedule. “How do I collect my device without email?” requires the office policy. For a single intent, run only the relevant branch.

```mermaid
flowchart TD
    A["An asks about arrival and device pickup"] --> B{"Is the session valid?"}
    B -->|No| C["Stop and request verification"]
    B -->|Yes| D["Check permissions and identify intents"]
    D --> E["Read An's schedule via API"]
    D --> F["Filter documents by access and effective dates"]
    E --> G["Return profile time or report a read failure"]
    F --> H["Find a section and recheck access"]
    H --> I["Summarize valid sources or flag missing evidence"]
    G --> J["Match each intent to its source"]
    I --> J
    J --> K{"Are access and sources still valid?"}
    K -->|Yes| L["Display answer and source links"]
    K -->|No| M["Remove revoked content and recheck session"]
```

An sees **09:00** from the latest personal schedule. If no applicable pickup guide is available, the assistant still gives the appointment time and suggests asking HR.

**Multiple intents.** “I have neither email nor a device yet” concerns both account and device. If An's intention to ask a question or submit a ticket is unclear, ask for clarification.

The first release uses rules to split intents. The experiment compares [classification methods](02-prd.md#intent-classification). Both agents share six calls in 15 seconds. On budget exhaustion, return only verified information. See [agent permissions](02-prd.md#assistant-permissions).

## 3. When is a device pickup slot booked?

IT declares inventory and handover capacity. Whether An selects a time or receives a batch proposal, the booking becomes effective only when the service issues a code.

```mermaid
flowchart TD
    A["Exclude welcome and orientation conflicts, check stock and capacity"]
    A --> B["List open slots for An"]
    A --> C["OR-Tools suggests a batch schedule"]
    B --> D{"Eligible slot for An?"}
    C --> D
    D -->|No| E["Explain and suggest another time or IT help"]
    D -->|Yes| F["Show date, time, pickup location and device type"]
    F --> G{"Does An confirm?"}
    G -->|No| H["Leave schedule unchanged"]
    G -->|Yes| I["Check access and operation key"]
    I -->|Invalid| H
    I -->|Already processed| J["Return saved result"]
    I -->|New request| K{"Still eligible with capacity available?"}
    K -->|Yes| L["Save booking, update capacity and return code"]
    K -->|No| M["Keep any previous booking"]
    M --> E
```

**Concurrent confirmations.** Check capacity and write the booking in one transaction. Release the old place only after securing the new one. On capacity rejection, preserve schedules and capacity and save the outcome with a `BOOKING_REJECTED_NO_CAPACITY` event. Key reuse emits no extra event. If An requests IT assistance, continue to flow 4.

**Cancelling a booking.** In the opening example An meets Hà from 09:00 to 09:30. Exclude 09:15–09:45 and consider 09:30–10:00. The [three-person scheduling example](02-prd.md#batch-scheduling) uses a separate fixture.

```mermaid
flowchart TD
    A["An selects cancellation"] --> B{"Correct booking code confirmed?"}
    B -->|No| C["Keep the current booking"]
    B -->|Yes| D["Check authorization and operation key"]
    D -->|Unauthorized| E["Deny"]
    D -->|Already processed| F["Return stored result"]
    D -->|New| G{"Active booking before start and handover?"}
    G -->|Yes| H["Cancel and release one place and the device"]
    G -->|No| I["Keep data unchanged and refer to IT"]
```

## 4. An submits a ticket and receives a response

An may edit the draft before submission. The assistant shows the ticket code immediately after commit. A prediction may arrive later.

```mermaid
sequenceDiagram
    actor An
    participant Web as Web portal
    participant API as Ticket service
    participant Team as HR or IT
    Web-->>An: Preview draft and receiving team
    alt An cancels
        An->>Web: Discard draft
        Web-->>An: No ticket sent
    else An confirms
        An->>Web: Submit reviewed content
        Web->>API: Content and operation key
        API->>API: Check access and content
        alt Invalid
            API-->>Web: Reject without writing
            Web-->>An: Report submission failure
        else Valid
            API->>API: Look up An's operation key
            opt New request
                API->>API: Save ticket and event
            end
            API-->>Web: Ticket code and status
            Web-->>An: Display An's ticket
            Team->>API: Reply to assigned ticket
            An->>Web: Reopen ticket
            Web->>API: Read with current permissions
            API-->>Web: Return saved response
            Web-->>An: Display reply
        end
    end
```

For new tickets the service reads fresh queue depth immediately before saving. If An disconnects after clicking submit, the portal looks up the original key. A uniqueness constraint prevents concurrent submissions creating two tickets.

### Support ticket lifecycle

```mermaid
stateDiagram-v2
    [*] --> DRAFT
    DRAFT --> [*] : Discard draft
    DRAFT --> WAITING : Confirm submission
    WAITING --> CANCELLED : Valid cancellation
    WAITING --> RESPONDED : First response
    RESPONDED --> CLOSED : Communicate outcome and close
    CANCELLED --> [*]
    CLOSED --> [*]
```

`DRAFT` exists only in the UI. `ticket_status` begins at `WAITING` on commit. Allow cancellation only while waiting, before any review submission or installation attempt. If cancellation and reply race, the first valid commit wins. Closed and cancelled tickets are terminal. For more help, open a new ticket referencing the previous code.

Record `first_response_at` once when the assignee sends the first requester-visible message. Transfers, internal notes and automated messages leave ticket status unchanged. Close software tickets only after communicating the final result under flow 4a. Rejection after installation requires completed remediation before closure.

### 4a. Who approves software installation?

An wants DBeaver on a company laptop. An needs both an active account and a device assigned by IT. If either is missing, An can ask IT by ticket. Only Information Security can approve installation.

```mermaid
flowchart TD
    A["An confirms product, version, device and purpose"] --> B["Helpdesk verifies and forwards the ticket"]
    B --> C{"Security review"}
    C -->|More information| D["An updates the same ticket"]
    D --> B
    C -->|Rejected before installation| E["Inform An of the reason and stop"]
    C -->|Approved| F["Approved, awaiting Helpdesk installation"]
    F --> G{"Approval valid and matching?"}
    G -->|No| H["Block installation and request review"]
    H --> B
    G -->|Yes| I["Helpdesk installs and verifies on the device"]
    I -->|Invalidated| M["Pause and check the state diagram below"]
    I -->|Still valid| J{"Installation successful?"}
    J -->|Yes| K["Helpdesk informs An of success"]
    J -->|No| L["Record error and communicate next steps"]
```

**Device change.** Check the new holder. Reject a device assigned to Bình. If IT has assigned it to An, retain the ticket, create a revision and return it to Security for review.

**Security decision · `approval_status`**

```mermaid
stateDiagram-v2
    [*] --> HELPDESK_REVIEW
    HELPDESK_REVIEW --> CANCELLED : Cancel while waiting
    HELPDESK_REVIEW --> SECURITY_REVIEW : Submit for review
    SECURITY_REVIEW --> NEED_MORE_INFO : Missing information
    NEED_MORE_INFO --> HELPDESK_REVIEW : Provide details
    SECURITY_REVIEW --> REJECTED : Reject
    SECURITY_REVIEW --> APPROVED : Approve
    APPROVED --> INVALIDATED : Invalidate
    INVALIDATED --> HELPDESK_REVIEW : Resubmit
    REJECTED --> [*]
    CANCELLED --> [*]
```

`INVALIDATED` covers seven-day expiry, revocation, content changes or a new device holder. Record the specific reason. Installation may start only under valid, matching approval. Retain decision history after ticket closure.

**Device outcome · `installation_status`**

```mermaid
stateDiagram-v2
    [*] --> NOT_STARTED
    NOT_STARTED --> INSTALLING : Valid approval
    INSTALLING --> INSTALLED : Verified
    INSTALLING --> FAILED : Error
    FAILED --> INSTALLING : Valid retry
    INSTALLING --> ON_HOLD : Approval invalidated
    ON_HOLD --> FAILED : Incomplete installation
    ON_HOLD --> INSTALLED : Reapproved after installation
    ON_HOLD --> REQUIRES_REMEDIATION : Installed but rejected
    REQUIRES_REMEDIATION --> RESOLVED : IT and Security resolve
    RESOLVED --> [*]
    INSTALLED --> [*]
```

- On initial approval, `approval_status = APPROVED` and `installation_status = NOT_STARTED`. If rejected before installation, keep `NOT_STARTED` and communicate the reason.
- After failure retry only under a valid matching decision, obtaining reapproval if necessary. Use a new ID and reason for every attempt.
- At the exact seven-day limit, block both start and success reporting under the old decision. Set ongoing work to `ON_HOLD`. Helpdesk records the actual state and informs Security. The portal never automatically uninstalls or reinstalls. If installation is complete, Helpdesk can confirm only after reapproval of the same details.

**If DBeaver is installed but Security refuses reapproval**, keep `approval_status = REJECTED`. The ticket stays open while `installation_status = REQUIRES_REMEDIATION`. Helpdesk follows Security's instructions, logs results and awaits Security confirmation before moving to `RESOLVED`. This means the exception has been resolved. Helpdesk communicates the rejection reason and remediation outcome to An before [closing the ticket](02-prd.md#support-tickets).

## 5. From events to reports and predictions

The online path updates queue counts. The historical path learns from answered tickets. The end-of-day path helps HR identify people who still need support.

```mermaid
flowchart TD
    A["PostgreSQL stores bookings, tickets and events"]
    A --> B["Debezium and Kafka deliver events"]
    B --> C["Flink deduplicates and handles late events"]
    C --> D["Count waiting tickets by tenant and team"]
    C --> E["Detect two capacity failures in ten minutes"]
    E --> F["Suggest IT help if still unbooked"]
    D --> G["Feast Push updates Redis"]
    A --> H["Rebuild queue counts known before each ticket"]
    H --> I["Compare P50 and P90 against historical quantiles"]
    I --> J["KServe serves the approved model"]
    G --> K["Read the queue just before ticket creation"]
    K -->|Fresh| J
    J --> L["Show P50 and P90 with a simulation label"]
    K -->|Stale or unknown| M["Show only ticket code and status"]
    J -->|Error or reversed quantiles| M
```

**Prediction for An.** Three waiting tickets before submission means an input of three. Example first response estimates are P50 of 15 minutes and P90 of 45 minutes. Hide both for unknown freshness, lag above 60 seconds, negative predictions or P90 below P50. Always save the ticket.

**After a response.** An's ticket increases the queue from three to four. Replaying creation leaves four. IT's first reply reduces it to three. A late opening event still leaves three.

**Transfers and cancellation.** In a separate run, Helpdesk transfers An's ticket to HR before any reply. Apply each change according to ticket version.

| Event | IT | HR | Total |
|---|---:|---:|---:|
| Initial | 3 | 2 | 5 |
| An submits to IT | 4 | 2 | 6 |
| Helpdesk transfers to HR | 3 | 3 | 6 |
| Transfer replay | 3 | 3 | 6 |
| An cancels while waiting | 3 | 2 | 5 |
| Late opening event | 3 | 2 | 5 |

After the first response, transfers cannot increase waiting counts. On missing versions, suspend affected metrics and reconcile against source records.

**End-of-day report**

```mermaid
flowchart TD
    A["Airflow runs Spark by date"] --> B["Iceberg stores raw data"]
    B --> C{"Complete keys and correct types?"}
    C -->|No| D["Quarantine bad batch and retain last good report"]
    D --> E["Correct source and backfill that day"]
    E --> B
    C -->|Yes| F["Deduplicate and join departments at event time"]
    F --> G["Aggregate people affected by full capacity"]
    G --> H["Trino reconciles at the same cutoff"]
    I["Active bookings in PostgreSQL"] --> H
    H --> J["Report unbooked people and data timestamp"]
```

For example, five people encountered full slots but two subsequently booked, leaving three for HR to help. If reporting lags, the portal still uses current schedules to check availability.

## 6. What if a release returns the wrong time?

Use the schedule updated to 09:00. A successful HTTP response may still report 08:30. Verify content and actual data after each action.

```mermaid
flowchart TD
    A["Test access, citations and retries"] --> B{"Tests passed and signature valid?"}
    B -->|No| C["Block release and save failing case"]
    B -->|Yes| D["Route part of test traffic to the new release"]
    D --> E{"Correct time, access and writes?"}
    E -->|Yes| F["Increase load in steps and track error rate"]
    E -->|No| G["Stop faulty release and roll back automatically"]
    G --> H["Retest current schedule and permissions"]
    H --> I{"Shows 09:00 and blocks revoked link?"}
    I -->|Yes| J["Record recovery time and affected requests"]
    I -->|No| K["Keep failing path stopped for investigation"]
```

Roll back the application and compatible components. Preserve updated appointments, revocations and valid transactions. Use redacted trace IDs to connect alerts and logs to the failing tool call.
