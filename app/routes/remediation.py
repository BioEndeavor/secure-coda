from fastapi import APIRouter
from pydantic import BaseModel
from app.remediation.actions import redact_page_content, redact_table_cell, delete_document

router = APIRouter(
    prefix="/remediate",
    tags=["Remediation"]
)


class PageRedactionRequest(BaseModel):
    doc_id: str
    page_id: str
    content_id: str
    redacted_text: str
    style: str


@router.post("/page")
async def redact_page(request: PageRedactionRequest):
    return await redact_page_content(
        doc_id=request.doc_id,
        page_id=request.page_id,
        content_id=request.content_id,
        redacted_text=request.redacted_text,
        style=request.style
    )


class TableRedactionRequest(BaseModel):
    doc_id: str
    table_id: str
    row_id: str
    column_id: str
    redacted_text: str


@router.post("/table")
async def redact_table(request: TableRedactionRequest):
    return await redact_table_cell(
        doc_id=request.doc_id,
        table_id=request.table_id,
        row_id=request.row_id,
        column_id=request.column_id,
        redacted_text=request.redacted_text,
    )



@router.delete("/document/{doc_id}")
async def remove_document(doc_id: str):
    return await delete_document(doc_id)