# Plan 05.2 · Company A development library

[Plan 05](../plans/05-policy-publishing.md) · [Collection decisions](policy-sources.md) · [Build instructions](../../fixtures/documents/README.md#company-a-development-library) · [Editorial inputs and credits](../../scripts/documents/content/README.md)

## Results

The first local build contains **34 Vietnamese draft policies, 108 clauses and 108 FAQ answers**. The 500 [synthetic volume fixtures](policy-preparation.md) contribute no records. The output is a development dataset for a fictional company. Nothing has been imported, approved, indexed or published. A real tenant can start empty and use its own HR uploads independently.

| Topic | Policies | FAQ answers | Missing evidence or decisions |
|---|---:|---:|---|
| Benefits | 2 | 10 | Insurance plans, allowance amounts and eligibility |
| Office | 2 | 5 | Building access and local holidays |
| HR and leave | 4 | 16 | Leave balances, pay and local applicability |
| Collaboration | 4 | 15 | Local meeting hours and required platforms |
| Security | 2 | 8 | Incident handling targets |
| Compliance | 3 | 8 | Local disciplinary procedures |
| Engineering | 3 | 9 | Approval matrix and deployment permissions |
| Expenses | 2 | 5 | Local limits and receipt requirements |
| Onboarding | 3 | 13 | Counting days before the hire date |
| Learning | 6 | 12 | Department and company study allowances |
| IT support | 3 | 7 | Device pickup, bookings and service levels |

Return to 05.1 to expand coverage with permitted sources. HR must decide company-specific terms. Keep the synthetic pickup example in isolation tests.

## Evidence review

All 38 pinned files were verified offline. Of 23 Clef files, 16 supply evidence. Seven were set aside for jurisdiction, historical compensation, unconfirmed benefits or narrative content. All 15 GitLab files supply evidence. See the [file decisions](../../scripts/documents/content/sources.psv). One rule uses both publishers, so publisher subtotals overlap.

The editorial pass selected 114 candidate rules. Each records its original passage, heading, line range and version. Grouping and Vietnamese wording were reviewed during preparation. The program checks the supplied evidence and review decisions. It cannot interpret an unseen handbook, prove a translation correct or detect conflicts between unrelated subject labels. The selection does not exhaust every sentence of each handbook. Independent HR review is still pending.

| Sample | Evidence | Check |
|---|---|---|
| `COM-901/1/C1` | Clef, One on Ones, line 3 | Weekly meeting with the manager, 30 minutes minimum. The answer preserves the lower bound. |
| `FIN-902/1/C1` | GitLab, Spending Company Money, line 12 | Claims older than 90 days from purchase require a manager exception. The answer preserves both the starting event and exception. |
| `BEN-901/1/C3` | Clef, Continuing Education, line 7 and GitLab, Growth and Development Fund, lines 218–220 | Both sources exclude rollover. No amount or eligibility is inferred. |

Nine [comparisons](../../scripts/documents/content/comparisons.psv) included six distinct contexts and three unresolved pairs. The build withholds all six affected clauses and their questions. Stable IDs can therefore skip numbers. The private review file retains the two candidates in each pair.

- The onboarding source gives both days and business days for opening a case.
- Universal access to a learning budget conflicts with employment, leave and performance restrictions.
- A general weekly study recommendation and a Security monthly allocation may overlap. Their interaction is undecided.

## Checks

- Rebuilt from the pinned inputs. All 40 local files matched byte for byte. The manifest SHA-256 was `34a09e0fccb520d93a5e6a0dc51e1634cbca5c6a2e93f4459e30600b3130e3b6`.
- Independently checked every passage range and digest against the original file and every FAQ against the exact Markdown clause. No missing links, unreviewed comparison pairs or held clauses appeared in the exported answers. No clause pair met the 0.55 word-pair similarity threshold.
- `make check` passed, including 43 document tests, the API suite and 39 integration tests. [Library tests](../../tests/documents/test_library.py) simulate source lines offline. They cover tampered source bytes, changed scope, unsupported edits, expired review decisions, near duplicates, missing evidence and contamination by test data.
- The [05.3 verification](policy-publishing.md) covers publication and withdrawal in disposable databases. Actual index removal requires the worker in Plan 06. A failed local check invalidates the build for use even if older files remain on disk.
