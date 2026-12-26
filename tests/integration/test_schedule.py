import asyncio
import os
from datetime import date
from zoneinfo import ZoneInfo

import psycopg
import pytest

from app.db.session import tenant_transaction
from app.modules.onboarding.schedule import read_my_schedule
from fixtures.employee_data import fixture_id

DAY = date(2027, 1, 4)


async def runtime_connection():
    return await psycopg.AsyncConnection.connect(
        user="employee_app", password=os.environ["APP_DB_PASSWORD"], autocommit=True
    )


async def schedule(conn, company, number, day=DAY):
    return await read_my_schedule(
        conn, tenant_id=fixture_id(company), actor_id=fixture_id(number), day=day
    )


def test_same_connection_isolates_profiles_and_tenants():
    async def check():
        async with await runtime_connection() as conn:
            for company, number, name, manager, hour in [
                ("A", "EMP001", "An", "Hà", 9),
                ("B", "EMP001", "David", "Minh", 14),
                ("A", "EMP002", "Bình", "Hà", 10),
            ]:
                result = await schedule(conn, company, number)
                assert result.profile.display_name == name
                (meeting,) = result.appointments
                assert meeting.manager == manager
                assert meeting.starts_at.astimezone(ZoneInfo(result.profile.timezone)).hour == hour
            assert await schedule(conn, "B", "EMP002") is None
            empty = await schedule(conn, "A", "EMP001", date(2027, 1, 5))
            assert empty.appointments == []

    asyncio.run(check())


def test_row_security_denies_missing_context_and_resets_after_failure():
    async def visible(conn):
        # Deliberately omit tenant filters to exercise PostgreSQL's own policies.
        cursor = await conn.execute("SELECT DISTINCT tenant_id FROM appointments")
        return await cursor.fetchall()

    async def check():
        async with await runtime_connection() as conn:
            assert await visible(conn) == []
            async with tenant_transaction(conn, fixture_id("A")):
                assert await visible(conn) == [(fixture_id("A"),)]
                with pytest.raises(RuntimeError):
                    async with tenant_transaction(conn, fixture_id("B")):
                        pytest.fail("Nested scope must be rejected")
            assert await visible(conn) == []
            with pytest.raises(psycopg.errors.InsufficientPrivilege):
                async with tenant_transaction(conn, fixture_id("B")):
                    assert await visible(conn) == [(fixture_id("B"),)]
                    changed = await conn.execute("UPDATE appointments SET location = 'Invalid'")
                    assert changed.rowcount == 0
                    await conn.execute("UPDATE appointments SET employee_id = employee_id")
            assert await visible(conn) == []

    asyncio.run(check())


def test_office_day_boundaries_and_cancelled_appointments():
    # Use the manager's otherwise empty schedule to leave the welcome fixtures intact.
    with psycopg.connect() as conn:
        conn.execute(
            """
            INSERT INTO appointments
                (tenant_id, employee_id, office_id, kind, starts_at, ends_at, location, cancelled_at)
            SELECT %s, %s, %s, 'ORIENTATION', t, t + interval '15 minutes', label, cancelled
            FROM (VALUES
                ('2027-01-06 00:00+07'::timestamptz, 'Midnight', NULL::timestamptz),
                ('2027-01-06 10:00+07', 'Cancelled', now()),
                ('2027-01-07 00:00+07', 'Tomorrow', NULL)
            ) AS samples(t, label, cancelled)
            """,
            (fixture_id("A"), fixture_id("MGR01"), fixture_id("HN")),
        )

    async def check():
        async with await runtime_connection() as conn:
            result = await schedule(conn, "A", "MGR01", date(2027, 1, 6))
            assert [a.location for a in result.appointments] == ["Midnight"]

    asyncio.run(check())


def test_all_directories_and_business_tables_enforce_tenant_scope():
    async def check():
        async with await runtime_connection() as conn:
            for table in (
                "tenants",
                "offices",
                "departments",
                "employees",
                "assignments",
                "accounts",
                "role_grants",
                "appointments",
                "onboarding_tasks",
            ):
                key = "id" if table == "tenants" else "tenant_id"
                query = psycopg.sql.SQL("SELECT DISTINCT {} FROM {}").format(
                    psycopg.sql.Identifier(key), psycopg.sql.Identifier(table)
                )
                assert await (await conn.execute(query)).fetchall() == []
                for company in ("A", "B"):
                    tenant = fixture_id(company)
                    async with tenant_transaction(conn, tenant):
                        cursor = await conn.execute(query)
                        assert await cursor.fetchall() == [(tenant,)]

    asyncio.run(check())
