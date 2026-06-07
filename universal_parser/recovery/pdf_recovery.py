from __future__ import annotations

from typing import Iterable, List

from ..record import Record


def recover_pdf_page(page_number: int, error: Exception) -> Record:
    return Record(
        kind="error",
        source="pdf",
        page=page_number,
        reason=f"Failed to recover PDF page {page_number}: {error}",
    )


def recover_pdf(file_bytes: bytes) -> List[Record]:
    return [Record(kind="error", source="pdf", reason="PDF recovery is not available for this document")]
