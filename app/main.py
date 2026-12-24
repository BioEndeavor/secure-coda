
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.routes.dashboard import STATIC_DIR, router as dashboard_router
from contextlib import asynccontextmanager
from app.routes.findings import router as findings_router
from app.routes.scan import router as scans_router
from app.routes.documents import router as documents_router
from app.routes.remediation import router as remediation_router

from app.scheduler import start_scheduler, stop_scheduler

import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    start_scheduler()
    try:
        yield
    finally:
        stop_scheduler()

app = FastAPI(title="SecureCoda", lifespan=lifespan)

app.include_router(documents_router)
app.include_router(scans_router)
app.include_router(findings_router)
app.include_router(remediation_router)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.include_router(dashboard_router)
