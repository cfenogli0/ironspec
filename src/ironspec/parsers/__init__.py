"""IronSpec parser package - public API."""

from ironspec.parsers.gsd import detect_gsd, parse_gsd_phase, parse_gsd_project
from ironspec.parsers.speckit import detect_speckit, parse_speckit_project

__all__ = [
    "parse_gsd_project",
    "parse_gsd_phase",
    "detect_gsd",
    "parse_speckit_project",
    "detect_speckit",
]
