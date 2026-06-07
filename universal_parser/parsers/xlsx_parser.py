from __future__ import annotations

import io
from typing import Dict, Iterable, List, Optional

from openpyxl import load_workbook

from ..record import Record


def parse_xlsx(file_bytes: bytes, detection: Optional[Dict[str, object]] = None) -> List[Record]:
    try:
        file_bytes = file_bytes.lstrip(b"\xef\xbb\xbf")
        workbook = load_workbook(filename=io.BytesIO(file_bytes), data_only=True, read_only=True)
    except Exception as exc:
        return [Record(kind="error", source="xlsx", reason=str(exc))]

    records: List[Record] = []
    for sheet in workbook.worksheets:
        sheet_data: List[List[object | None]] = []
        max_columns = 0
        for row in sheet.iter_rows(values_only=True):
            row_values = [cell for cell in row]
            max_columns = max(max_columns, len(row_values))
            sheet_data.append(row_values)
        normalized_data = [list(row) + [None] * (max_columns - len(row)) for row in sheet_data]
        records.append(
            Record(
                kind="data",
                source="xlsx",
                sheet=sheet.title,
                content=normalized_data,
            )
        )
    return records
