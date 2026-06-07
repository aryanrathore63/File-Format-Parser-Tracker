from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional

from defusedxml import ElementTree

from ..record import Record


def _element_to_dict(element: ElementTree.Element) -> Dict[str, Any]:
    node: Dict[str, Any] = {
        "tag": element.tag,
        "attributes": element.attrib or {},
    }
    text = (element.text or "").strip()
    if text:
        node["text"] = text

    children = [_element_to_dict(child) for child in element]
    if children:
        node["children"] = children
    return node


def parse_xml(file_bytes: bytes, detection: Optional[Dict[str, object]] = None) -> List[Record]:
    try:
        root = ElementTree.fromstring(file_bytes)
        content = _element_to_dict(root)
        return [Record(kind="data", source="xml", content=content)]
    except Exception as exc:
        return [Record(kind="error", source="xml", reason=str(exc))]
