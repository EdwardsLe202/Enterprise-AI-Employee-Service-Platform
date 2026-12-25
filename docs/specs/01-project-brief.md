# Project brief · Enterprise AI Employee Service Platform

[Overview](01-project-brief.md) · [Requirements](02-prd.md) · [Workflows](03-diagram-flow.md) · [Architecture](04-system-architecture.md) · [Data](05-database-design.md) · [API](06-api-specification.md) · [Roadmap](07-implementation-plan.md) · [Structure](08-project-structure.md) · [Frontend](09-frontend-architecture.md) · [Backend](10-backend-architecture.md)

**Proposal v0.2.1 · December 25, 2026**

Employees can ask questions in Vietnamese to check schedules, look up policies, book device pickup and request HR or IT support. Incoming employees can use the portal even before they have a corporate email address.

## When should An arrive tomorrow?

On Sunday evening, An rereads a job invitation for the Hanoi office. It says 08:30, but HR just changed the schedule. An opens the link, enters a verification code and asks the assistant.

> **An** · What time should I arrive tomorrow? How do I collect my laptop without a company email address?
>
> **Assistant** · On Monday, January 4, 2027, your line manager Hà will meet you at **09:00** at the first-floor reception desk. You'll meet the team until 09:30.
>
> Show your booking code at the IT desk on the second floor to collect your laptop. You won't need a company email yet. Would you like to see available times after 09:30?

In this example, translated from Vietnamese, the assistant gets the **welcome time** from An's latest personal schedule and **pickup instructions** from IT's guide. An must select and confirm a slot before a pickup booking exists. If all slots are full, An can submit an IT support ticket.

## Who uses the portal?

| User | Tasks |
|---|---|
| Incoming employee | Check the schedule, contact person, required documents and office-specific instructions. |
| New employee | Book, reschedule or cancel pickup. Track tasks and support tickets. |
| Employee with an active account | Check leave balances, look up policies and request software for an assigned device. |
| Line manager | Review direct reports' welcome schedules, introduce the team and guide first-week activities. |
| Human Resources (HR) | Update schedules and documents, answer tickets and track who still needs support. |
| IT Helpdesk | Open slots, hand over devices, handle tickets and install approved software. |
| Information Security | Review installation requests, request clarification and approve or reject with reasons. |

For example, An needs DBeaver for database work. The assistant drafts a ticket, An confirms, IT checks the request and Security reviews it. Only after approval does IT install the software and report the outcome. An can see whose action is pending.

## Five product areas

| Area | Detailed requirements |
|---|---|
| Preboarding | [Open the invitation and view the welcome schedule](02-prd.md#invitations) |
| Onboarding | [Pick up a device](02-prd.md#device-booking) and [activate an account](02-prd.md#account-activation) |
| Employee self-service | [Ask about personal schedules and company policies together](02-prd.md#multi-part-questions) |
| IT service management | [Submit a ticket](02-prd.md#support-tickets) and [request software](02-prd.md#software-installation) |
| AI and analytics | [Schedule device pickup for a group](02-prd.md#batch-scheduling), [predict wait times](02-prd.md#wait-time-prediction) and [view reports](02-prd.md#reports) |

## Three delivery milestones

1. **Information lookup.** An signs in by invitation, asks about the schedule and opens a guide. HR changes appear immediately. Other users cannot open An's schedule without authorization.
2. **Pilot.** An books a device, submits a ticket and tracks software approval. Only one person can book the final slot. Retrying a request creates only one ticket.
3. **Project defense.** Compare two scheduling methods, measure prediction error and test recovery under load. If enough data is available, compare methods for identifying multiple intents in one Vietnamese question.

The original estimate was 80 hours for milestone 1 and 160 hours in total through the local pilot. The current roadmap adds 40 hours for software approval, bringing milestone 2 to 200 hours. Current scope excludes recruitment, payroll, leave requests and approvals, automatic access grants and automated software installation.

## How will we measure effectiveness?

Ask two groups to find an appointment time, check required paperwork, book a device and submit a ticket. One starts with sample emails and documents, the other with the assistant. Swap methods and profiles for the next round.

- **New employees.** How many tasks did they complete correctly, how long did they take, how often did they ask HR and how many tickets went to the wrong team?
- **IT.** How many people can IT schedule with sufficient and limited devices? Did any assignment exceed capacity?
- **Data safety.** Block release on any unauthorized read or change.

Record participant and trial counts. Simulations support conclusions only about tested scenarios. For the defense, see the [Module III scoring rubric](02-prd.md#scoring).
