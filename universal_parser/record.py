from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Optional


@dataclass(frozen=True)
class Record:
    kind: str
    source: str = "unknown"
    content: Any = None
    offset: Optional[int] = None
    page: Optional[int] = None
    sheet: Optional[str] = None
    slide: Optional[int] = None
    severity: Optional[str] = None
    reason: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
