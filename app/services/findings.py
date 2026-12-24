from datetime import datetime, timezone

_findings = []
_last_scan_at = None


def save_findings(findings):
    global _findings, _last_scan_at

    _findings = findings
    _last_scan_at = datetime.now(timezone.utc).isoformat()


def get_findings():
    return {
        "total_findings": len(_findings),
        "findings": _findings,
        "last_scan_at": _last_scan_at
    }