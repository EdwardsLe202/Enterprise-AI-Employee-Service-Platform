# Test fixtures

Keep only small, reproducible synthetic datasets here. Use addresses under
`example.test` for test email. Keep real employee information, passwords and
database copies out of Git. The [smoke test](../tests/smoke/check.sh) sends
a separate message with a unique subject on each run.

## Policy research

The [collection and preparation guide](documents/README.md) covers the
20 offline fixtures and the 500 synthetic guides for volume tests. The
[Company A development library](documents/README.md#company-a-development-library) uses separate reviewed inputs.
Raw files and full build outputs stay under local `artifacts/documents/`.
Running `make seed` does not download or publish them.

## Employee onboarding

Run `make up`, then `make seed` and `make schedule` from the repository root.
The sample start date is January 4, 2027. All times use `Asia/Ho_Chi_Minh`.

| Company | Office | Employee | Number | Manager | Welcome meeting |
|---|---|---|---|---|---|
| A | Hanoi | An | EMP001 | Hà | 09:00–09:30 at first-floor reception |
| A | Hanoi | Bình | EMP002 | Hà | 10:00–10:30 in meeting room B |
| B | Ho Chi Minh City | David | EMP001 | Minh | 14:00–14:30 in the main lobby |

[employee_data.py](employee_data.py) assigns stable IDs. An and David share an
employee number and profile UUID, so the company must be part of every lookup.
The fixture also creates a welcome task per new hire, mock manager accounts for
Hà, Mai and Minh, and a mock HR account for Linh. Mai starts with no direct reports.
An also has an employee reading task and an IT pickup task. Both appear as read-only
on the [manager page](../docs/reports/manager-tasks.md). No real identity provider is involved.

The seed runs in one transaction. Assignments start on January 1, 2026 so a
manager can prepare for the 2027 start date. Seeding upgrades the original open
fixture dated January 1, 2027 only when its employee has no other assignments.
It skips other existing fixture IDs and preserves transfers and completed tasks. A conflicting unique business key with a different ID fails the operation.
[show_schedule.py](show_schedule.py) reads each personal schedule separately with
the restricted API login. Both commands require `APP_ENV=local` or `APP_ENV=test`.
