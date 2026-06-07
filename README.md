# Universal File & Format Parser

A production-grade Python library for deterministic file format detection, secure content scanning, and unified data extraction.

## Overview

`universal_parser` accepts raw file bytes and returns a stream of `Record` objects. It detects file format by inspecting content rather than file extension, scans for security threats, and extracts structured text or data from supported formats.

## Supported formats

- PDF
- DOCX
- XLSX
- PPTX
- CSV / TSV
- XML
- YAML
- TOML
- PNG / JPG
- ZIP

## Usage

```python
from universal_parser import parse

with open("document.pdf", "rb") as fh:
    records = parse(fh.read())

for record in records:
    print(record)
```

> Note: OCR support requires the Tesseract executable to be installed and available on your PATH.

## Features

- Magic byte and internal structure format detection
- Secure XML and archive scanning
- Office macro, PDF JavaScript, zip bomb and path traversal detection
- Safe parsing for CSV, XML, YAML, TOML, PDF, DOCX, PPTX, XLSX, and images
- Recovery-friendly design that emits error records instead of raising exceptions

## Testing

```bash
pip install -r requirements.txt
pytest
```
