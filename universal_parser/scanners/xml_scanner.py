from __future__ import annotations

import re
from typing import Dict, Iterable

from defusedxml import ElementTree
from defusedxml.common import DefusedXmlException

from ..record import Record

XXE_PATTERNS = ["<!DOCTYPE", "SYSTEM", "PUBLIC", "ENTITY"]
BILLION_LAUGHS_PATTERNS = ["<!ENTITY laugh", "&laugh;", "<!ENTITY a"]


def scan_xml_security(file_bytes: bytes, detection: Dict[str, object]) -> Iterable[Record]:
    if detection.get("format") != "xml":
        return []

    warnings = []
    text = file_bytes.decode("utf-8", errors="ignore")
    if any(token in text for token in XXE_PATTERNS):
        warnings.append(
            Record(
                kind="warning",
                source="xml",
                severity="high",
                reason="Potential XML external entity (XXE) declarations detected",
                metadata={"snippet": text[:256]},
            )
        )
    if any(token in text for token in BILLION_LAUGHS_PATTERNS):
        warnings.append(
            Record(
                kind="warning",
                source="xml",
                severity="high",
                reason="Potential Billion Laughs entity expansion attack detected",
                metadata={"snippet": text[:256]},
            )
        )

    try:
        ElementTree.fromstring(file_bytes)
    except DefusedXmlException as exc:
        warnings.append(
            Record(
                kind="warning",
                source="xml",
                severity="high",
                reason="Unsafe XML content blocked by secure parser",
                metadata={"error": str(exc)},
            )
        )
    except Exception:
        pass

    return warnings
