from app.detection.patterns import PATTERNS, SENSITIVE_COLUMNS
from app.detection.utils import detect_by_pattern, is_valid_value


def detect_cell(cell: dict) -> list[dict]:
    value = cell.get("value")
    if not is_valid_value(value) or value == [] or value == {}:
        return []

    label = (cell.get("column_name") or "").casefold()
    label = " ".join(label.replace("_", " ").replace("-", " ").split())
    kind = SENSITIVE_COLUMNS.get(label)
    if kind:
        # One full-cell replacement takes precedence over partial matches.
        return [{
            "type": kind,
            "severity": PATTERNS[kind]["severity"],
            "message": f"Sensitive value in {cell['column_name'].strip()} column",
            "redacted_text": "[REDACTED]",
        }]

    return detect_by_pattern(value)


def detect_tables(doc_id: str, tables: list) -> list[dict]:
    findings = []
    for table in tables:
        for row in table.get("rows", []):
            for cell in row.get("cells", []):
                for finding in detect_cell(cell):
                    findings.append({
                        **finding,
                        "source": "table",
                        "doc_id": doc_id,
                        "table_id": table["table_id"],
                        "row_id": row["row_id"],
                        "column_id": cell["column_id"],
                        "status": "OPEN",
                    })
    return findings
