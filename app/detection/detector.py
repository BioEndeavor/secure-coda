from app.detection.page_detector import detect_pages
from app.detection.table_detector import detect_tables
from app.detection.metadata_detector import detect_metadata


DETECTORS = {
    "pages": detect_pages,
    "tables": detect_tables,
}


def detect_document(document: dict) -> list[dict]:
    findings = []
    doc_id = document.get("doc_id")
    if not doc_id:
        return findings
    for key, detector in DETECTORS.items():
        findings.extend(detector(doc_id, document.get(key, [])))

    # Evaluate metadata after both content detectors have finished.
    findings.extend(detect_metadata(doc_id, document, findings))
    return findings
