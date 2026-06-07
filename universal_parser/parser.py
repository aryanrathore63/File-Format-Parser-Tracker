from __future__ import annotations

import logging
from typing import Any, Dict, Iterable, List

from .detector.detector import detect_format
from .exceptions import DetectionError, ParseError
from .record import Record
from .scanners.archive_scanner import scan_archive_security
from .scanners.office_scanner import scan_office_security
from .scanners.pdf_scanner import scan_pdf_security
from .scanners.xml_scanner import scan_xml_security
from .parsers.csv_parser import parse_csv
from .parsers.docx_parser import parse_docx
from .parsers.image_parser import parse_image
from .parsers.pdf_parser import parse_pdf
from .parsers.pptx_parser import parse_pptx
from .parsers.xlsx_parser import parse_xlsx
from .parsers.xml_parser import parse_xml
from .parsers.yaml_parser import parse_yaml
from .parsers.toml_parser import parse_toml
from .scanners.zip_bomb import scan_zip_bomb

logger = logging.getLogger(__name__)

SUPPORTED_FORMATS = {
    "pdf": parse_pdf,
    "docx": parse_docx,
    "xlsx": parse_xlsx,
    "pptx": parse_pptx,
    "csv": parse_csv,
    "tsv": parse_csv,
    "xml": parse_xml,
    "yaml": parse_yaml,
    "yml": parse_yaml,
    "toml": parse_toml,
    "png": parse_image,
    "jpg": parse_image,
    "jpeg": parse_image,
    "zip": None,
}


def _safe_records(records: Iterable[Record]) -> List[Record]:
    return [record for record in records if isinstance(record, Record)]


def _error_record(source: str, reason: str, offset: int | None = None, severity: str | None = None, metadata: Dict[str, Any] | None = None) -> Record:
    return Record(
        kind="error",
        source=source,
        reason=reason,
        offset=offset,
        severity=severity,
        metadata=metadata or {},
    )


def parse(file_bytes: bytes) -> List[Record]:
    """Parse raw bytes and return a deterministic stream of Record objects."""
    records: List[Record] = []

    try:
        security_records = scan_archive_security(file_bytes)
        records.extend(security_records)

        detection = detect_format(file_bytes)
        format_name = detection.get("format", "unknown")
        encrypted = detection.get("encrypted", False)
        confidence = detection.get("confidence", 0.0)

        if encrypted:
            records.append(
                _error_record(
                    source=format_name,
                    reason="Encrypted or password-protected file detected",
                    metadata={"confidence": confidence},
                )
            )
            return records

        for scan in scan_zip_bomb(file_bytes):
            records.append(scan)

        records.extend(_safe_records(scan_pdf_security(file_bytes)))
        records.extend(_safe_records(scan_xml_security(file_bytes, detection)))
        records.extend(_safe_records(scan_office_security(file_bytes, format_name)))

        parser = SUPPORTED_FORMATS.get(format_name)
        if parser is None:
            reason = f"Unsupported or unrecognized format: {format_name}"
            records.append(_error_record(source=format_name, reason=reason, metadata={"confidence": confidence}))
            return records

        parsed_records = parser(file_bytes, detection=detection)
        records.extend(_safe_records(parsed_records))

    except Exception as exc:  # pragma: no cover
        logger.exception("Unexpected parser failure")
        records.append(_error_record(source="unknown", reason=str(exc)))

    return records
