from __future__ import annotations

import io
import zipfile
from typing import Iterable

from ..record import Record

MACRO_ENTRY = "vbaProject.bin"


def scan_office_security(file_bytes: bytes, format_name: str) -> Iterable[Record]:
    if format_name not in {"docx", "pptx", "xlsx", "zip"}:
        return []

    warnings = []
    try:
        with zipfile.ZipFile(io.BytesIO(file_bytes)) as archive:
            for entry in archive.namelist():
                if MACRO_ENTRY in entry:
                    warnings.append(
                        Record(
                            kind="warning",
                            source=format_name,
                            severity="high",
                            reason="Office document contains VBA macro payload",
                            metadata={"entry": entry},
                        )
                    )
                if ".." in entry.replace("\\", "/"):
                    warnings.append(
                        Record(
                            kind="warning",
                            source=format_name,
                            severity="high",
                            reason="Office archive contains path traversal entry",
                            metadata={"entry": entry},
                        )
                    )
    except zipfile.BadZipFile:
        return warnings

    return warnings
