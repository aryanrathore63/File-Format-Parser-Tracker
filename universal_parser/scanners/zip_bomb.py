from __future__ import annotations

import io
import zipfile
from typing import Iterable, Iterator

from ..record import Record

MAX_DEPTH = 5
MAX_EXPANSION = 100.0
MAX_TOTAL_UNCOMPRESSED = 500 * 1024 * 1024


def _inspect_zip(file_bytes: bytes, depth: int = 1, parent_path: str = "") -> Iterator[Record]:
    try:
        with zipfile.ZipFile(io.BytesIO(file_bytes)) as archive:
            total_uncompressed = 0
            for info in archive.infolist():
                if info.file_size is None:
                    continue
                total_uncompressed += info.file_size
                if info.file_size > MAX_EXPANSION * max(info.compress_size, 1):
                    yield Record(
                        kind="warning",
                        source="zip",
                        severity="high",
                        reason="Compression ratio exceeds safe threshold",
                        metadata={
                            "entry": info.filename,
                            "ratio": round(info.file_size / max(info.compress_size, 1), 1),
                        },
                    )
                if ".." in info.filename.replace("\\", "/"):
                    yield Record(
                        kind="warning",
                        source="zip",
                        severity="high",
                        reason="Zip archive contains path traversal entries",
                        metadata={"entry": info.filename},
                    )
                if info.filename.lower().endswith(".zip"):
                    if depth >= MAX_DEPTH:
                        yield Record(
                            kind="warning",
                            source="zip",
                            severity="high",
                            reason="Zip archive nested depth exceeds safe limit",
                            metadata={"entry": info.filename, "depth": depth + 1},
                        )
                    else:
                        try:
                            nested_bytes = archive.read(info)
                            yield from _inspect_zip(nested_bytes, depth + 1, parent_path + info.filename + "/")
                        except Exception:
                            yield Record(
                                kind="warning",
                                source="zip",
                                severity="medium",
                                reason="Nested archive could not be read",
                                metadata={"entry": info.filename},
                            )
            if total_uncompressed > MAX_TOTAL_UNCOMPRESSED:
                yield Record(
                    kind="warning",
                    source="zip",
                    severity="high",
                    reason="Archive uncompressed size exceeds safe limit",
                    metadata={"total_uncompressed": total_uncompressed},
                )
    except zipfile.BadZipFile:
        return


def scan_zip_bomb(file_bytes: bytes) -> Iterable[Record]:
    return list(_inspect_zip(file_bytes))
