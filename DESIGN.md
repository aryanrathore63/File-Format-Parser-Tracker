# Design Document

## Goals

- Reliable detection of true file format from raw bytes.
- Secure parsing with pre-parse scanning for malicious structures.
- Deterministic output: same input bytes always yield the same record order.
- Extensible architecture with pluggable scanners and parsers.
- Graceful error handling by converting exceptions into error records.

## Architecture

### Core API

- `universal_parser.parse(file_bytes) -> List[Record]`
- `Record` is the unified output model for data, warnings, and errors.

### Pipeline

1. Security scan of archive and document content.
2. Format detection using magic bytes, ZIP entry inspection, and textual heuristics.
3. Parser selection by detected format.
4. Parsing and recovery where supported.
5. Record stream output.

### Modules

- `detector/`: format detection helpers.
- `scanners/`: security scanners for archives, XML, Office and PDF.
- `parsers/`: individual format parsers.
- `concurrency/`: utilities for ordered parallel execution.
- `recovery/`: partial recovery on corrupt content.

## Security

- Uses `defusedxml` to avoid XXE and entity expansion attacks.
- Scans ZIP archives for zip bombs, path traversal, and macro payloads.
- Detects PDF JavaScript, encrypted PDFs and password-protected Office files.

## Extensibility

- New format parsers can be registered in `parser.py`.
- New scan rules can be added in `scanners/` and integrated into the pipeline.
- Recovery helpers are available for formats that can continue after partial failure.
