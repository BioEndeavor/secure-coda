from app.clients.coda_client import CodaClient
from app.services.normalizer import (
    normalize_document,
    normalize_table,
    normalize_rows,
    normalize_page,
    normalize_page_content
)
from app.detection.detector import detect_document

client = CodaClient()

async def fetch_document_pages(doc_id: str):
    pages = await client.get_pages(doc_id)
    result = []

    for page in pages.get("items", []):
        data = normalize_page(page)

        content = await client.get_page_content(
            doc_id, page["id"]
        )

        data["content"] = normalize_page_content(content)

        result.append(data)
    return result


async def fetch_document_tables(doc_id: str):
    tables = await client.get_tables(doc_id)
    result = []

    for table in tables.get("items", []):
        table_id = table["id"]

        columns = await client.get_columns(doc_id, table_id)
        rows = await client.get_rows(doc_id, table_id)

        data = normalize_table(table)
        data["rows"] = normalize_rows(rows, columns)

        result.append(data)

    return result


async def fetch_document_data(doc: dict):
    data = normalize_document(doc)
    doc_id = doc["id"]
    
    data["pages"] = await fetch_document_pages(doc_id)
    data["tables"] = await fetch_document_tables(doc_id)
    
    return data


async def scan_documents():
    documents = await client.get_documents()
    result = []

    for doc in documents.get("items", []):
        result.append(await fetch_document_data(doc))

    return result

async def run_scan():
    documents = await scan_documents()
    findings = []

    for document in documents:
        findings.extend(detect_document(document))

    return findings