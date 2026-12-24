from datetime import datetime, timezone, timedelta
from app.config import UNUSED_DOCUMENT_DAYS


def detect_metadata(doc_id, metadata, findings=()):
    updated_at = metadata.get("updated_at")

    if not updated_at:
        return []

    updated_at = datetime.fromisoformat(
        updated_at.replace("Z", "+00:00")
    )

    threshold = datetime.now(timezone.utc) - timedelta(
        days=UNUSED_DOCUMENT_DAYS
    )

    if updated_at < threshold:
        count = sum(
            1 for finding in findings
            if finding.get("doc_id") == doc_id
            and finding.get("source") in ("page", "table")
        )
        message = f"Document not modified in {UNUSED_DOCUMENT_DAYS} days"
        if count:
            message += f" with {count} sensitive finding{'s' if count != 1 else ''}"
        return [{
            "type": "unused_document",
            "severity": "HIGH" if count else "LOW",
            "contains_sensitive_data": count > 0,
            "sensitive_findings_count": count,
            "source": "metadata",
            "doc_id": doc_id,
            "message": message,
            "status": "OPEN"
        }]

    return []
