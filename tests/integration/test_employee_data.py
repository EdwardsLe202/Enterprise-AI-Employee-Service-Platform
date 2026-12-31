from datetime import datetime

import psycopg
import pytest

from fixtures.employee_data import fixture_id

COMPANY = fixture_id("A")
AN = fixture_id("EMP001")


def test_repeated_seed_has_one_profile_manager_and_welcome(owner):
    rows = owner.execute(
        """
        SELECT e.display_name, m.display_name, a.kind,
               a.starts_at AT TIME ZONE o.timezone, a.ends_at AT TIME ZONE o.timezone
        FROM employees e
        JOIN offices o ON (o.tenant_id, o.id) = (e.tenant_id, e.office_id)
        JOIN assignments x ON (x.tenant_id, x.employee_id) = (e.tenant_id, e.id)
        JOIN employees m ON (m.tenant_id, m.id) = (x.tenant_id, x.manager_id)
        JOIN appointments a ON (a.tenant_id, a.employee_id) = (e.tenant_id, e.id)
        WHERE e.tenant_id = %s AND e.employee_no = 'EMP001'
        """,
        (COMPANY,),
    ).fetchall()

    assert rows == [("An", "Hà", "WELCOME", datetime(2027, 1, 4, 9), datetime(2027, 1, 4, 9, 30))]
    assert owner.execute("SELECT count(*) FROM onboarding_tasks").fetchone() == (5,)
    assert owner.execute(
        """SELECT role_code FROM accounts a JOIN role_grants r USING (tenant_id, employee_id)
           WHERE a.tenant_id = %s ORDER BY role_code""",
        (COMPANY,),
    ).fetchall() == [("HR_OPERATIONS",), ("LINE_MANAGER",), ("LINE_MANAGER",)]


@pytest.mark.parametrize(
    ("manager", "error"),
    [("MGR02", psycopg.errors.ForeignKeyViolation), ("EMP001", psycopg.errors.CheckViolation)],
)
def test_reject_cross_company_manager_and_self_management(owner, manager, error):
    with pytest.raises(error):
        owner.execute(
            "UPDATE assignments SET manager_id = %s WHERE tenant_id = %s AND employee_id = %s",
            (fixture_id(manager), COMPANY, AN),
        )


def test_assignment_change_can_touch_but_never_overlap(owner):
    change = "2027-02-01 08:00+07"
    owner.execute(
        "UPDATE assignments SET valid_to_at = %s WHERE tenant_id = %s AND employee_id = %s",
        (change, COMPANY, AN),
    )
    insert = """
        INSERT INTO assignments (tenant_id, employee_id, department_id, valid_from_at)
        VALUES (%s, %s, %s, %s)
    """
    owner.execute(insert, (COMPANY, AN, fixture_id("ENG"), change))
    with pytest.raises(psycopg.errors.ExclusionViolation):
        owner.execute(insert, (COMPANY, AN, fixture_id("ENG"), "2027-02-02 08:00+07"))


@pytest.mark.parametrize("duration", [0, -1])
def test_appointment_requires_positive_duration(owner, duration):
    with pytest.raises(psycopg.errors.CheckViolation):
        owner.execute(
            "UPDATE appointments SET ends_at = starts_at + %s * interval '1 minute'",
            (duration,),
        )


def test_employee_number_is_unique_within_a_company(owner):
    assert owner.execute(
        "SELECT count(DISTINCT tenant_id) FROM employees WHERE employee_no = 'EMP001'"
    ).fetchone() == (2,)
    with pytest.raises(psycopg.errors.UniqueViolation):
        owner.execute("UPDATE employees SET employee_no = 'EMP001' WHERE employee_no = 'EMP002'")


def test_cannot_complete_task_as_someone_from_another_company(owner):
    with pytest.raises(psycopg.errors.ForeignKeyViolation):
        owner.execute(
            """UPDATE onboarding_tasks SET completed_at = now(), completed_by = %s
               WHERE tenant_id = %s""",
            (fixture_id("MGR02"), COMPANY),
        )
