from __future__ import annotations

import io
from typing import Dict, Iterable, List, Optional

from docx import Document

from ..record import Record


def parse_docx(file_bytes: bytes, detection: Optional[Dict[str, object]] = None) -> List[Record]:
    try:
        file_bytes = file_bytes.lstrip(b"\xef\xbb\xbf")
        document = Document(io.BytesIO(file_bytes))
        paragraphs = [paragraph.text for paragraph in document.paragraphs if paragraph.text.strip()]
        return [
            Record(
                kind="data",
                source="docx",
                content={"paragraphs": paragraphs},
            )
        ]
    except Exception as exc:
        return [Record(kind="error", source="docx", reason=str(exc))]
