from dataclasses import dataclass
from uuid import UUID

from psycopg import AsyncConnection


@dataclass(frozen=True)
class Profile:
    display_name: str
    timezone: str


async def get_profile(conn: AsyncConnection, tenant_id: UUID, employee_id: UUID) -> Profile | None:
    cursor = await conn.execute(
        """
        SELECT e.display_name, o.timezone
        FROM employees e
        JOIN offices o ON (o.tenant_id, o.id) = (e.tenant_id, e.office_id)
        WHERE e.tenant_id = %s AND e.id = %s
        """,
        (tenant_id, employee_id),
    )
    row = await cursor.fetchone()
    return Profile(*row) if row else None
