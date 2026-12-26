"""Personal schedule reads for a trusted identity. No user-supplied target profile."""

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from uuid import UUID
from zoneinfo import ZoneInfo

from psycopg import AsyncConnection
from psycopg.rows import class_row

from app.db.session import tenant_transaction
from app.modules.employees.repository import Profile, get_profile


@dataclass(frozen=True)
class Appointment:
    id: UUID
    kind: str
    starts_at: datetime
    ends_at: datetime
    location: str
    manager: str | None
    version: int


@dataclass(frozen=True)
class Schedule:
    profile: Profile
    appointments: list[Appointment]


async def read_my_schedule(
    conn: AsyncConnection, *, tenant_id: UUID, actor_id: UUID, day: date
) -> Schedule | None:
    """The caller supplies the tenant and actor from the same trusted session."""
    async with tenant_transaction(conn, tenant_id):
        return await schedule_in_scope(conn, tenant_id=tenant_id, actor_id=actor_id, day=day)


async def schedule_in_scope(
    conn: AsyncConnection, *, tenant_id: UUID, actor_id: UUID, day: date
) -> Schedule | None:
    """Use the caller's open tenant transaction to retain session locks through the read."""
    profile = await get_profile(conn, tenant_id, actor_id)
    if profile is None:
        return None

    midnight = datetime.combine(day, time.min, ZoneInfo(profile.timezone))
    async with conn.cursor(row_factory=class_row(Appointment)) as cursor:
        await cursor.execute(
            """
            SELECT a.id, a.kind, a.starts_at, a.ends_at, a.location,
                   m.display_name AS manager, a.version
            FROM appointments a
            LEFT JOIN assignments x
                ON (x.tenant_id, x.employee_id) = (a.tenant_id, a.employee_id)
               AND x.valid_from_at <= a.starts_at
               AND (x.valid_to_at IS NULL OR a.starts_at < x.valid_to_at)
            LEFT JOIN employees m ON (m.tenant_id, m.id) = (x.tenant_id, x.manager_id)
            WHERE a.tenant_id = %s AND a.employee_id = %s
              AND a.cancelled_at IS NULL AND a.starts_at >= %s AND a.starts_at < %s
            ORDER BY a.starts_at, a.id
            """,
            (tenant_id, actor_id, midnight, midnight + timedelta(days=1)),
        )
        return Schedule(profile, await cursor.fetchall())
