from fastapi import APIRouter, Response
from app.scheduler import latest_scheduled_scan
from app.services.scanner import run_scan

router = APIRouter(prefix="/scan", tags=["Scan"])


@router.get("")
async def trigger_scan():
    findings = await run_scan()

    return {
        "total_findings": len(findings),
        "findings": findings
    }


@router.get("/latest")
async def latest_scan(response: Response):
    """Return the latest scheduled results without triggering a scan."""
    response.headers["Cache-Control"] = "no-store"
    return latest_scheduled_scan()
