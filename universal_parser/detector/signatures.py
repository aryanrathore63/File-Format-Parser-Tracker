from __future__ import annotations

from typing import Dict, Sequence

MAGIC_PATTERNS: Dict[str, Sequence[bytes]] = {
    "pdf": [b"%PDF-"],
    "zip": [b"PK\x03\x04", b"PK\x05\x06", b"PK\x07\x08"],
    "png": [b"\x89PNG\r\n\x1a\n"],
    "jpg": [b"\xff\xd8\xff"],
    "xml": [b"<?xml", b"<html", b"<rss", b"<feed"],
}

TEXT_FORMATS: Dict[str, Sequence[str]] = {
    "yaml": ["---", ": ", "- ", "#"],
    "toml": ["=", "[", "]", "#"],
    "csv": [","],
    "tsv": ["\t"],
}

OFFICE_MARKERS: Dict[str, str] = {
    "docx": "word/document.xml",
    "xlsx": "xl/workbook.xml",
    "pptx": "ppt/presentation.xml",
}
