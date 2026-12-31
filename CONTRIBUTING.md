# Contributing

Use one branch and one pull request (PR) targeting `main` for each [plan](docs/plans/README.md) or independent feature. Include related code, tests and documentation in the same PR. Never commit or push directly to `main`.

Write repository documentation, PR titles and descriptions, and commit messages in English. The employee portal and assistant serve Vietnamese-speaking users.

## Branch names

Use lowercase letters, numbers and hyphens. For a plan, keep its number and filename without the `.md` extension. For plans under `docs/plans/ui/`, prefix the number with `ui-`.

| Scope | Example |
|---|---|
| Core plan | `plan/00-project-bootstrap` |
| UI plan | `plan/ui-01-ui-ux-design` |
| Independent feature | `feature/employee-profile` |
| Bug fix | `fix/database-reconnection` |
| Refactoring | `refactor/api-configuration` |
| Documentation | `docs/development-workflow` |
| Urgent fix | `hotfix/login-failure` |

## Starting work

Run `git status --short --branch` first. Resume work on its existing branch. Preserve unrelated changes on their own branch before switching tasks.

With a clean working tree, create the new branch from an up-to-date `main`. This example starts [plan 01](docs/plans/01-employee-data.md) after plan 00 has merged.

```sh
git switch main
git pull --ff-only origin main
git switch -c plan/01-employee-data
```

If Git reports diverging histories, inspect local commits before continuing. Never force-push to synchronize `main`.

## Commit scope

A task may need several commits on the same branch. Make each change and its verification clear to reviewers. Split changes that can be reviewed or reverted independently. Keep each commit focused regardless of file or line count.

Use the subject format `type(scope): short description`. A bootstrap PR might contain these commits.

- `feat(api): add liveness and database readiness checks` includes the endpoints and HTTP response tests.
- `feat(portal): show connection status and retry failed checks` includes the page and styles for each state.
- `test(smoke): verify HTTP endpoints and Mailpit delivery` covers connectivity between services.

Commit lockfiles with dependency changes. Use `git add -p` to stage independent changes within a file. Review the sequence with `git log --oneline --reverse origin/main..HEAD` before opening a PR. Address feedback in small follow-up commits so reviewers can track each fix.

## Checks and pull requests

When a change introduces or revises an architectural decision shared across features, record the rationale and implementation status in [`docs/adr/`](docs/adr/README.md) and link it from the relevant specification.

1. Compare the changes with the acceptance criteria. Update documentation and record results and untested areas. Include only files within scope.
2. Run `git diff --cached --check` and inspect `git diff --cached` before committing. For application code, run `make check`. For changes to service connectivity, also run `make up` and `make smoke` as described in the [README](README.md). For documentation-only changes, check links and formatting.
3. Review the full change with `git diff --stat origin/main...HEAD`. Push the working branch with `git push -u origin HEAD` and open a PR targeting `main` using the [PR template](.github/pull_request_template.md). Write the title and description in English.

## Review and merge

The [ruleset for `main`](https://github.com/EdwardsLe202/Enterprise-AI-Employee-Service-Platform/rules/30507408) requires a PR and a passing GitHub Actions `check` job. The project owner reviews the changes and decides when to merge. GitHub does not require approval from a second account.

- Review the diff, acceptance criteria, test results and risks. Address feedback on the same branch and request another review after new commits.
- Merge only after the owner approves the latest revision, all requested changes are resolved, the [Bootstrap workflow](.github/workflows/ci.yml) passes its `check` job and branch protection requirements are met.
- Write the merge commit subject and any body in English. Verify both before confirming, including any text GitHub supplies. An example subject is `feat(bootstrap): set up the employee portal and Docker Compose environment (#1)`.
- Keep individual commits throughout review. Choose **Squash and merge** only after approval so each PR produces one commit on `main`. After merging, run `git switch main` and `git pull --ff-only origin main` before branching again.

When working with Codex, also follow the [agent instructions](AGENTS.md). Codex must wait for the project owner's permission to merge.
