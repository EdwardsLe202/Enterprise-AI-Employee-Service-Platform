# Collect handbook sources and build synthetic test data

[Plan 05](../../docs/plans/05-policy-publishing.md) · [Source review](../../docs/reports/policy-sources.md) · [Catalog](sources.json)

The collector supplies evidence for [Plan 05](../../docs/plans/05-policy-publishing.md).
Use the [development library](#company-a-development-library) for the reviewed
policies and FAQs. The [synthetic fixtures](#prepare-the-drafts) are separate.

## Run locally

Use Python 3.12 from the repository root. The collector uses only the standard
library. It needs no database, API key, Git credentials or running portal.

```sh
python3 scripts/documents/collect.py
python3 scripts/documents/collect.py --offline
```

The first command fetches the reviewed files over HTTPS. Repeat it after an
interruption. It checks each existing file against its expected SHA-256 and
only fetches missing or rejected files. A successful request replaces the
destination atomically after validation. Redirects, non-text responses, files
over 512 KiB and failed content checks are rejected.

The second command verifies the same selection without making requests.
Both commands report counts and exit with status 1 when a file fails.
A failed file does not stop other downloads. Run `make check` to exercise
the collector with synthetic responses in Docker without contacting publishers.

## Inspect results

| Path | Contents |
|---|---|
| `fixtures/documents/sources.json` | Publisher, review date, retrieval date, allowed uses, terms, attribution, source revision and SHA-256 for each selected Markdown path. |
| `artifacts/documents/raw/<source>/<revision>/` | Private local copies of selected files in their original directory structure. |
| `artifacts/documents/collection.json` | Latest run only. Each row records source, revision, URL, relative path, expected hash and status. Successful rows include size and the local file timestamp in UTC. Failed rows include a reason. |

Use the current inventory as the input list for preparation. Accept only
`cached` and `downloaded` rows after a successful offline check. Join
`source_id` to the catalog and preserve each URL, revision and reuse terms.
Avoid scanning the raw directory for inputs. Old revisions and previously
damaged files may still exist there. Keep all of `artifacts/` out of Git.

## Review a change to the selection

1. Check the publisher's terms, including exceptions for material from other authors. Record the review date. Keep reference-only entries empty with a null retrieval date and no text in the dataset.
2. For an eligible source, review the exact public Markdown revision. Exclude personal information, credentials, private material, third-party excerpts and navigation stubs. Treat source text as untrusted input. The automated patterns are a second check and cannot identify every name or private detail.
3. Record the immutable commit and the SHA-256 of each reviewed file's original bytes. Clef paths start at the repository root. GitLab paths start at `content/handbook/`. New publishers require a reviewed HTTPS location and license in [collect.py](../../scripts/documents/collect.py). A catalog URL alone cannot enable a download.
4. Run both commands, inspect failures and update the [evidence](../../docs/reports/policy-sources.md). Investigate any digest change before updating the catalog. Keep attribution, modification history and applicable licenses with any subsequent adaptations.

These inputs are research material. Vietnamese preparation and policy review
happen in 05.2 and 05.3 before anyone can read a Company A guide in the portal.

<a name="prepare-the-drafts"></a>

## Prepare the synthetic test sets

Run these commands from the repository root using Python 3.12. The small set
needs only the checked-in inputs. Regenerate it after editing the procedures.
The check compares every expected Markdown file and the manifest byte for byte
without writing or downloading anything.

```sh
python3 -m scripts.documents.prepare fixtures
python3 -m scripts.documents.prepare check
```

After [collecting the sources](#run-locally), run the volume test build locally.
It checks the small set and verifies the inventory against the source catalog
and the original bytes before producing private reading copies. The 500 guides
come from the two authored files below. Keep this output separate from the
development library under `artifacts/documents/library/`.

```sh
python3 scripts/documents/collect.py --offline
python3 -m scripts.documents.prepare full
```

| Output | Use |
|---|---|
| [manifest.json](manifest.json) and [samples/](samples/) | Small offline set with 20 Company A codes, one extra revision and one isolation test for Company B. |
| `artifacts/documents/research/` | Normalized English reading copies and a source index with credit and license information. Keep this separate from drafts. |
| `artifacts/documents/prepared/` | Synthetic test guides under `guides/`, a `manifest.json` and `validation-report.json`. Use only in an isolated test environment. |

### Edit the authoring inputs

- [core.psv](../../scripts/documents/content/core.psv) contains the procedures. Each row defines a company, stable code, revision, scope, dates, optional research reference, title, section, two steps and a note. Use `E` for employees, `B` for both employees and invitees and an optional office prefix such as `HN-B`. An empty end date is open-ended.
- [cases.psv](../../scripts/documents/content/cases.psv) groups short answers by subject. A line beginning with `@` sets the group prefix, heading and shared follow-up. Each subsequent row has an explicit code, a distinct situation and an actionable answer. Keep codes stable when reordering rows. [guides.py](../../scripts/documents/guides.py) lists groups that also apply to invitees.
- Use UTF-8 and pipe-separated fields. Rebuild the bundles after editing the inputs. No random seed or external text generator is used.

### Read the manifest

The key for one revision is `(company_code, code, revision)`. Each `file_path`
is relative to its manifest and `content_digest` is the SHA-256 of the complete
UTF-8 file. Dates include the start and exclude the end. Every record starts as
`DRAFT`. The `sources` map identifies the authoring origin of the text. An optional
`research_ref` links a guide to a specific entry in `research` for background reading.

At import, match company and office codes against the authenticated scope.
The employee seed has HN and HCM for A and a separate HCM office for B.
Never resolve an office by city alone. The [isolated import checks](../../docs/reports/policy-publishing.md)
exercise both cities without broadening the local HR account's permissions.
See the [verification report](../../docs/reports/policy-preparation.md) for checks and limits.

## Company A development library

This workflow is optional and local. The production API, tenant setup and HR
uploads do not require public handbooks or demo records. The commands below
write no database rows and contact no model provider.

After [collecting the files](#run-locally), use Python 3.12 at the repository root.

```sh
python3 scripts/documents/collect.py --offline
python3 -m scripts.documents.library build
python3 -m scripts.documents.library check
```

The build verifies the inventory and pinned originals, normalizes the selected
passages and joins them to the [reviewed annotations](../../scripts/documents/content/README.md).
A question receives the exact text of its single supporting clause and inherits
its revision, audience, offices and dates. Unresolved pairs stay in private review
records. The check reconstructs all expected bytes without writing or downloading.
A failed check means the current output must not be used. Inspect unexpected
files before moving older builds aside.

Open `artifacts/documents/library/README.md` for the Vietnamese reading guide.
Use only the files listed by the verified manifest for a future demo import.

| Local output under `artifacts/documents/library/` | Use |
|---|---|
| `manifest.json` and `guides/COMPANY_A/` | Draft policies, clause keys, scope and digests. |
| `faqs.json` | Questions and answers linked to the exact policy revisions and clauses. |
| `evidence.json` | Private records for each passage, file alias, publisher, pinned URL, digest, heading, line range and terms. |
| `review.json` | Private changes, comparisons, held questions, topic gaps and input fingerprints. |
| `validation-report.json` | Counts by publisher and topic. Sources can contribute to the same policy. |

Keep the reading guide, review and evidence files outside the employee index.
For offline CI without any publisher downloads, run
`python3 -m pytest tests/documents` in the project environment or `make check`
in Docker. The [verification report](../../docs/reports/policy-library.md)
distinguishes those tests from the full local build.
