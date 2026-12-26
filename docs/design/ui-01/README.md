# UI-01 · Welcome day and device handover

[Frontend architecture](../../specs/09-frontend-architecture.md) · [Design plan](../../plans/ui/01-ui-ux-design.md) · [API contracts](../../specs/06-api-specification.md)

Two separate sessions share the same product. An needs to know **when to arrive, where to go and who will be there**. IT needs to verify one reservation against the person and laptop at the desk. The diagrams mark permission checks and state changes. The prototype uses synthetic data only.

## Try the wireframes

Open [compare.html](compare.html) locally to compare the two themes at 360 or 1440 pixels. Choose an image to try that screen in the selected theme. The sun or moon button switches themes without clearing form input. The prototype starts in light mode unless opened with `?theme=dark`.

From the repository root on macOS, run `open docs/design/ui-01/index.html`. On other platforms open [index.html](index.html) in a browser from a local checkout. Keep the adjacent CSS, JavaScript, SVG, WebP, screenshot and font files together. No server, Docker stack or network connection is required.

- Choose **Send verification code**, use the sample code button, then verify. On the schedule, try the first suggested question and open either citation.
- Use the selector at the bottom of the page to jump to an error or switch to IT. The circular arrow restarts the walkthrough. These controls belong to the prototype only. Loading a scene directly starts a new fixture.
- For IT, pick An. Enter `HN-241` and `LT-014`, verify the recipient, then review the handover. Try `LT-041` first to see how the design catches a swapped laptop.

