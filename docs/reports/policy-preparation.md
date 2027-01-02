# Plan 05 · Synthetic fixtures and volume tests

**December 31, 2026** · [Plan](../plans/05-policy-publishing.md) · [Reproduction steps](../../fixtures/documents/README.md#prepare-the-drafts) · [Source review](policy-sources.md)

**Scope** · This report covers the earlier synthetic build. The 38 normalized reading copies are inputs for the revised 05.2. The synthetic guides contribute zero policies and zero FAQs to the Company A library.

## Results

Company A has **500 distinct document codes** across 12 topics. The set includes 20 procedures with two steps and an exception or note, plus 480 short guides addressing individual situations. Each short guide has its own answer and shares a follow-up with three related cases. All entries are original synthetic Vietnamese drafts. No policy has been published or imported into PostgreSQL.

| Topic | Company A codes | Topic | Company A codes |
|---|---:|---|---:|
| Onboarding | 42 | HR and leave | 42 |
| IT support | 43 | Security | 42 |
| Benefits | 42 | Learning | 42 |
| Expenses | 41 | Office operations | 42 |
| Compliance | 41 | Engineering | 41 |
| Collaboration | 41 | Employee FAQ | 41 |

The 20 procedures are included in the 500 test codes. The original build report measures a gap to 1,000 synthetic guides. That metric has no bearing on the library review. The large set is suitable for testing import volume and filtering. Its short cases alone cannot evaluate chunking of long policies.

## Versions and scope

| Example | Expected behavior once approved |
|---|---|
| [Company A, IT-001 revision 1](../../fixtures/documents/samples/COMPANY_A/IT-001-v1.md) | Hanoi employees use the first-floor desk through December 31, 2026. Invitees cannot read this revision. |
| [Company A, IT-001 revision 2](../../fixtures/documents/samples/COMPANY_A/IT-001-v2.md) | From January 1, 2027, Hanoi invitees and employees use the second-floor desk with a confirmed booking. |
| [Company B, IT-001](../../fixtures/documents/samples/COMPANY_B/IT-001-v1.md) | Employees based in Ho Chi Minh City who visit Hanoi have separate transfer instructions. The title and code intentionally match Company A. |

There are 501 Company A revision files and one Company B file. The [offline manifest](../../fixtures/documents/manifest.json) contains 22 of these 502 files. The second company is an isolation fixture. The [05.3 checks](policy-publishing.md) use a separate Company A office record for Ho Chi Minh City.

## Data quality and provenance

- [research.py](../../scripts/documents/research.py) rechecked 38 public files against the pinned catalog. It removed handbook scaffolding, normalized headings, converted embedded HTML lists and tables to Markdown and retained source and license notices in the private reading copies. The converter targets the reviewed handbook formats. It is not an HTML sanitizer for user uploads.
- [guides.py](../../scripts/documents/guides.py) renders the original text from two versioned inputs. Fourteen procedures link to specific background readings, seven from each of Clef and GitLab. All 500 guides identify their authoring source as synthetic. Neither the raw English text nor a translation is used as a published company rule.
- [prepare.py](../../scripts/documents/prepare.py) rejected invalid dates, overlapping windows for the same company, code, office and audience, unknown research references, incomplete bodies and duplicate instructions in negative tests. The build found no repeated file digests or identical normalized answers.
- Near-duplicate screening compares sets of adjacent words with the Sørensen–Dice coefficient. It excludes banners, headings and repeated follow-ups. No pair reached the 0.55 review threshold. A separate check of the ten closest answer pairs and ten closest title pairs found distinct tasks. This lexical check cannot rule out semantic overlap or settle policy conflicts. HR review remains necessary.

## Verification

- Rebuilt the full bundle and compared the complete output inventory byte for byte. All 502 file digests matched the manifest. The manifest and validation report were unchanged on the second run.
- Verified that each of the 38 reading copies had a heading, source and change notice.
- `make check` passed with 33 document tests, 10 API tests and 39 integration tests. [Preparation tests](../../tests/documents/test_prepare.py) use the offline fixtures, check all authored cases in memory and simulate the research inventory without downloading external content.
- See the [separate library report](policy-library.md) for the revised 05.2 extraction, conflict review and clause-linked FAQs. The 05.3 report covers import and publication.
