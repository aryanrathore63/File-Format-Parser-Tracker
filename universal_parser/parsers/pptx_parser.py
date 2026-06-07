from __future__ import annotations

import io
from typing import Dict, Iterable, List, Optional

from pptx import Presentation

from ..record import Record


def parse_pptx(file_bytes: bytes, detection: Optional[Dict[str, object]] = None) -> List[Record]:
    try:
        file_bytes = file_bytes.lstrip(b"\xef\xbb\xbf")
        presentation = Presentation(io.BytesIO(file_bytes))
        records: List[Record] = []
        for index, slide in enumerate(presentation.slides, start=1):
            shapes = []
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    content = shape.text.strip()
                    if content:
                        shapes.append(content)
            records.append(
                Record(
                    kind="data",
                    source="pptx",
                    slide=index,
                    content={"text_blocks": shapes},
                )
            )
        return records
    except Exception as exc:
        return [Record(kind="error", source="pptx", reason=str(exc))]
