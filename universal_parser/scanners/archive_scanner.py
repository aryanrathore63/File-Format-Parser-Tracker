from __future__ import annotations

import io
import zipfile
from typing import Iterable

from ..record import Record


def scan_archive_security(file_bytes: bytes) -> Iterable[Record]:
    try:
        with zipfile.ZipFile(io.BytesIO(file_bytes)) as archive:
            for info in archive.infolist():
                if ".." in info.filename.replace("\\", "/"):
                    yield Record(
                        kind="warning",
                        source="zip",
                        severity="high",
                        reason="Archive contains a path traversal entry",
                        metadata={"entry": info.filename},
                    )
    except zipfile.BadZipFile:
        return []
