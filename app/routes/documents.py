from fastapi import APIRouter
from app.clients.coda_client import CodaClient
from app.services.scanner import scan_documents 

router = APIRouter(prefix="/documents", tags=["Documents"])

coda_client = CodaClient()


@router.get("")
async def get_documents():
    return await coda_client.get_documents()


@router.get("/{doc_id}/pages")
async def get_pages(doc_id: str):
    return await coda_client.get_pages(doc_id)


@router.get("/{doc_id}/tables")
async def get_tables(doc_id: str):
    return await coda_client.get_tables(doc_id)


@router.get("/{doc_id}/tables/{table_id}/rows")
async def get_rows(doc_id: str, table_id: str):
    return await coda_client.get_rows(doc_id, table_id)

from app.services.scanner import scan_documents


@router.get("/scan")
async def scan():
    return await scan_documents()