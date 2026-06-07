from __future__ import annotations

import io
from typing import Dict, Iterable, List, Optional, Tuple

import fitz

from ..concurrency.worker_pool import process_in_order
from ..record import Record


def _extract_page(page_number: int, file_bytes: bytes) -> str | Exception:
    try:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        page = doc.load_page(page_number)
        text = page.get_text("text")
        return text
    except Exception as exc:
        return exc


def parse_pdf(file_bytes: bytes, detection: Optional[Dict[str, object]] = None) -> List[Record]:
    records: List[Record] = []
    try:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
    except Exception as exc:
        return [Record(kind="error", source="pdf", reason=str(exc))]

    page_count = doc.page_count
    tasks = ((page_number, file_bytes) for page_number in range(page_count))
    for page_number, result in process_in_order(tasks, _extract_page):
        if isinstance(result, Exception):
            records.append(
                Record(
                    kind="error",
                    source="pdf",
                    page=page_number + 1,
                    reason=f"Failed to parse page {page_number + 1}: {result}",
                )
            )
        else:
            records.append(
                Record(
                    kind="data",
                    source="pdf",
                    page=page_number + 1,
                    content=result.strip(),
                    metadata={"page_count": page_count},
                )
            )
    return records
