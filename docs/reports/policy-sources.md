# Plan 05.1 · Policy sources for Company A

**December 31, 2026** · [Plan](../plans/05-policy-publishing.md) · [Catalog](../../fixtures/documents/sources.json) · [Run instructions](../../fixtures/documents/README.md)

Collected **38 English Markdown source files** from two publishers. The other two candidates remain links only. No source text was added to Git, uploaded into the portal or approved as a Company A policy.

## Publisher decisions

| Publisher | Evidence and scope | Decision |
|---|---|---|
| [Clef](https://github.com/clef/handbook) | The [repository license](https://github.com/clef/handbook/blob/master/LICENSE) is [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). It covers the publisher's rights in the selected material. | Collect 23 files on benefits, employment, onboarding and operations. Retain provenance. Review local applicability before writing Vietnamese guidance. |
| [GitLab](https://handbook.gitlab.com/handbook/) | [Handbook usage](https://handbook.gitlab.com/handbook/about/handbook-usage/) specifies [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). | Collect 15 files on onboarding, training, communication, engineering, security and spending. When sharing, retain credit, sources, license notices and changes. Share adaptations under the same or compatible terms. Check third-party exceptions separately. |
| [NovaGroup](https://novatorconnect.novagroup.vn/handbook) | The Vietnamese handbook carries an all-rights-reserved notice. | Reference only for local onboarding topics. No reuse grant or version identifier was established. |
| [37signals](https://github.com/basecamp/handbook) | The reviewed [repository tree](https://github.com/basecamp/handbook/tree/c9536061f26d0b5bd9f2f900d63e27e9f4deb4ed) did not establish a license for reusing handbook text. | Reference only for employee experience and working practices. |

## Selection and results

The initial review considered 103 public Markdown paths at the two pinned commits. It was a targeted selection of employee-facing topics. The collector reproduces the accepted selection. See the [exclusion log](policy-source-exclusions.csv) for paths screened out before collection.

| Publisher | Candidates | Unavailable | Short pages | Flagged for review | Collected |
|---|---:|---:|---:|---:|---:|
| Clef | 29 | 0 | 0 | 6 | 23 |
| GitLab | 74 | 2 | 7 | 50 | 15 |
| Total | 103 | 2 | 7 | 56 | 38 |

The two unavailable paths returned 404. The first review left out pages of 500 bytes or fewer. Screening flags indicate potential contact details, names, credential examples, links to nonpublic resources or separate rights notices. These are conservative indicators and can include false positives. No flagged text is included in the exclusion log.

## Verification

- The first collection saved 34 files and flagged four. The title detector matched the end of ordinary words such as “teams.” Adding a word boundary kept the title check and removed that false positive. Rerunning fetched four files and reused 34.
- Offline verification matched all 38 SHA-256 values with 38 distinct digests and 154,713 bytes. All copies were readable only by the local file owner. Git ignored the raw files and inventory.
- [Collector tests](../../tests/documents/test_collect.py) covered source restrictions, damaged caches, interrupted downloads, failure reporting, rejected content and offline verification. `make check` passed with 24 collector tests, 10 API tests and 39 integration tests. Docker reused the portal build cache.

## Handoff

Extract rules from verified passages in the reviewed inventory. Retain the original revision, digest and line range for each rule. Preserve the original publisher separately from the company that will manage the resulting guide. Keep Company B data independent. Review privacy, rights and suitability again before publication. Source-specific benefits and employment terms do not establish Company A rules.

This run produced zero published guides. [Plan 05](../plans/05-policy-publishing.md) counts supported Company A policies and derived FAQs separately. Expand the reviewed source list for gaps in coverage. The synthetic volume test has its own count.
