from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional

import yaml

from ..record import Record


def parse_yaml(file_bytes: bytes, detection: Optional[Dict[str, object]] = None) -> List[Record]:
    try:
        content = yaml.safe_load(file_bytes.decode("utf-8", errors="replace"))
        return [Record(kind="data", source="yaml", content=content)]
    except Exception as exc:
        return [Record(kind="error", source="yaml", reason=str(exc))]
