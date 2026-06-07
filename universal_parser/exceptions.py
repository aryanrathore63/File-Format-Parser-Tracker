from __future__ import annotations


class ParseError(Exception):
    """Base exception for parser failures."""


class SecurityWarning(Exception):
    """Raised internally to represent security scan findings."""


class DetectionError(Exception):
    """Raised when format detection cannot identify input."""
