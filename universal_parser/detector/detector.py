from __future__ import annotations

import io
import re
import zipfile
from typing import Dict, Iterable, Optional

try:
    import magic
except ImportError:  # pragma: no cover
    magic = None

from .signatures import MAGIC_PATTERNS, OFFICE_MARKERS, TEXT_FORMATS


def _matches_magic(file_bytes: bytes, signature: bytes) -> bool:
    return file_bytes.startswith(signature)


def _contains_office_entry(file_bytes: bytes, entry: str) -> bool:
    try:
        with zipfile.ZipFile(io.BytesIO(file_bytes)) as archive:
            return entry in archive.namelist()
    except zipfile.BadZipFile:
        return False


def _has_bom(file_bytes: bytes) -> bool:
    return file_bytes.startswith(b"\xef\xbb\xbf")


def _is_text_format(file_bytes: bytes, patterns: Iterable[str]) -> bool:
    try:
        text = file_bytes.decode("utf-8", errors="ignore")
    except Exception:
        return False
    return any(marker in text for marker in patterns)


def _sample_text(file_bytes: bytes, length: int = 4096) -> str:
    return file_bytes[:length].decode("utf-8", errors="ignore")


def detect_format(file_bytes: bytes) -> Dict[str, Optional[object]]:
    """Detect the true format of raw bytes using magic signatures and internal structure."""
    detection: Dict[str, Optional[object]] = {
        "format": "unknown",
        "confidence": 0.0,
        "encrypted": False,
    }

    raw_bytes = file_bytes
    if _has_bom(raw_bytes):
        raw_bytes = raw_bytes[3:]

    if _matches_magic(raw_bytes, b"%PDF-"):
        detection.update({"format": "pdf", "confidence": 0.95})
        if b"/Encrypt" in raw_bytes[:4096] or b"/Encrypt" in raw_bytes:
            detection["encrypted"] = True
        return detection

    if _matches_magic(raw_bytes, b"PK\x03\x04"):
        for fmt, marker in OFFICE_MARKERS.items():
            if _contains_office_entry(file_bytes, marker):
                detection.update({"format": fmt, "confidence": 0.98})
                if b"vbaProject.bin" in file_bytes:
                    detection.setdefault("metadata", {})["macros"] = True
                if b"EncryptedPackage" in file_bytes or b"Encrypted" in file_bytes:
                    detection["encrypted"] = True
                return detection
        detection.update({"format": "zip", "confidence": 0.8})
        return detection

    if _matches_magic(file_bytes, b"\x89PNG\r\n\x1a\n"):
        return {"format": "png", "confidence": 0.99, "encrypted": False}

    if _matches_magic(file_bytes, b"\xff\xd8\xff"):
        return {"format": "jpg", "confidence": 0.99, "encrypted": False}

    sample = _sample_text(file_bytes)
    if sample.lstrip().startswith("<?xml") or sample.lstrip().startswith("<"):  # XML or HTML-based
        return {"format": "xml", "confidence": 0.88, "encrypted": False}

    if _is_text_format(file_bytes, TEXT_FORMATS["toml"]):
        if "[" in sample and "=" in sample:
            return {"format": "toml", "confidence": 0.82, "encrypted": False}

    if _is_text_format(file_bytes, TEXT_FORMATS["yaml"]):
        return {"format": "yaml", "confidence": 0.80, "encrypted": False}

    for delimiter in [",", "\t"]:
        if delimiter in sample and "\n" in sample:
            return {"format": "csv" if delimiter == "," else "tsv", "confidence": 0.75, "encrypted": False}

    if file_bytes.strip() == b"":
        return {"format": "unknown", "confidence": 0.0, "encrypted": False}

    if magic is not None:
        try:
            mime_type = magic.from_buffer(file_bytes, mime=True)
            if mime_type == "application/pdf":
                return {"format": "pdf", "confidence": 0.9, "encrypted": False}
            if mime_type in {"application/vnd.openxmlformats-officedocument.wordprocessingml.document", "application/zip"}:
                for fmt, marker in OFFICE_MARKERS.items():
                    if _contains_office_entry(raw_bytes, marker):
                        return {"format": fmt, "confidence": 0.9, "encrypted": False}
            if mime_type in {"image/png", "image/jpeg"}:
                return {"format": "png" if mime_type == "image/png" else "jpg", "confidence": 0.9, "encrypted": False}
        except Exception:
            pass

    return detection
