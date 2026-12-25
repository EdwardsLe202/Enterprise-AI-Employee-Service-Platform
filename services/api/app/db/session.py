import psycopg

from app.core.config import Settings


async def check_database(settings: Settings) -> None:
    async with await psycopg.AsyncConnection.connect(
        host=settings.db_host,
        port=settings.db_port,
        dbname=settings.postgres_db,
        user=settings.postgres_user,
        password=settings.postgres_password.get_secret_value(),
        connect_timeout=2,
        autocommit=True,
    ) as connection:
        await connection.execute("SELECT 1")
