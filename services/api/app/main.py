from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from app.core.config import load_settings
from app.health import router
from app.infrastructure.storage import storage
from app.modules.auth.issuance import InvalidInvitation, reject_invitation
from app.modules.auth.issuance import router as issuance_router
from app.modules.auth.local import router as local_router
from app.modules.auth.router import invalid_payload, private_requests
from app.modules.auth.router import router as auth_router
from app.modules.documents.originals import Originals
from app.modules.documents.router import router as documents_router
from app.modules.employees.hr import router as employees_router
from app.modules.employees.transfers import router as transfer_router
from app.modules.onboarding.access import Rejected, reject
from app.modules.onboarding.appointments import router as appointments_router
from app.modules.onboarding.manager import router as manager_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.settings = load_settings()
    app.state.originals = Originals(storage(app.state.settings))
    try:
        yield
    finally:
        app.state.originals.storage.close()


app = FastAPI(title="Employee API", lifespan=lifespan)
app.include_router(router)
app.middleware("http")(private_requests)
app.add_exception_handler(RequestValidationError, invalid_payload)
app.include_router(auth_router)
app.include_router(local_router)
app.add_exception_handler(InvalidInvitation, reject_invitation)
app.include_router(issuance_router)
app.add_exception_handler(Rejected, reject)
app.include_router(employees_router)
app.include_router(appointments_router)
app.include_router(manager_router)
app.include_router(transfer_router)
app.include_router(documents_router)
