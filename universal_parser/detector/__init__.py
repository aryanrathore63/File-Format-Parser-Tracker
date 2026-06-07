from .detector import detect_format
from .signatures import MAGIC_PATTERNS, OFFICE_MARKERS, TEXT_FORMATS

__all__ = ["detect_format", "MAGIC_PATTERNS", "OFFICE_MARKERS", "TEXT_FORMATS"]