The schedule follows the [plan 01 fixture](../../../fixtures/README.md). Questions use scripted answers based on the [example conversation](../../specs/06-api-specification.md#questions). The IT list is a separate, later scenario with invented reservation and asset identifiers. Nothing sends email, authenticates a user, calls a model or writes to PostgreSQL. The product copy is Vietnamese. Colors and component details are provisional until UI-02 and UI-03.

[Screen comparisons](../../specs/09-frontend-architecture.md#wireframes-by-viewport) · [Fixture walkthrough and results](../../reports/ui-01-ui-ux-design.md)

## Visual direction

The [Taste Skill workspace guide](https://github.com/Leonxlnx/taste-skill/blob/033b4aa63209158a6a8dd90c8a20bc2e782efbca/skills/taste-skill/subskills/workspace/SKILL.md) informed the layout. An sees the arrival time first, with the location and manager directly below it. Suggestions sit beside the schedule on a wide screen and follow the task on a phone. IT can compare the reservation with the two inputs side by side or read it immediately above them.

The two visual studies draw on the [XIAS design library](https://github.com/plugin87/ux-ui-agent-skills/tree/615d3196cb8d69641df11424bf77111712619dfb/design-systems). The light study uses Attio's charcoal actions, cool borders and restrained shadows. The dark study uses Mercury's indigo surfaces, lighter headings and rounded controls. The scenes share [one set of color roles](themes.css). The original [morning](dawn.webp) and [evening](dusk.webp) landscapes link the invitation to the first appointment.

The preview uses the portal's Be Vietnam Pro typeface. The local Latin and Vietnamese subsets come from `@fontsource/be-vietnam-pro` and include the [SIL Open Font License](fonts/OFL.txt).

## An opens an invitation

```mermaid
flowchart LR
    I["A1 · Invitation"] -->|"Write · request code"| C["A2 · Enter code"]
    C -->|"Write · verify and start session"| V{"Valid invitation and code?"}
    V -->|No| H["Retry or contact HR"]
    H -->|"Request a new code"| C
    V -->|Yes| D["A3 · Personal schedule"]
    D -->|"Read · own session"| T["Time, place and manager"]
    D -->|"Send · session only"| Q["A4 · Q&A"]
    Q -->|"Read · personal schedule"| S["Schedule source"]
    Q -->|"Read · approved section"| P["Pickup guide"]
    P -->|"Recheck access on open"| R{"Still available?"}
    R -->|Yes| F["Show section"]
    R -->|No| N["Remove section and unsupported text"]
```

| Screen | Content and primary action | Permission and effect |
|---|---|---|
| A1 · `/invitation` | Explain what the email code unlocks. **Send code** opens A2. Keep HR help available. | No personal details before verification. `POST /auth/invitations/challenge` sends only to the registered address. Give the same prompt even for an invalid invitation. |
| A2 · `/invitation` | One labeled input supports paste, leading zeros and Enter. **Verify** opens A3 on success. **Resend** starts another challenge. | `POST /auth/invitations/verify` consumes a valid code once and sets a session cookie. Prevent duplicate submissions. Never put a code in a URL or log. |
| A3 · `/dashboard` | Read the date and local time first, then reception and Hà. Show the last update, assigned task and a question shortcut. **Refresh** rechecks data. | Verified session. Read `GET /me`, `GET /me/schedule` and `GET /me/tasks`. Derive identity from the session. An cannot complete a manager's task. |
| A4 · `/chat` | Show the question once. Separate the time from pickup instructions. Place each **Open source** action beside its claim. | `POST /chat/turns` uses the current session. Recheck each source on open. No booking, ticket or handover is created. Signing out clears private views. |

## IT verifies a device

```mermaid
flowchart LR
    L["I1 · Handover list"] -->|"Read · assigned office"| B["I2 · Booking details"]
    B --> X{"Recipient, code and asset match?"}
    X -->|No| B
    X -->|Yes| C["I3 · Review handover"]
    C -->|Cancel| B
    C -->|"Write · explicit confirmation"| G{"IT access, active booking and versions valid?"}
    G -->|Yes| D["I4 · Receipt and updated list"]
    G -->|Conflict| F["Reload list and verify again"]
    F --> L
    G -->|Denied| H["Hide details and stop"]
```

| Screen | Content and primary action | Permission and effect |
|---|---|---|
| I1 · `/it` | Compare time, recipient, booking code, device tag and status. **Check** opens one reservation. | Require IT Helpdesk at the assigned office for `GET /it/bookings?date=2027-01-04`. Preserve booking and device versions. |
| I2 · Verification | Compare the recipient in person, enter the presented booking code and read the tag on the physical device. **Review** requires all three checks. | Local checks only. Selecting a row or passing the checks cannot mark a device as handed over. |
| I3 · Review | Repeat recipient, time, booking code and tag. **Go back** allows corrections. **Confirm handover** is the sole write. | Recheck actor, office, recipient, booking, device and both versions. Send `POST /it/bookings/{booking_id}/handover` with `version`, `device_id` and `device_version`. Preserve the operation key for the same confirmed attempt. |
| I4 · Receipt | Display the recipient, asset tag and confirmed time. **Return to list** shows the completed row without a second confirmation action. | Only a successful server response permits `HANDED_OVER`. The assignment, booking and pickup task change in one transaction. |

## Recovery and accessibility

| Condition | What the person sees | Next action |
|---|---|---|
| Invalid, used or expired code | A generic verification failure by the field. Preserve a leading zero. Avoid identifying an account or disclosing invitation validity. | Correct the code and **Verify**, or **Resend**. Rate limits belong to the server. |
| Expired or revoked invitation | Help explains how to obtain a replacement. Show no profile, email address or schedule. | **Contact HR** and reply to the original HR invitation. A replacement link restarts A1. |
| Valid but empty schedule | No appointment scheduled for this date. Keep contact guidance visible. | **Refresh** or **Contact HR**. |
| Schedule unavailable | The time could not be checked. Do not display a stale time or claim the day is free. | **Retry** fetches the schedule again. |
| Missing or revoked guide | Keep the verified welcome details. Remove the unsupported pickup instructions and inaccessible citation. | **Retry** the lookup or **Contact HR**. |
| Device or recipient mismatch | Identify the field that needs checking and keep the other inputs. | Compare against the physical device and the person again. No write. |
| Stale booking or device | Stop the write and discard the previous confirmation. | **Reload list** and verify again. |
| Missing IT permission | Hide names, codes, device tags and confirmation controls. | Sign out or request access from the IT administrator. |

Use text alongside icons. Keep focus visible, return it to the trigger after closing a dialog and announce field errors. On small screens keep the order of the facts and stack controls. On wide screens separate primary details from supporting actions. Screen names and button descriptions here are English translations of the Vietnamese interface.
