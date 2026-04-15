"""Document validation against IR schema."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass
class ValidationResult:
    valid: bool
    errors: list[str]
    warnings: list[str]


def validate_document(path: Path) -> ValidationResult:
    """Validate an IR document at the given path."""
    raise NotImplementedError("validate_document not yet implemented")
