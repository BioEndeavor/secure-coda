import logging
from datetime import datetime, timezone
from app.services.findings import save_findings
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from app.services.scanner import run_scan
from app.config import SCAN_INTERVAL_SECONDS

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()

# One scheduler and dashboard per Uvicorn process.
DASHBOARD_FIELDS = ("type", "severity", "source", "message", "status")
_latest = {"state": "waiting", "completed_at": None, "findings": None}


def latest_scheduled_scan():
    return _latest


async def scheduled_scan():
    global _latest
    _latest = {**_latest, "state": "running"}
    try:
        logger.info("Scheduled scan started")

        findings = await run_scan()
        _latest = {
            "state": "completed",
            "completed_at": datetime.now(timezone.utc),
            "findings": [
                {key: item.get(key) for key in DASHBOARD_FIELDS}
                for item in findings
            ],
        }
        save_findings(findings)

        logger.info(
            "Scan completed. Findings: %s",
            len(findings)
        )

    except Exception:
        _latest = {**_latest, "state": "failed"}
        logger.error("Scheduled scan failed")


def start_scheduler():
    scheduler.add_job(
        scheduled_scan,
        trigger="interval",
        seconds=SCAN_INTERVAL_SECONDS,
        id="document_scan",
        replace_existing=True,
        max_instances=1,
        coalesce=True
    )

    scheduler.start()


def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)