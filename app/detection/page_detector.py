from app.detection.utils import detect_by_pattern


def detect_line(item: dict) -> list[dict]:
    return detect_by_pattern(item.get("text"))


CONTENT_DETECTORS = {
    "line": detect_line
}


def detect_page_content(item: dict) -> list[dict]:
    detector = CONTENT_DETECTORS.get(item.get("type"))

    if detector is None:
        return []

    return detector(item)


def detect_pages(doc_id: str, pages: list) -> list[dict]:
    findings = []
    for page in pages:
        for item in page.get("content", []):
            for finding in detect_page_content(item):
                findings.append({
                    **finding,
                    "source": "page",
                    "style": item.get("style"),
                    "doc_id": doc_id,
                    "page_id": page["page_id"],
                    "content_id": item["content_id"],
                    "status": "OPEN"
                })

    return findings
