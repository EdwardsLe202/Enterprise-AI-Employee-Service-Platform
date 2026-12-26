# UI-01 · Fixture walkthrough

**December 26, 2026** · [Plan](../plans/ui/01-ui-ux-design.md) · [Screen maps](../design/ui-01/README.md) · [Wireframes](../specs/09-frontend-architecture.md#wireframes-by-viewport)

## Method

Open `docs/design/ui-01/index.html` locally. Use the scenario selector at the bottom to reproduce the cases below. The prototype supports 13 starting states. Entering an IT scene starts a separate session. The welcome time and the later laptop reservation serve different purposes.

A browser walkthrough with synthetic data ran in both themes in Chromium 151 at **360 × 800**, **768 × 900** and **1440 × 900** CSS pixels. All starting states fit the page width. The walkthrough checked the interactions below at all three sizes. No external requests or JavaScript errors were observed. Full-page captures include content below the fold.

## Responsive review

- Chromium checked 13 starting states in both themes at 16 widths from 320 to 1280 px with reduced motion. The 320 px case used 120% root text size. No horizontal overflow was detected in the 416 checks.
- Switching themes twice during code entry retained the leading zero. The [comparison page](../design/ui-01/compare.html) loaded all 20 images and linked to the corresponding scenes at both device sizes.
- [XIAS](https://github.com/plugin87/ux-ui-agent-skills/tree/615d3196cb8d69641df11424bf77111712619dfb/scripts) checked the invitation, verification, schedule, Q&A and IT list in both themes. The rendered text and interactive contrast checks passed for the sampled screens, including default, hover and focus states. The color validator flagged the decorative borders in both themes as low contrast. The essential field borders passed. The measurements do not cover every pixel of the landscape images.
- The prototype uses short hover and press transitions only when reduced motion is off. Device checks and confirmation remain separate steps.

## An's first day

| Scenario | Action | Observed result |
|---|---|---|
| Incorrect code | Request a code, type an incorrect value and press Enter. | The field keeps focus and exposes a generic error. No profile is visible. |
| Expired invitation | Open the help link from code entry. | The page tells An to reply to the original HR invitation to request a replacement. |
| Expired code | Select the expired-code scene. Resend, use the sample code button and press Enter. | The sample preserves its leading zero. The personal schedule opens. |
| Find the meeting | Read the first schedule card without scrolling. | The 09:00–09:30 meeting, first-floor reception and Hà are visible together at all three widths. |
| Empty or unreachable | Open each schedule exception and check HR help. Refresh or retry. | Empty and failed reads have different messages. Neither displays an unverified time. The next successful fixture restores the meeting. |
| Two-part question | Choose the first question. Open the guide, press Escape, then ask who will be there and open the schedule citation. | Both answers have their own sources. Focus returns to the guide trigger. The follow-up has one source leading to the schedule. |
| Missing guide | Select the missing-document scene and retry. | The answer omits unsupported pickup details. A successful retry restores both sources. |
| Revoked guide | Select the revoked-source scene, then open the pickup citation. | The guide and its unsupported claim disappear. The 09:00 answer and its source remain. |
| Sign out | Leave the schedule using the sign-out control. | The invitation screen replaces the personal details. |

## IT handover

| Scenario | Action | Observed result |
|---|---|---|
| Missing permission | Select the denied IT scene. | The page shows access guidance and hides recipient names, booking codes, device tags and handover controls. |
| Return to list | Open Bình's reservation and cancel verification. | Focus returns to the check button on Bình's row. |
| Swapped devices | Choose An. Enter Bình's code and device tag, check the recipient and submit. Correct only the booking code and try again. | The code mismatch blocks review first. The incorrect asset tag still blocks review after correcting the booking code. |
| Review without writing | Enter An's matching details and open the confirmation dialog. Press Escape. | The dialog repeats An, `HN-241` and `LT-014`. Closing it returns focus to review without recording success. |
| Changed reservation | Choose the conflict scene. Verify the correct details and confirm. | A conflict replaces the form. Reloading the list requires a new check. No receipt appears. |
| Successful handover | Confirm An's reservation in the normal IT scene, then return to the list. | The receipt identifies the assigned device. Only Bình's row still offers a handover action. After completing Bình's handover, both rows show completion and neither offers another action. |

## Follow-up checks for implementation

These are browser simulations. No participant study, screen-reader audit or live service verification was performed.

- **UI-02 to UI-04** · Test large text, contrast, keyboard navigation, pending requests and repeated Enter presses using production components.
- **Plan 02** · Verify real expiry, one-time consumption, session revocation and attempts to substitute another employee's ID. Switching accounts must clear cached views.
- **UI-06 and Plan 08** · Reauthorize each citation on the server. Test timeouts and loss of access during generation and while reading a source.
- **Plan 22** · Reject unauthorized offices and stale versions at commit. Test concurrent confirmations and replay after a lost response. Assert one assignment, one completion and one handover record.
