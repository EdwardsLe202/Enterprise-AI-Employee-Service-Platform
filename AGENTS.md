# Repository-wide working agreements

## Before editing files

1. Run `git status --short --branch`. Preserve the user's uncommitted work. Read the [contribution guide](CONTRIBUTING.md) and the relevant plan in [docs/plans](docs/plans/README.md).
2. Use a separate branch and pull request (PR) for each plan or independent feature. Resume existing work on its original branch. Keep unrelated plans in separate PRs.
3. Before starting new work, fast-forward `main` and create a branch following the conventions in `CONTRIBUTING.md`. Examples include `plan/00-project-bootstrap`, `plan/ui-01-ui-ux-design` and `feature/employee-profile`. Leave unfinished changes on their original branch.
4. Never work, commit or push directly on `main`. If you cannot isolate changes safely, explain the blocker before editing.

## Commit scope

- Keep all commits for one task on the same branch and PR. Split multi-part work into small changes that reviewers can assess independently.
- Give each commit a single purpose. Keep code with its tests and dependency changes with their lockfiles. Separate unrelated formatting, refactoring and bug fixes.
- Stage specific paths or hunks with `git add -- <path>` or `git add -p`. Before each commit, verify the branch and review `git diff --cached` and `git diff --cached --check`. Write specific English subjects following [CONTRIBUTING.md](CONTRIBUTING.md#commit-scope).
- Preserve individual commits during review. Do not squash them or rewrite branch history on your own.

## API documentation (OpenAPI and Swagger UI)

- Document every new or changed API endpoint in English in the same PR as its implementation. Complete and verify the OpenAPI documentation before merging.
- Group operations by feature using tags such as `Authentication`, `Employees`, `Onboarding` and `Health`. Give each operation a clear summary and describe its purpose, permissions and side effects.
- Define the parameters, request body and response schemas. Include realistic examples using synthetic data. Document each applicable success and error status, the error body and how the caller should respond.
- Declare authentication and required headers, including `X-CSRF-Token` and `Idempotency-Key` where applicable. Explain how to use **Try it out** with a local test account. Never expose credentials or weaken access controls to make an example work.
- Check `/openapi.json` against the implementation and inspect the affected operations in Swagger UI at `/docs`. Test **Try it out** with synthetic data where supported. Record the results and any limitations in the PR.

## Before handover and merge

- Review the diff, run relevant tests and update the documentation in English. Identify skipped and failed checks. Keep `.env`, secrets and real employee data out of Git, handover notes and PRs.
- When asked to open a PR, use the [repository template](.github/pull_request_template.md), write the title and description in English, target `main` and include actual test results.
- Stop for review. Use **Squash and merge** only after CI passes, requested changes are resolved, GitHub requirements are met and the user has reviewed and authorized merging the latest revision. Never self-approve, enable auto-merge or bypass branch protections.
- Before merging, verify that both the commit subject and body on `main` will be in English. With `gh pr merge --squash`, pass `--subject` and `--body` explicitly to control the final message.
- After any post-approval change, rerun relevant checks and wait for renewed approval. After merging, synchronize `main` before creating the next branch.
