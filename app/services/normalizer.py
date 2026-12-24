def normalize_document(doc: dict) -> dict:
    return {
        "doc_id": doc["id"],
        "name": doc.get("name"),
        "href": doc.get("href"),
        "browser_link": doc.get("browserLink"),
        "created_at": doc.get("createdAt"),
        "updated_at": doc.get("updatedAt"),
        "is_published": doc.get("isPublished")
    }


def normalize_page(page: dict) -> dict:
    return {
        "page_id": page["id"],
        "name": page.get("name"),
        "href": page.get("href"),
        "browser_link": page.get("browserLink")
    }

def normalize_page_content(content: dict) -> list[dict]:
    result = []

    for item in content.get("items", []):
        item_content = item.get("itemContent", {})

        result.append({
            "content_id": item["id"],
            "type": item.get("type"),
            "style": item_content.get("style"),
            "format": item_content.get("format"),
            "text": item_content.get("content"),
            "line_level": item_content.get("lineLevel")
        })

    return result


def normalize_table(table: dict) -> dict:
    return {
        "table_id": table["id"],
        "name": table.get("name"),
        "href": table.get("href"),
        "browser_link": table.get("browserLink")
    }


def normalize_rows(rows: dict, columns: dict) -> list:
    column_map = {
        col["id"]: col["name"]
        for col in columns.get("items", [])
    }

    normalized_rows = []

    for row in rows.get("items", []):
        cells = []

        for col_id, value in row.get("values", {}).items():
            cells.append({
                "column_id": col_id,
                "column_name": column_map.get(col_id, col_id),
                "value": value
            })

        normalized_rows.append({
            "row_id": row["id"],
            "cells": cells
        })

    return normalized_rows

