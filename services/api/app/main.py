from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import load_settings
from app.health import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.settings = load_settings()
    yield


app = FastAPI(title="Employee API", lifespan=lifespan)
app.include_router(router)
