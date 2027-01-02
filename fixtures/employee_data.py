"""Load the synthetic onboarding scenario. Run only in a local or test database."""

import os
from uuid import NAMESPACE_URL, UUID, uuid5

import psycopg
from psycopg import sql


def fixture_id(key: str) -> UUID:
    return uuid5(NAMESPACE_URL, f"https://example.test/onboarding/{key}")


def insert(conn: psycopg.Connection, table: str, key: str, **values) -> None:
    """Skip the same fixture on replay. Let unrelated uniqueness conflicts fail."""
    columns = ["id", *values]
    conflict = sql.SQL("id" if table == "tenants" else "tenant_id, id")
    statement = sql.SQL("INSERT INTO {} ({}) VALUES ({}) ON CONFLICT ({}) DO NOTHING").format(
        sql.Identifier(table),
        sql.SQL(", ").join(map(sql.Identifier, columns)),
        sql.SQL(", ").join(sql.Placeholder() for _ in columns),
        conflict,
    )
    conn.execute(statement, [fixture_id(key), *values.values()])


def seed(conn: psycopg.Connection) -> None:
    if os.environ.get("APP_ENV") not in {"local", "test"}:
        raise RuntimeError("Fixtures require APP_ENV=local or test")

    for company, office, city in [("A", "HN", "Hanoi"), ("B", "HCM", "Ho Chi Minh City")]:
        tenant = fixture_id(company)
        insert(conn, "tenants", company, code=f"COMPANY_{company}", name=f"Company {company}")
        insert(
            conn,
            "offices",
            office,
            tenant_id=tenant,
            code=office,
            name=city,
            timezone="Asia/Ho_Chi_Minh",
        )
        insert(conn, "departments", "ENG", tenant_id=tenant, code="ENG", name="Engineering")

        # Reuse EMP001 and its UUID across companies to expose missing tenant filters.
        staff = [("EMP001", "An" if company == "A" else "David", None)]
        if company == "A":
            staff += [
                ("EMP002", "Bình", None),
                ("MGR01", "Hà", "LINE_MANAGER"),
                ("MGR03", "Mai", "LINE_MANAGER"),
                ("HR01", "Linh", "HR_OPERATIONS"),
            ]
        else:
            staff += [("MGR02", "Minh", "LINE_MANAGER")]

        for number, name, role in staff:
            employee = fixture_id(number)
            insert(
                conn,
                "employees",
                number,
                tenant_id=tenant,
                employee_no=number,
                display_name=name,
                office_id=fixture_id(office),
                lifecycle="ACTIVE" if role else "PRE_HIRE",
                start_date="2026-01-01" if role else "2027-01-04",
            )
            if role:
                insert(
                    conn,
                    "accounts",
                    f"account/{number}",
                    tenant_id=tenant,
                    employee_id=employee,
                    issuer="https://identity.example.test",
                    subject=f"{company}/{number}",
                    activated_at="2026-01-01 08:00+07",
                )
                insert(
                    conn,
                    "role_grants",
                    f"role/{number}",
                    tenant_id=tenant,
                    employee_id=employee,
                    role_code=role,
                    office_id=fixture_id(office),
                    granted_at="2026-01-01 08:00+07",
                )

    insert(
        conn,
        "offices",
        "A/HCM",
        tenant_id=fixture_id("A"),
        code="HCM",
        name="Ho Chi Minh City",
        timezone="Asia/Ho_Chi_Minh",
    )

    for company, number, office, manager, hour, location in [
        ("A", "EMP001", "HN", "MGR01", "09", "First-floor reception"),
        ("A", "EMP002", "HN", "MGR01", "10", "Meeting room B"),
        ("B", "EMP001", "HCM", "MGR02", "14", "Main lobby"),
    ]:
        tenant = fixture_id(company)
        employee = fixture_id(number)
        insert(
            conn,
            "assignments",
            f"assignment/{number}",
            tenant_id=tenant,
            employee_id=employee,
            department_id=fixture_id("ENG"),
            manager_id=fixture_id(manager),
            valid_from_at="2026-01-01 00:00+07",
        )
        # Upgrade only untouched copies of the original future-dated fixture.
        conn.execute(
            """UPDATE assignments SET valid_from_at='2026-01-01 00:00+07'
            WHERE tenant_id=%s AND id=%s AND valid_from_at='2027-01-01 00:00+07'
            AND valid_to_at IS NULL AND NOT EXISTS (
                SELECT FROM assignments other WHERE other.tenant_id=assignments.tenant_id
                AND other.employee_id=assignments.employee_id AND other.id<>assignments.id)""",
            (tenant, fixture_id(f"assignment/{number}")),
        )
        start = f"2027-01-04 {hour}:00+07"
        insert(
            conn,
            "appointments",
            f"welcome/{number}",
            tenant_id=tenant,
            employee_id=employee,
            office_id=fixture_id(office),
            kind="WELCOME",
            starts_at=start,
            ends_at=f"2027-01-04 {hour}:30+07",
            location=location,
        )
        insert(
            conn,
            "onboarding_tasks",
            f"greet/{number}",
            tenant_id=tenant,
            employee_id=employee,
            task_code="GREET",
            label="Welcome the new employee",
            responsible_role="LINE_MANAGER",
            due_at=start,
        )

    for code, label, role in [
        ("DEVICE_PICKUP", "Nhận thiết bị", "IT_HELPDESK"),
        ("READ_GUIDE", "Đọc hướng dẫn nhận việc", "EMPLOYEE"),
    ]:
        insert(
            conn,
            "onboarding_tasks",
            f"{code}/EMP001",
            tenant_id=fixture_id("A"),
            employee_id=fixture_id("EMP001"),
            task_code=code,
            label=label,
            responsible_role=role,
        )


if __name__ == "__main__":
    with psycopg.connect() as connection:
        seed(connection)
    print("Loaded the onboarding fixtures for companies A and B.")
