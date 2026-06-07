from __future__ import annotations

import io
from typing import Dict, Iterable, List, Optional

from PIL import Image
import pytesseract

from ..record import Record


def parse_image(file_bytes: bytes, detection: Optional[Dict[str, object]] = None) -> List[Record]:
    try:
        image = Image.open(io.BytesIO(file_bytes))
        text = pytesseract.image_to_string(image)
        return [
            Record(
                kind="data",
                source="image",
                content=text.strip(),
            )
        ]
    except Exception as exc:
        return [Record(kind="error", source="image", reason=str(exc))]
