# API specification · Enterprise AI Employee Service Platform

[Overview](01-project-brief.md) · [Requirements](02-prd.md) · [Workflows](03-diagram-flow.md) · [Architecture](04-system-architecture.md) · [Data](05-database-design.md) · [API](06-api-specification.md) · [Roadmap](07-implementation-plan.md) · [Structure](08-project-structure.md) · [Frontend](09-frontend-architecture.md) · [Backend](10-backend-architecture.md)

**Proposal v0.2.1 · December 25, 2026**

When An selects **Confirm pickup at 09:30**, the portal sends the chosen slot to the server. The server checks welcome appointments, capacity and inventory. The portal shows the booking only after the database transaction commits. If someone else takes the last available spot, the portal explains what happened and lets An choose another time.

This specification covers requests, responses and error handling between the Next.js portal and FastAPI. The proposed paths and formats guide implementation. Examples translate user-facing messages from Vietnamese into English.

| Task | Section |
|---|---|
| Understand requests, responses and network recovery | [General conventions](#conventions) |
| Open invitations, check schedules, update profiles and activate accounts | [Sign-in and day one](#sign-in) |
| Ask questions, open sources or update guides | [Q&A and documents](#questions) |
| Pick a slot, reschedule, cancel or hand over equipment | [Device pickup](#device-pickup) |
| Submit, transfer, answer or close tickets | [HR and IT support](#support) |
| Request software, review, record outcomes or handle revocation | [Software installation](#software) |
| Schedule batches, view forecasts and reports | [Experiments and reports](#reports) |
| Verify behavior before UI integration | [Acceptance scenarios](#acceptance-tests) |

<a name="conventions"></a>

## 1. General conventions

### Reading a request

`GET /me/schedule?date=2027-01-04` means “get **my** schedule for January 4, 2027”. The full server path is `/api/v1/me/schedule?date=2027-01-04`. Subsequent examples omit `/api/v1`.

- `GET` reads, `POST` creates or performs an action, `PATCH` changes supplied fields and `DELETE` ends a session. Parameters after `?` filter results.
- Replace `{ticket_id}` in a path with the actual ticket ID. Replace strings such as `"<slot An selected>"` in JSON examples with returned server values. Users select only names, times or devices on screen.
- Exchange JSON except for file transfers and sign-in redirects. Inputs in tables are required unless marked optional. Examples may omit fields for clarity.
- `id` and fields ending in `_id` are UUID strings. Workflow `version` and content `revision` are positive integers starting at 1. Required names, reasons and content must contain at least one character after trimming. Fields beginning with `is_` accept `true` or `false`. Dates follow `2027-01-04`. Include time zones in timestamps, for example `2027-01-04T09:30:00+07:00`. The server sets record times and the UI displays office-local time.
- Lists return `items` and `next_cursor`. Default page size is 20, maximum 100. For the next page set `cursor` to the returned `next_cursor`, preserve filters and request the desired `limit`. `next_cursor: null` means no more pages. Empty lists return `items: []`. Break ties by `id`.
- Return `201` and the created data for profiles, appointments, tickets, messages and other new records. Successful reads and state changes return `200` with current data. Approval, rejection and revocation count as state changes. `204` indicates completion without content. Each operation documents exceptions.

### Example request

An cancels before pickup. The browser sends the cookie automatically. Use the version of the booking An just viewed and retain the key for retries.

```http
POST /api/v1/me/bookings/{booking_id}/cancel HTTP/1.1
Content-Type: application/json
X-CSRF-Token: <value from the current session>
Idempotency-Key: <unique key for this cancellation confirmation>

{"version": 2}
```

Success returns `200` with booking `status` set to `CANCELLED` and `version` equal to 3. If IT has already handed over the device, return `409` and preserve handover history.

### Who can call the API?

Serve the portal and API on the same origin. After sign-in set a session cookie with `HttpOnly`, `Secure` and `SameSite=Lax`. The browser sends it automatically. For browser writes verify the origin and session `X-CSRF-Token`. Sign-in uses the separate verification flow in section 2.

Derive tenant, actor, roles and scope from the session. Recheck permissions per object. Administrative fields such as `office_id` select within assigned scope only. Reject undeclared fields including self-assigned sender, approval authority or final status.

Use `Cache-Control: no-store` for private data. Log only reconciliation details such as actor, action, object, timestamp, outcome and `X-Request-ID` for troubleshooting. Exclude credentials, invitation links, leave balances, chat and raw tickets.

### Double clicks and network failures

**Example.** An submits a ticket and loses connectivity. If the server accepted it, retrying must find the same ticket. Editing the content and choosing to submit a different request starts a new operation.

1. Display final content for authorized confirmation. For each confirmed business write generate a unique UUID and send it in the `Idempotency-Key` HTTP header. Retain it until the outcome is known. Ordinary reads, sign-in, sign-out, Q&A and drafts need no key.
2. When editing a versioned object, send the last `version` in JSON. If An saw booking version 2, send `"version": 2` on cancellation. The server increments the version after a change. Steps involving two objects specify both field names.
3. Check access before looking up results by tenant, actor, action and key. Execute the same key, target, content and version once even for concurrent requests. Check for retries **before** comparing with the latest version. Return `409` on key reuse with different content.
4. For unknown results, call `POST /operations/lookup` with the original key in the header and original request details as shown below. This is read-only. Infer the operation from method and path without calling that endpoint again.

```json
{
  "method": "POST",
  "path": "/tickets"
}
```

| Lookup result | UI action |
|---|---|
| `200` with `original_status` and `resource_path` if a resource exists, or `error` for rejection | Open the current resource. For a previous capacity failure, show the saved error without automatically attempting another booking. |
| `202` for an operation known to be pending | Wait according to `Retry-After` and check again. |
| `404` when no result is visible to the caller | Retry the **exact original request and key**. Another transaction may still be committing. |
| `401` or `403` | Sign in again or stop. Never return a cached copy after loss of access. |

On direct retry, return the stored result within current permissions. Refetch the object for its latest state. If the original write encountered a stale version, reload, show changes and request confirmation with a new key. See [operation and event persistence](05-database-design.md) for concurrency.

### Errors

An tries to switch to a newly full slot. The UI reads `error.type` to select a response and displays `message` to An.

```json
{
  "error": {
    "type": "no_capacity",
    "message": "That slot just filled up. Your original booking is still in place.",
    "field": "slot_id",
    "request_id": "<X-Request-ID for this request>"
  }
}
```

| Response | Meaning and handling |
|---|---|
| `400` | Unreadable request or missing idempotency key. Check format and headers. |
| `401` | Unverified or expired session. Request sign-in. |
| `403` | Authenticated but unauthorized. Hide the action and stop submitting. |
| `404` | Missing or inaccessible object. Use the same message to prevent disclosure. |
| `409` | Conflict. Reload for `stale_version`, check the operation for `key_reused`, explain the prohibited transition for `invalid_state`, offer alternatives for `no_capacity` and flag overlapping appointments for `schedule_conflict`. |
| `422` | Invalid input, such as an end before the start. Highlight the indicated `field`. |
| `429` | Too many requests. Wait the seconds specified by `Retry-After`. |
| `500` or `503` | Server error or temporary outage. Do not report success. For writes, check the outcome before retrying. |

Every error contains `type`, `message` and `request_id`. Use `error.request_id` to trace the HTTP request. Include `field` only for identifiable input errors. Never reveal database statements, restricted titles or another user's information.

<a name="sign-in"></a>

## 2. Sign-in and day one

### Before An has corporate email

At the first milestone HR creates a profile and [sends an invitation](02-prd.md#invitations). An follows the link, selects **Send verification code** and enters the one-time code sent to the registered address.

| Operation | Input | Result |
|---|---|---|
| `POST /auth/invitations/challenge` | `token` from the invitation link, sent in the body | `202` with `challenge_id` and a prompt to check email. Send only to the registered address for a valid invitation. |
| `POST /auth/invitations/verify` | `challenge_id` and `otp` as strings to preserve leading zeros | `200` sets an invitation session cookie and returns the same information as `GET /me`. |
| `GET /auth/login` | Account holder chooses corporate sign-in | `302` redirects to corporate authentication. |
| `GET /auth/callback` | Identity provider returns the login `code` and `state` | Validate state, identity and active account link. `302` redirects to the personal page with a new session. |
| `GET /me` | Session cookie | `200` returns minimal profile, session type, office, time zone, `capabilities` and `csrf_token` for subsequent actions. |
| `DELETE /auth/session` | Current session | `204` revokes the session and clears the cookie. |

When An enters the emailed code, the UI sends `POST /auth/invitations/verify`. The verification code appears only in this request.

```json
{
"challenge_id": "<value returned when requesting the code>",
  "otp": "<code entered by An>"
}
```

The [local implementation](../reports/invitation-login.md) also returns `start_date` and `today` in the office time zone. Each appointment carries its own nullable `manager` name when a day includes several meetings.

After verification, An sees a name and office. Retain `csrf_token` for subsequent operations without displaying it.

```json
{
  "display_name": "An",
  "session_type": "invitation",
  "capabilities": ["view_own_schedule", "view_own_tasks"],
  "office": {
    "id": "<An's office>",
    "name": "Hanoi",
    "timezone": "Asia/Ho_Chi_Minh"
  },
  "csrf_token": "<value bound to the current session>"
}
```

`capabilities` lists permissions for [navigation](09-frontend-architecture.md). The example permits An to view personal appointments and tasks. Return only capabilities appropriate to session, roles, scope and enabled features. If missing, hide restricted entries and refresh the session. Check every object on every call, even if the browser retains an old menu.

For an active account session, the API also returns `issue_invitations` when a current HR Operations grant exists. Issuance rechecks the target office against that grant. A capability alone never authorizes a write. See the [UI-05 matrix](../reports/ui-05-role-based-navigation.md).

An active line manager receives `view_reports` and `manager_offices` from `GET /me`. A local fixture link sends a single-use `token` to `POST /auth/local-manager` or `POST /auth/local-hr` at the configured portal origin. The matching active account grant is required. Success sets the session cookie and returns `204`. Expired, consumed or mismatched links return `401`. Request a new local link. These exchanges are available only in the local environment.

After corporate sign-in, `session_type` is `account`. Use corporate single sign-on, optionally with a mock identity provider for the project. Match accounts by verified issuer and subject, never by display name.

Expired or revoked invitations get a similar challenge response with an unusable temporary identifier. Incorrect, expired, consumed or revoked codes return `401` and guidance to request a new invitation from HR. Check expiry and mark consumption in one transaction. Limit both delivery attempts and incorrect submissions.

### An opens the schedule and task list

`GET /me/schedule?date=2027-01-04` returns the day's appointments in An's office time zone. Omitting `date` selects today. The example precedes device booking.

```json
{
  "date": "2027-01-04",
  "timezone": "Asia/Ho_Chi_Minh",
  "manager": { "display_name": "Hà" },
  "appointments": [
    {
      "id": "<appointment with manager>",
      "kind": "WELCOME",
      "starts_at": "2027-01-04T09:00:00+07:00",
      "ends_at": "2027-01-04T09:30:00+07:00",
      "location": "First-floor reception",
      "version": 2
    }
  ],
  "bookings": [],
  "as_of_at": "2027-01-03T20:00:00+07:00"
}
```

`as_of_at` is the data verification time. If nobody is assigned to greet An, `manager` is `null`. Return `503` on schedule failure. Use an empty list only after verifying there are no appointments.

| Viewer or editor | API | Data and limits |
|---|---|---|
| An | `GET /me/tasks` | Each task has `id, label, responsible_role, due_at, completed_at`. Due and completion dates may be null. |
| Activated An | `GET /me/leave-balance` | Return `period_start_date, remaining_days, as_of_at` for the current period. For 4.5 remaining days, `remaining_days` is `4.5`. Invitation sessions receive `403`. Never substitute zero for missing data. |
| Line manager | `GET /manager/onboarding?date=2027-01-04` | Return direct reports, welcome schedules and tasks. |
| Line manager or HR | `GET /employees/{employee_id}/onboarding` | Return onboarding schedule, manager and tasks. Check the active relationship on every read. Exclude leave balances and private tickets. |
| Current line manager | `POST /tasks/{task_id}/complete` | Send `{}`. Return the completed task with `completed_at` and `can_complete: false`. Only IT handover can complete device pickup. |

### Manager access during transfers

`GET /manager/onboarding` returns `items` and `next_cursor` in employee ID order. Use `limit` from 1 to 100 (default 20) and the returned UUID as `cursor`. The optional `date` filters appointment starts in the employee's office time zone. Omitting it returns all active appointments. Neither the checklist nor the reporting relationship depends on this filter.

Each item and the individual onboarding response contain only `id, employee_no, display_name, start_date, office, timezone, manager, appointments, tasks`. Only current direct reports in the manager's offices with status `PRE_HIRE` or `ONBOARDING` appear. HR with office access may read an individual record. Appointment entries include `id, kind, starts_at, ends_at, location`. Tasks include `id, label, responsible_role, due_at, completed_at, can_complete`.

For completion and transfer, send the session cookie, `X-CSRF-Token` and a UUID `Idempotency-Key` from the portal origin. Use the original key and body on a retry. Completion requires a pending `LINE_MANAGER` task with code `GREET`, `INTRODUCE_TEAM` or `FIRST_WEEK`. An ineligible owner or task returns `403`. After a transfer takes effect, an out-of-scope detail or completion request returns `404`. Discard the record and refresh the list. A second completion with a new key returns `409`.

### HR prepares profiles and activates accounts

HR prepares schedules and sends invitations at milestone 1. Employee account activation starts at milestone 2. Seed tenant, office, department, team and staff directories from fixtures. `GET /hr/directory` lists `id, name` options within HR's scope for forms.

| HR API | Input | Result |
|---|---|---|
| `GET /hr/employees` | Optional filters `office_id, start_date` | An `employees` list of profiles in scope with version, office, invitation status, appointment count and latest assignment including `manager_id, department_id, valid_from_at`. |
| `GET /hr/employees/{employee_id}` | None | Profile in scope with its latest assignment (possibly scheduled), latest invitation and active appointments. |
| `POST /hr/employees` | `employee_no, display_name, office_id, department_id, manager_id, start_date` | Create profile and initial assignment. Reject self-management and cross-tenant managers. |
| `POST /hr/employees/{employee_id}/invitations` | `recipient, expires_at` | Create an invitation and revoke the old one. Return `id, expires_at` without secrets. |
| `POST /hr/invitations/{invitation_id}/revoke` | `{}` | Return `revoked_at`. Block verification and sessions derived from this invitation. |
| `POST /hr/employees/{employee_id}/appointments` | `kind` of `WELCOME` for greeting or `ORIENTATION` for orientation, plus `office_id, starts_at, ends_at, location` | Return the appointment. |
| `PATCH /hr/appointments/{appointment_id}` | `version` and updated time or location | Return updated appointment. For conflicts with a confirmed pickup return `409` to coordinate changes. |
| `POST /hr/employees/{employee_id}/tasks` | `task_code, label, responsible_role` and optional `due_at` | Create a task without duplicating a type for the same person. |
| `POST /hr/employees/{employee_id}/assignments` | Profile `version` and `department_id, manager_id, valid_from_at` | Return `201` with assignment `id, employee_id, manager_id, department_id, valid_from_at` and the new profile `version`. The previous assignment ends at the same instant. |
| `POST /hr/employees/{employee_id}/activate` | Profile `version` and verified identity `issuer, subject` | Return `activated_at` and the new profile version. Reject links already belonging to others. |

For transfers use `"now"` for immediate effect or a future timestamp with an offset such as `2027-01-04T09:00:00+07:00`. The change must follow the latest assignment start. Use a different eligible manager from the employee's office and a department in the same company. On `409` reload the profile and confirm the revised time, manager or version. See the [local Swagger UI walkthrough](../reports/manager-tasks.md#swagger-ui).

On [activation](02-prd.md#account-activation), grant employee permissions and revoke invitations and related sessions atomically. An must sign in again. Existing appointments and tickets stay with the original profile.

<a name="questions"></a>

## 3. Ask the assistant and open documents

### One question with two sources

An calls `POST /chat/turns` from an invitation or employee session. `message` must contain a nonempty question. Optionally include `previous_turn_id` from the current session for a follow-up.

```json
{
  "message": "What time should I arrive tomorrow and where do I collect my laptop?"
}
```

On the evening of January 3, 2027 in Hanoi, “tomorrow” means January 4, 2027. The following `200` response illustrates two verified sources.

```json
{
  "turn_id": "<new turn>",
  "partial": false,
  "parts": [
    {
      "text": "Hà will meet you at 09:00 at the first-floor reception desk.",
      "source": {
        "label": "Your schedule for January 4, 2027",
        "path": "/me/schedule?date=2027-01-04"
      }
    },
    {
      "text": "Once you have a pickup appointment, show your booking code at the second-floor IT desk.",
      "source": {
        "label": "Pickup guide, revision 2, section 1",
        "path": "/document-sections/<pickup section>?date=2027-01-04"
      }
    }
  ]
}
```

| Scenario | Response |
|---|---|
| HR just changed the time | Read the schedule again and use the new time. Never use values from chat history. |
| Only scheduling is unavailable | Return `200` and `partial: true`. The schedule part says “I couldn't verify your appointment time” with `source: null`. Still provide sourced instructions. |
| No valid document, pending revision or conflicting revisions | Keep verified appointment information. Explain uncertainty and offer a ticket draft. |
| Invitee asks about remaining leave and how to apply | Block the balance read. Return only permitted instructions. Never reveal restricted sources. |
| Ambiguous question | Ask for details. Never select a team or perform actions on An's behalf. |
| Technical failure leaves no usable sources | Return `503`. Allow direct schedule access and support forms if those services work. |

Use rules or [question classification](02-prd.md#intent-classification) per turn. Both agents share **six tool calls in 15 seconds** from the first call, including retries. Block call seven and discard late results. Recheck permissions per tool. The assistant may only read or draft within [specified permissions](02-prd.md#assistant-permissions).

### HR manages guides and An opens sources

| API | Caller and input | Result |
|---|---|---|
| `GET /hr/documents` | HR uses optional `search, office_id, audience_code, status, cursor, limit` | Scoped revision list with administrative version and latest job status. |
| `POST /hr/documents/import` | HR sends JSON `items` in batches of 1–100 rows | One-based results with `created`, `unchanged`, `conflicting` or `invalid` per row. |
| `POST /hr/documents/uploads` | HR sends multipart `files` and an ordered JSON array string in `metadata` | Individual results with the same row numbering as the JSON import. |
| `GET /hr/document-versions/{version_id}/file` | HR with access to the entire history | Verified attachment including private drafts and revoked originals. |
| `GET /document-versions/{version_id}/file` | Signed-in reader with optional `date` | Verified attachment restricted by tenant, office, audience, date and current approval. |
| `GET /hr/document-versions/{version_id}` | HR inspects a revision | Private evidence, Markdown and FAQ preview, including history. |
| `PATCH /hr/document-versions/{version_id}` | HR sends `document_version`, dates and all audience pairs | Replace draft scope and advance the administrative version. |
| `POST /hr/documents` | HR sends `code, title` | Document record with `id, title, version`. |
| `POST /hr/documents/{document_id}/versions` | HR uploads a file and applicability metadata as below | Create a draft. Return revision fields `id, revision, status` and the new administrative `document_version`. |
| `GET /hr/documents/{document_id}/versions` | HR reviews all revisions of one document | Return each revision, date range, audience, status and current `document_version`. |
| `POST /hr/document-versions/{version_id}/approve` | Authorized HR reviewer sends `document_version` and optional `replace_version_id` | Approve this revision and immediately withdraw the selected older approval, if supplied. Return approval time and the updated administrative version. |
| `POST /hr/document-versions/{version_id}/revoke` | HR sends `document_version` | Stop serving content immediately. Return revocation time and the updated administrative version. |
| `GET /documents?date=2027-01-04` | Signed-in user, optional `date` defaults to today | List only readable revisions with title, revision and sections containing `id, heading`. |
| `GET /document-versions/{version_id}` | Signed-in user, optional `date` | Authorized original Markdown as text. |
| `GET /document-faqs` | Signed-in user, optional `date, cursor, limit` | Only answers with readable supporting revisions. |
| `GET /document-faqs/{faq_id}` | Signed-in user, optional `date` | Answer with policy code, revision, version ID and clause. |
| `GET /document-sections/{section_id}?date=2027-01-04` | An opens a citation using the question date | Return `title, revision, heading, text, source_locator` after rechecking access and validity. |

HR needs the `manage_documents` capability and a current HR Operations grant covering every office across the document history and proposed scope. Only the creator can open an empty record. Use the session cookie, configured origin, CSRF token and UUID idempotency key for writes. Send Content-Length. Use the following limits.

| Request | Maximum including framing | Content |
|---|---|---|
| JSON import | 4 MiB | 1–100 Markdown rows, each up to 512 KiB UTF-8 |
| Single revision | 10 MiB + 64 KiB | One Markdown, PDF or DOCX file |
| Multipart batch | 21 MiB | 1–100 files, at most 20 MiB of files combined |
| Other document writes | 576 KiB | JSON |

Multipart Markdown has the same 512 KiB limit. PDF and DOCX allow 10 MiB each. For a mixed batch, repeat the `files` part and send a single `metadata` string containing a JSON array in file order. Each item uses the single revision fields below plus `code` and `title`. Omit `document_version` for new codes. Correct `invalid_file`, `encrypted_file`, `unsafe_file` or `file_too_large` rows individually. Invalid framing, count or total size returns 422. The portal proxy rejects oversized requests with 413.

HR views include `filename`, `byte_count`, `media_type` and `extraction_status`. Treat Markdown as untrusted text. Its extraction status is `NOT_REQUIRED`. PDF and DOCX have null preview text and remain `UPLOADED` drafts. Approval returns 409 until extraction and review are implemented. Downloads use attachment disposition, no-store and nosniff. Revoked, superseded or out-of-scope reader links return 404. New originals use [private SeaweedFS storage](../adr/0007-seaweedfs-originals.md). The API returns no storage key. Scanner or storage failures roll back the entire import. Retry a 503 with the original request and idempotency key. A missing or damaged original also returns 503 on an authorized read. The [verification report](../reports/seaweedfs-originals.md) covers Swagger and local testing.

Upload as `multipart/form-data` with a `file` part and a JSON `metadata` part. For example, HR wants both Hanoi invitees and employees to see revision 2 from early January.

```json
{
  "document_version": 1,
  "revision": 2,
  "valid_from_date": "2027-01-01",
  "valid_to_date": null,
  "audiences": [
    { "office_id": "<Hanoi office>", "audience_code": "INVITEE" },
    { "office_id": "<Hanoi office>", "audience_code": "EMPLOYEE" }
  ]
}
```

`revision` is the number printed on the guide. `document_version` detects concurrent edits to its administrative record. Include the start date and exclude the end date. `null` means no end date. Reimporting an identical revision and metadata returns the existing revision with `200`. Conflicting content under the same number returns `409`.

For bulk imports each item supplies the same metadata, plus `code, title, filename, markdown` and optional private `evidence` and `faqs`. Omit `document_version` when creating a new code. A new revision of an existing document needs the current administrative version. Each FAQ contains a clause ID such as `C1`, a question and the exact answer under the corresponding level-two Vietnamese clause heading. Retry a corrected subset with a fresh key. Replaying an identical successful batch with the same key returns its original results after checking current scope.

After [document revocation](02-prd.md#document-management), block access even for questions about past dates. Check before retrieval, before model input, before delivery and when opening the citation. On lost access return `404` without the original file or storage path.

<a name="device-pickup"></a>

## 4. Booking and receiving equipment

From milestone 2, IT opens slots and recipients can book, reschedule or cancel through the portal.

### An selects an available time

Verified invitees and activated employees can [book for themselves](02-prd.md#device-booking). First `GET /me/batches` returns An's batches with `id, office_id, device_type, start_date, end_date` and availability windows. An selects a batch and calls `GET /me/batches/{batch_id}/slots?date=2027-01-04`.

```json
{
  "items": [
    {
      "id": "<slot An selected>",
      "starts_at": "2027-01-04T09:30:00+07:00",
      "ends_at": "2027-01-04T10:00:00+07:00",
      "location": "Second-floor IT desk",
      "device_type": "laptop",
      "version": 1
    }
  ],
  "next_cursor": null
}
```

Sort chronologically. Exclude unavailable times, other offices, unsuitable or insufficient inventory, full slots and mandatory conflicts. A welcome ending at 09:30 allows pickup from 09:30. **Viewing reserves nothing.** **Discard selection** only closes the dialog.

On **Confirm**, send `POST /me/bookings` with `Idempotency-Key`. `slot_version` is the slot version An just viewed.

```json
{
  "batch_id": "<An's batch>",
  "slot_id": "<slot An selected>",
  "slot_version": 1
}
```

Recheck under transaction locks. Once both the place and device are reserved, return `201`.

```json
{
  "id": "<An's pickup booking>",
  "code": "<booking code to show IT>",
  "status": "CONFIRMED",
  "version": 1,
  "starts_at": "2027-01-04T09:30:00+07:00",
  "ends_at": "2027-01-04T10:00:00+07:00",
  "location": "Second-floor IT desk",
  "device_type": "laptop"
}
```

### Rescheduling, cancellation and handover

| API | Caller and input | Conditions and result |
|---|---|---|
| `GET /me/bookings/{booking_id}` | Booking holder | Return booking, code and current version. |
| `PATCH /me/bookings/{booking_id}` | Holder sends `version, slot_id, slot_version` for the new selection. `version` refers to the original booking. | Preserve the code. Check the new slot excluding the booking being changed. Preserve the original device and time on failure. |
| `POST /me/bookings/{booking_id}/cancel` | Holder reconfirms and sends `version` | Cancel only before start and handover. Return `CANCELLED` and `cancelled_at`. Release exactly one place and device. |
| `GET /it/bookings?date=2027-01-04` | IT staff assigned to the office | Return time, recipient, code, reserved device and booking and device versions for verification. |
| `POST /it/bookings/{booking_id}/handover` | IT sends `version, device_id, device_version` after verification | Verify device, recipient and active booking. Return `HANDED_OVER`, `handed_over_at` and `device_assignment_id`. Complete the pickup task atomically. |
| `GET /me/devices` | An views assigned devices | Each entry contains `device_assignment_id, asset_tag, device_type, assigned_at`. Exclude devices only reserved. |
| `POST /it/device-assignments/{assignment_id}/return` | IT confirms return and sends `device_version` | Return `returned_at` and new device version. End the assignment and invalidate dependent approvals. |

For bookings and changes, check batch, availability and validity period. Allow changes only before the original appointment begins and before handover. Include `booking_id` in the availability query for rescheduling and authorize that booking. Allow one active booking per person per batch.

**Two people claim the last place.** One receives `201` and the other `409 no_capacity`. Save the capacity failure and event [in one transaction](04-system-architecture.md). Key reuse adds no failure. Schedule conflicts, permission errors and changed slot details do not count. Refresh options or offer An an IT ticket draft.

### IT prepares a pickup batch

`GET /it/batches` lists assigned batches and `GET /it/slots?date=2027-01-04` returns slots with capacities. IT can filter by `office_id`. Each row has `id` and slots also have `version`. To add members, `GET /it/batches/{batch_id}/candidates` returns only `employee_id, display_name` of people needing equipment at that office.

| IT API | Input | Result |
|---|---|---|
| `POST /it/batches` | `code, office_id, start_date, end_date` | Create batch and return `id` and effective dates. |
| `POST /it/batches/{batch_id}/members` | `employee_id, device_type, availability_windows`. Each interval has `starts_at, ends_at` | Add an eligible member from the correct office and return availability. |
| `POST /it/slots` | `office_id, starts_at, ends_at, capacity` | Open a slot with positive integer capacity. Slots at one office cannot overlap. |
| `PATCH /it/slots/{slot_id}` | `version, capacity` | Reject reductions below the number confirmed or handed over. |
| `GET /it/devices` | Filter by `office_id` and optionally `device_type` | Return `id, asset_tag, device_type, service_status, version` and reservation or handover status to responsible IT staff. |
| `POST /it/devices` | `office_id, asset_tag, device_type, service_status` | Add inventory. Only ready, unreserved and unassigned devices are bookable. |
| `PATCH /it/devices/{device_id}` | `version, service_status` | Update service, maintenance or retirement status. Resolve reservations and assignments before removing affected devices from availability. |

Proposed states are `READY` for available, `MAINTENANCE` for maintenance and `RETIRED` for retired devices. Use the office configuration for the pilot pickup location. Exclude reserved devices from all other slots even when places remain.

<a name="support"></a>

## 5. Submitting and handling support tickets

### From question to submitted ticket

An has not received a corporate email account. Suggest IT Helpdesk. Recommend HR for paperwork or leave. Ask for clarification if needed. An may change the receiving team and content before submission.

1. `GET /me/service-groups` returns contactable groups at An's office. Each includes `id, name, team_type` and a list of accepted `categories`.
2. `POST /ticket-drafts` takes `message` and optional `group_id`. Return `200` with drafted `group_id, category, subject, body` or a clarifying `question`. Drafts have no ticket number and never enter queues. Discarding clears only the UI.
3. An confirms the final content and the UI sends `POST /tickets`. If the assistant fails, An can complete the form directly. Milestone 1 allows draft previews only.

```json
{
  "group_id": "<IT team at An's office>",
  "category": "account",
  "subject": "Corporate email not received",
  "body": "I started work this morning. Could IT check my email account?"
}
```

All four fields are required. `category` must be accepted by the receiving team. Never automatically attach chat history. Include `parent_ticket_id` for follow-up on one's own closed or cancelled ticket. For installation see [additional fields](#software).

Return `201` after commit. The server determines requester and opening time.

```json
{
  "id": "<An's ticket>",
  "code": "<ticket number displayed to An>",
  "ticket_status": "WAITING",
  "current_group_id": "<IT team at An's office>",
  "opened_at": "2027-01-04T09:10:00+07:00",
  "first_response_at": null,
  "version": 1,
  "prediction": null
}
```

### Who can read what?

| API | Scope and result |
|---|---|
| `GET /me/tickets` | Personal tickets, newest first. Optional `ticket_status` filter. |
| `GET /support/tickets` | HR or IT members of the handling team. Optional `group_id, ticket_status` filters. List oldest waiting tickets first. |
| `GET /tickets/{ticket_id}` | Requester or current team. Return creation data plus subject, category, assignee, previous ticket reference, software results and predictions where authorized. |
| `GET /tickets/{ticket_id}/messages` | In sending order, including `id, message_type, body, sent_at`. Requesters see public content only. Return internal notes only to the responsible team. |

Managers gain no access to private tickets through reporting relationships. On transfer clear the old assignee. The previous team loses access even with the page open. Links to earlier tickets require independent checks.

### Replies, transfers and resolution

Each operation below requires the ticket `version` and an idempotency key. Return the resulting ticket status and version. For new messages also return `message_id, sent_at`.

| API | Actor and extra fields | Effect |
|---|---|---|
| `POST /tickets/{ticket_id}/claim` | A receiving team member claims the ticket | Assign the caller only if unassigned. Prevent simultaneous claims. |
| `POST /tickets/{ticket_id}/messages` | Requester sends `body` | Add public information to an open ticket. This does not count as a team response. |
| `POST /tickets/{ticket_id}/replies` | Assignee sends `body` | The first public reply moves `WAITING` to `RESPONDED` and sets `first_response_at` to send time. Later replies preserve it. |
| `POST /tickets/{ticket_id}/notes` | Assigned team sends `body` | Add a private note without changing queue counts. |
| `POST /tickets/{ticket_id}/transfer` | Assigned team sends target `group_id` | Change the current team, preserving opening time and original team. Block transfers to teams unable to handle software requests. |
| `POST /tickets/{ticket_id}/cancel` | Requester only | Allow only while waiting, before any Security review or installation. Return `CANCELLED`. Also cancel any associated software request still awaiting IT. |
| `POST /tickets/{ticket_id}/close` | Assignee adds `final_message_id` for installation tickets | Only from `RESPONDED`. Check resolution requirements. Return `CLOSED` and `closed_at`. |

For example, IT has claimed the ticket and sees version 2. IT calls `POST /tickets/{ticket_id}/replies`.

```json
{
  "version": 2,
  "body": "IT has received your ticket and is checking your email account."
}
```

Result when the first public reply is recorded at 09:12.

```json
{
  "message_id": "<IT reply>",
  "sent_at": "2027-01-04T09:12:00+07:00",
  "ticket_status": "RESPONDED",
  "first_response_at": "2027-01-04T09:12:00+07:00",
  "version": 3
}
```

An waited **two minutes**, regardless of when the reply was opened. Automatic messages, private notes, transfers and Security decisions never set this timestamp. Adding only a message leaves the version unchanged when status, team and assignment stay the same.

If An [cancels while IT replies](02-prd.md#support-tickets), commit only the first valid operation. The other receives `409` and must reload. Closed or cancelled tickets are read-only. For further help create a new ticket referencing the old one.

<a name="software"></a>

## 6. Request software on a corporate device

**An wants DBeaver.** An confirms the exact device and software version. IT Helpdesk verifies the request. Information Security decides whether to authorize installation. IT performs the work on the device and records results in the portal.

### An submits a request

Require an activated employee account. An selects a record from `GET /me/devices`. Check that it is active and belongs to An. There are two starting points.

| Case | Submission |
|---|---|
| No existing ticket | Call `POST /tickets` with an IT group, category `software_installation` and the `software` object below. Create both records atomically. Leave no partial ticket on failure. |
| An ordinary IT ticket is still open | Send `POST /tickets/{ticket_id}/software-request` with ticket `version` and `software`. Require requester confirmation. Preserve the ticket code and first response time. HR must transfer the ticket to IT first if necessary. |

```json
{
  "group_id": "<IT team at An's office>",
  "category": "software_installation",
  "subject": "DBeaver installation request",
  "body": "Please help me install DBeaver on my assigned laptop.",
  "software": {
    "device_assignment_id": "<An's current laptop assignment>",
    "software_name": "DBeaver",
    "software_version": "24.3.0",
    "purpose": "Query the team's test database."
  }
}
```

All four `software` fields are required. Allow at most one software request per ticket. Return `403` before activation and `404` for a device outside An's scope. Before handover allow ordinary IT questions. Initialize with `version: 1` and `revision: 1`. IT is reviewing (`HELPDESK_REVIEW`) and installation has not started (`NOT_STARTED`).

### Track the request

`GET /tickets/{ticket_id}/software-request` returns confirmed details, state and next step for the requester or assigned IT staff. Security lists assigned reviews through `GET /security/reviews` and opens `GET /security/reviews/{request_id}`. Return only review details, excluding full conversations and private tickets.

This example uses a different ticket from the email question in section 5. IT has replied and Security has just approved.

```json
{
  "ticket_id": "<DBeaver ticket>",
  "ticket_status": "RESPONDED",
  "first_response_at": "2027-01-04T09:12:00+07:00",
  "request_id": "<DBeaver installation request>",
  "version": 3,
  "revision": 1,
  "approval_status": "APPROVED",
  "installation_status": "NOT_STARTED",
  "approval_id": "<current approval>",
  "expires_at": "2027-01-11T09:20:00+07:00",
  "next_step": "IT checks the device and starts installation."
}
```

An sees **Approved, awaiting installation**. `ticket_status` tracks replies, `approval_status` tracks Security's decision and `installation_status` reflects actual device state. These change independently as shown in the [workflow diagram](03-diagram-flow.md).

### How do IT and Security coordinate?

IT lists eligible reviewers through `GET /software-requests/{request_id}/reviewers`. Each row contains `id, display_name`. Exclude requester and installer. Send the **software request** `version`, **confirmed content** `revision` and an idempotency key with each write. Validate that the ticket is open and return status, updated version and any new decision or attempt ID. Both IT and Security can retrieve the active `attempt_id` after reloading.

- `revision` increases only when An confirms new details. Changes to device, software version or purpose require reapproval.
- `version` changes with each workflow step. If two people view version 2, only the first valid update succeeds. Return `409` to the other and require a reload.

| Operation | Actor and additional data | Result |
|---|---|---|
| `POST /software-requests/{request_id}/submit-review` | IT assignee checks completeness and selects an in-scope Security `reviewer_id` | Move from `HELPDESK_REVIEW` to `SECURITY_REVIEW`. Routing for approval does not send a reply on behalf of IT. |
| `POST /software-requests/{request_id}/request-information` | Assigned Security reviewer sends a question in `reason` | Set `NEED_MORE_INFO`. Show An what to supply. |
| `POST /software-requests/{request_id}/revisions` | An sends the complete updated `software` object | On clarification or pre-installation changes, save a new revision, preserve history and return to `HELPDESK_REVIEW`. Invalidate any prior approval. Block edits during installation, holds or unresolved exceptions. |
| `POST /software-requests/{request_id}/approve` | Assigned Security reviewer confirms the exact revision with optional `reason` | Return `APPROVED` and `approval_id, decided_at, expires_at`. Leave installation pending. |
| `POST /software-requests/{request_id}/reject` | Assigned Security reviewer sends `reason` and, if already installed, `action_required` | Return `REJECTED`. Open remediation for installed software. Editing cannot reopen a rejected decision. |
| `POST /software-requests/{request_id}/revoke` | Authorized Security user sends `approval_id, reason` | Invalidate the active decision and set `INVALIDATED`. Also set `ON_HOLD` during installation. |
| `POST /software-requests/{request_id}/resubmit` | IT resubmits identical details after invalidation with `reason` | Return to `HELPDESK_REVIEW` before submitting to Security. Record observed state first if on hold. |
| `POST /software-requests/{request_id}/attempts` | Assigned IT user sends `approval_id` and, from attempt two onward, `retry_reason` | Create an attempt. Return `201` with `attempt_id, attempt_no, started_at` and `INSTALLING`. Allow only one active or paused attempt. |
| `POST /software-requests/{request_id}/attempts/{attempt_id}/finish` | Installer sends `result` equal to `INSTALLED` or `FAILED` and describes reality in `observed_state`. Success requires a valid `approval_id` | Return verified state and end time. After failure IT posts next steps on the ticket. |

### Example of Security approval and IT installation start

IT has submitted the request for review at workflow version 2. Security opens the assigned request, checks the device and selects **Approve**. The UI calls `POST /software-requests/{request_id}/approve`. Take `{request_id}` from the software request in the review queue.

```json
{
  "version": 2,
  "revision": 1,
  "reason": "Verified the DBeaver version and intended use on the assigned device."
}
```

Return `200`. The server calculates expiration from approval time.

```json
{
  "version": 3,
  "revision": 1,
  "approval_status": "APPROVED",
  "installation_status": "NOT_STARTED",
  "approval_id": "<current approval>",
  "decided_at": "2027-01-04T09:20:00+07:00",
  "expires_at": "2027-01-11T09:20:00+07:00"
}
```

IT reloads the request, checks the device and chooses **Start installation**. The UI calls `POST /software-requests/{request_id}/attempts` with the following payload.

```json
{
  "version": 3,
  "revision": 1,
  "approval_id": "<current approval>"
}
```

Return the attempt details so IT references the correct attempt at completion.

```json
{
  "version": 4,
  "revision": 1,
  "attempt_id": "<new installation attempt>",
  "attempt_no": 1,
  "started_at": "2027-01-04T09:25:00+07:00",
  "installation_status": "INSTALLING"
}
```

**Mandatory checks.** The reviewer must differ from requester and installer even with multiple roles. At start, retry and successful completion verify actor, device assignment, content and active decision. Returning and reissuing the same device creates a new assignment.

Approval at 09:20 on January 4 expires **exactly at 09:20 on January 11**, after 168 hours. Enforce expiry even before the background job runs. After failure, reuse a still-valid decision only for identical content. A fresh attempt requires a new key and reason. Replaying the previous key retrieves only the old attempt.

### When Security revokes approval during installation

Set the attempt to `ON_HOLD` if approval expires or is revoked during installation. If IT reports success with the old decision, return `409`, persist the hold and ask IT to inspect the device. Never execute install or removal commands automatically.

| Step on the same request | Outcome and next step |
|---|---|
| IT calls `POST /software-requests/{request_id}/attempts/{attempt_id}/inspect` with `observed_state` and `is_installed` | If incomplete, record `FAILED`. If installed, keep `ON_HOLD`, capture observations and resubmit the exact details via `/resubmit` and `/submit-review`. |
| Security reapproves | IT calls `/attempts/{attempt_id}/finish` for the paused attempt with the new decision. Save both starting and ending approvals. Only now record `INSTALLED`. |
| Security rejects reapproval | Retain `REJECTED`, set `REQUIRES_REMEDIATION` and record the required corrective action. Keep the ticket open. |
| IT calls `POST /software-requests/{request_id}/attempts/{attempt_id}/remediation-result` with `actual_result` | Record operator, time and actual result on the correct device. Await Security confirmation. |
| Security calls `POST /software-requests/{request_id}/attempts/{attempt_id}/verify-remediation` after verification | Set `RESOLVED` only after IT records the outcome. Preserve rejection. |

**Closure.** IT posts a final public reply via `/replies` and passes that reply's `message_id` as `final_message_id` to `/close` on the ticket. Verify ticket ownership of the message, requester visibility and communication of the outcome. Require one of the following three conditions.

- Installation completed under valid authorization.
- Security rejected and IT verified the software is absent. If installation never started, IT also sends `confirmed_not_installed: true` at closure. Record confirmation in operation history.
- Security confirmed remediation. The final notice includes both the rejection reason and remediation outcome.

Otherwise return `409` and keep the ticket open. See the [full DBeaver example](05-database-design.md) and [approval rules](02-prd.md#software-installation).

<a name="reports"></a>

## 7. Batch scheduling, predictions and reports

These features belong to the experimental milestone. An can still book, submit and read tickets when they are disabled.

### IT compares two scheduling methods

| API | Input and result |
|---|---|
| `POST /it/batches/{batch_id}/allocation-runs` | IT sends `{"method":"earliest"}` for earliest-slot assignment or `{"method":"or_tools"}` for batch optimization. Return `201` with `run_id, input_ref, solver_status, elapsed_ms` and the scheduled count. |
| `GET /it/allocation-runs/{run_id}` | IT sees each person's proposed time, waiting minutes or reason for no slot, plus totals scheduled and waiting. |
| `GET /me/batches/{batch_id}/suggestion` | Return the caller's latest valid proposal with `slot_id, slot_version, starts_at, ends_at`, or `slot_id: null` with `reason` if unassigned. |

Supply the first run's `input_ref` for the second method to reuse inputs. Maximize assignments, then minimize waiting minutes and finally changes to prior proposals. On timeout return only validated solutions and disclose that optimality remains unproven. With full capacity the [independent three-person fixture](02-prd.md#batch-scheduling) yields 2/3 and 3/3.

Suggestions reserve neither places nor devices. An must confirm through `POST /me/bookings`. Apply the same full-slot rules as manual selection.

### How long will An wait for IT?

Capture the team's queue depth **immediately before ticket creation** when available. If three tickets are waiting, An's submission increases the queue to four but uses three for prediction. Call the model only after committing the ticket. Return `201` without waiting for inference.

The UI reloads `GET /tickets/{ticket_id}`. The following example shows a [first response prediction](02-prd.md#wait-time-prediction) with test data.

```json
{
  "ticket_status": "WAITING",
  "prediction": {
    "p50_minutes": 15,
    "p90_minutes": 45,
    "predicted_at": "2027-01-04T09:10:02+07:00",
    "simulated": true
  }
}
```

**Display example.** “Simulation · About 50% of similar tickets receive a reply within 15 minutes and 90% within 45 minutes of submission.” This estimates the first response. Transfers never reset the clock or change the prediction team.

Return `prediction: null` for pending results, tickets no longer waiting, model failures, missing data, unknown freshness or results violating `0 ≤ P50 ≤ P90`. Show simulations only in test environments. Measure lag from the completeness cutoff to the read immediately before opening. **Exactly 60 seconds qualifies. At 61 seconds hide the estimate.** Never substitute current counts for historical data.

### How HR and IT identify people needing help

Filter by tenant and authorized scope before calculating [metrics](02-prd.md#reports). Allow only offices and teams in scope. Never include ticket text in aggregates.

| API | Question | Key data |
|---|---|---|
| `GET /reports/queues?office_id={office_id}` | How many tickets await a reply per team? | `group_id, waiting_count, complete_through_at, is_complete`. Optional `group_id` filter. |
| `GET /reports/batches/{batch_id}/unbooked?date=2027-01-04` | At office day end, how many people who encountered full capacity still lack bookings? | `encountered_count, booked_count, unbooked_count, as_of_at`. Count distinct people at one cutoff. |
| `GET /me/batches/{batch_id}/booking-help` | Should An contact IT? | `suggest_contact_it` and `message`. Only suggest contact. An decides whether to submit a ticket. |

Example end-of-day batch report.

```json
{
  "encountered_count": 5,
  "booked_count": 2,
  "unbooked_count": 3,
  "as_of_at": "2027-01-05T00:00:00+07:00"
}
```

Use the next local midnight as an exclusive cutoff. Of five people who encountered full slots, two have active bookings or completed handovers, leaving three needing help. When a new batch fails validation, return the last good report with its actual date and a warning. Return `503` if no usable report exists.

- **Transfers.** Start with three waiting in IT and two in HR. An opens an IT ticket, giving four and two. Transferring to HR before response gives three and three. Cancellation returns three and two. Replays leave counts unchanged.
- **Missing events.** Return `is_complete: false` and `waiting_count: null` for affected groups until reconciliation. Return zero only for verified empty queues.
- **Suggest IT contact.** Require two distinct capacity failures within ten minutes for the same person, tenant and office. An intervening successful booking or reschedule resets the count. Exclude browsing and retries.

<a name="acceptance-tests"></a>

## 8. Acceptance scenarios

Use synthetic profiles for An and Bình, two offices and another tenant with a duplicate employee number. Verify both the UI and [stored data](05-database-design.md#acceptance-tests).

| Test action | Required outcome |
|---|---|
| Reuse a consumed verification code. Try an invitation session after HR activation. | Deny both. Corporate sign-in restores An's existing schedule and tickets. |
| Change managers and reopen the profile through the former manager's session. Modify a link to target another tenant. | Both return `404` without revealing names, appointments or figures. |
| Change the time between questions, then turn off scheduling. | First show the new time. Then give only sourced guidance without repeating the time from chat. |
| Revoke a document with a stale index. | The old link returns `404`. New answers never cite the revoked revision. |
| Confirm the last slot concurrently and repeat the failure with the same key. | One booking, one capacity failure and no duplicate event. |
| Switch to a conflicting welcome time. Cancel the original twice before it starts. | The failed switch preserves the booking. Cancellation releases one place and one device. |
| Disconnect on submission. Look up the result, resend with the same key and then edit the payload under that key. | Only one ticket. Changes with the same key return `409`. |
| Cancel and reply to the same ticket version. | Only one write succeeds. Queue depth decreases exactly once. |
| Request installation as an invitee. Select Bình's device with an active account. Attempt self-approval. | Block all three. Create no installation attempt. |
| Retry after failure and start at exactly 168 hours. | A valid retry creates a fresh attempt with a reason. The original approval fails at expiry. |
| Revoke during installation, verify software is present and deny reapproval. | Prevent closure until IT remediates, Security verifies and IT communicates the outcome. Preserve rejection. |
| Disable the model or test 59, 60 and 61 seconds of lag. | Always create the ticket. With other conditions met, only the first two lag values allow display. |
| Replay a 09:30 capacity failure and try again at 09:40. | Only the new attempt triggers help. An intervening successful booking prevents the suggestion. |
| Attempt call seven, reach 15 seconds and ask the assistant to approve its own request. | Execute no out-of-budget or unauthorized commands. Preserve business data. |

**Open decisions** include the corporate identity provider, session and verification code lifetimes, retry limits, idempotency retention, file types and upload sizes. Product requirements have yet to finalize these values.
