# Test fixtures

Keep only small, reproducible synthetic datasets here. Use addresses under
`example.test` for test email. Keep real employee information, passwords and
database copies out of Git. The [smoke test](../tests/smoke/check.sh) sends
a separate message with a unique subject on each run.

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
Hà and Minh, and a mock HR account for Linh. No real identity provider is involved.

The seed runs in one transaction. It skips existing fixture IDs and leaves local edits
in place. A conflicting unique business key with a different ID fails the operation.
[show_schedule.py](show_schedule.py) reads each personal schedule separately with
the restricted API login. Both commands require `APP_ENV=local` or `APP_ENV=test`.
