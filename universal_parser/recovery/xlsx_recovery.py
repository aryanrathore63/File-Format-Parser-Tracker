from __future__ import annotations

import io
from typing import List

from openpyxl import load_workbook
from openpyxl.utils.exceptions import InvalidFileException

from ..record import Record


def recover_xlsx(file_bytes: bytes) -> List[Record]:
    try:
        workbook = load_workbook(filename=io.BytesIO(file_bytes), data_only=True, read_only=True)
    except Exception as exc:
        return [Record(kind="error", source="xlsx", reason=f"Could not load workbook: {exc}")]

    records: List[Record] = []
    for sheet in workbook.worksheets:
        try:
            content = [[cell for cell in row] for row in sheet.iter_rows(values_only=True)]
            records.append(Record(kind="data", source="xlsx", sheet=sheet.title, content=content))
        except Exception as exc:
            records.append(Record(kind="error", source="xlsx", sheet=sheet.title, reason=str(exc)))
    return records
