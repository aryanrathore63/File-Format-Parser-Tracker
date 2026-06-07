from __future__ import annotations

from typing import Any, Dict, List, Optional

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover
    import tomli as tomllib

from ..record import Record


def parse_toml(file_bytes: bytes, detection: Optional[Dict[str, object]] = None) -> List[Record]:
    try:
        content = tomllib.loads(file_bytes.decode("utf-8", errors="replace"))
        return [Record(kind="data", source="toml", content=content)]
    except Exception as exc:
        return [Record(kind="error", source="toml", reason=str(exc))]
