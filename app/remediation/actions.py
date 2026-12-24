from html import escape
from fastapi import HTTPException
from app.clients.coda_client import CodaClient

client = CodaClient()

STYLE_MAP = {
    "paragraph": "p",
    "h1": "h1",
    "h2": "h2",
    "h3": "h3",
    "code": "pre"
}


async def redact_page_content(
    doc_id,
    page_id,
    content_id,
    redacted_text,
    style="paragraph"
):
    if not content_id:
        raise HTTPException(400, "Content ID required")

    tag = STYLE_MAP.get(style)

    if not tag:
        raise HTTPException(400, "Unsupported content style")

    content = f"<{tag}>{escape(redacted_text)}</{tag}>"

    response = await client.update_page_content(
        doc_id,
        page_id,
        content_id,
        content
    )

    return {
        "status": "PENDING",
        "request_id": response.get("requestId")
    }

async def redact_table_cell(doc_id, table_id, row_id, column_id, redacted_text):
    if not all(value.strip() for value in (doc_id, table_id, row_id, column_id)):
        raise HTTPException(400, "Document, table, row and column IDs required")
    if "[REDACTED]" not in redacted_text:
        raise HTTPException(400, "Expected a redacted cell value")

    response = await client.update_table_cell(
        doc_id, table_id, row_id, column_id, redacted_text
    )
    return {
        "status": "PENDING",
        "request_id": response.get("requestId")
    }


async def delete_document(doc_id: str):
    response = await client.delete_document(doc_id)

    return {
        "status": "PENDING",
        "request_id": response.get("requestId")
    }