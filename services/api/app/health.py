import asyncio

import psycopg
from fastapi import APIRouter, Request, Response, status

from app.db.session import check_database

READINESS_TIMEOUT = 2
router = APIRouter(prefix="/health")


@router.get("/live")
async def live() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/ready", responses={503: {"description": "Database unavailable"}})
async def ready(request: Request, response: Response) -> dict[str, str]:
    response.headers["Cache-Control"] = "no-store"
    try:
        async with asyncio.timeout(READINESS_TIMEOUT):
            await check_database(request.app.state.settings)
    except (psycopg.Error, OSError):
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"status": "unavailable"}
    return {"status": "ready"}
