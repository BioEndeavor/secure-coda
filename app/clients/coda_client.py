# Create the coda client required for the API routes to interact with the Coda API. This client will handle all the HTTP requests to the Coda API endpoints.
import httpx
from fastapi import HTTPException
from app.config import CODA_API_TOKEN, CODA_BASE_URL

class CodaClient:

    def __init__(self, token: str = CODA_API_TOKEN):
        self.base_url = CODA_BASE_URL
        self.headers = {
            "Authorization": f"Bearer {token}"
        }

    async def _request(self, method: str, endpoint: str, **kwargs):
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.request(
                method,
                f"{self.base_url}{endpoint}",
                headers=self.headers,
                **kwargs
            )

            if response.status_code == 401:
                raise HTTPException(
                    status_code=502,
                    detail="Coda rejected the API token. Check CODA_API_TOKEN.",
                )
            response.raise_for_status()
            return response.json()

    async def get_documents(self):
        return await self._request("GET", "/docs")

    async def get_pages(self, doc_id: str):
        return await self._request(
            "GET", f"/docs/{doc_id}/pages"
        )

    async def get_page_content(self, doc_id: str, page_id: str):
        return await self._request(
            "GET",
            f"/docs/{doc_id}/pages/{page_id}/content"
        )

    async def get_columns(self, doc_id: str, table_id: str):
        return await self._request(
            "GET",
            f"/docs/{doc_id}/tables/{table_id}/columns"
        )

    async def get_tables(self, doc_id: str):
        return await self._request(
            "GET", f"/docs/{doc_id}/tables"
        )

    async def get_rows(self, doc_id: str, table_id: str):
        return await self._request(
            "GET", f"/docs/{doc_id}/tables/{table_id}/rows"
        )


    async def update_page_content(
        self, doc_id, page_id, content_id, content
    ):
        payload = {
            "contentUpdate": {
                "insertionMode": "replace",
                "elementId": content_id,
                "canvasContent": {
                    "format": "html",
                    "content": content
                }
            }
        }

        return await self._request(
            "PUT",
            f"/docs/{doc_id}/pages/{page_id}",
            json=payload
        )

    async def update_table_cell(self, doc_id, table_id, row_id, column_id, value):
        return await self._request(
            "PUT",
            f"/docs/{doc_id}/tables/{table_id}/rows/{row_id}",
            json={"row": {"cells": [{"column": column_id, "value": value}]}},
        )

    async def delete_document(self, doc_id: str):
        return await self._request(
            "DELETE", f"/docs/{doc_id}"
        )