from fastapi import APIRouter, Response
from app.scheduler import latest_scheduled_scan
from app.services.findings import get_findings

router = APIRouter(
    prefix="/findings",
    tags=["Findings"]
)


@router.get("")
async def list_findings(response: Response):
    response.headers["Cache-Control"] = "no-store"
    return {**get_findings(), "state": latest_scheduled_scan()["state"]}
