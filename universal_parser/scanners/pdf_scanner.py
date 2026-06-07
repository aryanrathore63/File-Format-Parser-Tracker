from __future__ import annotations

import re
from typing import Iterable

from ..record import Record

PDF_JS_PATTERNS = [b"/JavaScript", b"/OpenAction", b"/Launch"]


def scan_pdf_security(file_bytes: bytes) -> Iterable[Record]:
    if b"%PDF-" not in file_bytes[:16]:
        return []

    warnings = []
    for pattern in PDF_JS_PATTERNS:
        if pattern in file_bytes:
            warnings.append(
                Record(
                    kind="warning",
                    source="pdf",
                    severity="high",
                    reason="PDF document contains embedded JavaScript or launch action",
                    metadata={"pattern": pattern.decode("latin1", errors="ignore")},
                )
            )

    if b"/Encrypt" in file_bytes[:4096] or b"/Encrypt" in file_bytes:
        warnings.append(
            Record(
                kind="warning",
                source="pdf",
                severity="high",
                reason="PDF appears encrypted or password protected",
                metadata={"encrypted": True},
            )
        )

    return warnings
