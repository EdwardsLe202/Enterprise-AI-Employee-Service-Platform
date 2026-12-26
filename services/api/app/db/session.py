from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from uuid import UUID

import psycopg
from psycopg.pq import TransactionStatus

from app.core.config import Settings


async def connect(settings: Settings) -> psycopg.AsyncConnection:
    return await psycopg.AsyncConnection.connect(
        host=settings.db_host,
        port=settings.db_port,
        dbname=settings.postgres_db,
        user=settings.postgres_user,
        password=settings.postgres_password.get_secret_value(),
        connect_timeout=2,
        autocommit=True,
    )


async def check_database(settings: Settings) -> None:
    async with await connect(settings) as connection:
        await connection.execute("SELECT 1")


@asynccontextmanager
async def tenant_transaction(conn: psycopg.AsyncConnection, tenant_id: UUID) -> AsyncIterator[None]:
    """Set trusted tenant context for one top-level transaction only."""
    if conn.info.transaction_status != TransactionStatus.IDLE:
        raise RuntimeError("Tenant context requires a new transaction")
    async with conn.transaction():
        await conn.execute("SELECT set_config('app.tenant_id', %s, true)", (str(tenant_id),))
        yield
