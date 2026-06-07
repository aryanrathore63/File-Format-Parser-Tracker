from __future__ import annotations

import json
import re
from typing import Any, Dict, List, Tuple

from ..record import Record


def recover_json(file_bytes: bytes) -> Tuple[List[Any], List[Record]]:
    text = file_bytes.decode("utf-8", errors="replace")
    try:
        return [json.loads(text)], []
    except json.JSONDecodeError as exc:
        offset = exc.pos
        records: List[Record] = [
            Record(kind="error", source="json", offset=offset, reason=str(exc))
        ]
        objects: List[Any] = []
        for match in re.finditer(r"\{.*?\}|\[.*?\]", text[offset:], re.DOTALL):
            candidate = match.group(0)
            try:
                objects.append(json.loads(candidate))
            except Exception:
                continue
        return objects, records
