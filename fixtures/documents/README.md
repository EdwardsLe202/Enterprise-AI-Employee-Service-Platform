# Collect policy research for Company A

[Plan 05](../../docs/plans/05-policy-publishing.md) · [Source review](../../docs/reports/policy-sources.md) · [Catalog](sources.json)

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
