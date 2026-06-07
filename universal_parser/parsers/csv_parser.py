from __future__ import annotations

import csv
from io import StringIO
from typing import Any, Dict, Iterable, List, Optional

from ..record import Record


def parse_csv(file_bytes: bytes, detection: Optional[Dict[str, object]] = None) -> List[Record]:
    text = file_bytes.decode("utf-8", errors="replace")
    sample = text[:4096]
    delimiter = ","
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=[",", "\t", ";", "|"])
        delimiter = dialect.delimiter
    except csv.Error:
        if "\t" in sample:
            delimiter = "\t"
    reader = csv.reader(StringIO(text), delimiter=delimiter)
    rows = list(reader)
    if not rows:
        return [Record(kind="error", source="csv", reason="No rows found in CSV data")]

    headers = [header.strip() or f"column_{i}" for i, header in enumerate(rows[0])]
    data_records: List[Record] = []
    for row_number, row in enumerate(rows[1:], start=2):
        row_data: Dict[str, Any] = {}
        for index, header in enumerate(headers):
            row_data[header] = row[index] if index < len(row) else None
        if len(row) > len(headers):
            for extra_index, value in enumerate(row[len(headers):], start=len(headers)):
                row_data[f"extra_{extra_index}"] = value
        data_records.append(
            Record(kind="data", source="csv", content=row_data, metadata={"row_number": row_number})
        )
    return data_records
