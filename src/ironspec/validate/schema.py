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
    """Validate an IR document at the given path.

    Reads YAML frontmatter, validates against Pydantic discriminated union
    via AnyIRNodeAdapter, and returns structured results with errors/warnings.

    Exit-code semantics for callers:
      - valid=True, no warnings  -> 0
      - valid=False              -> 1
      - valid=True, has warnings -> 2
    """
    from ironspec.io.frontmatter import read_frontmatter
    from ironspec.models import AnyIRNodeAdapter

    if not path.is_file():
        return ValidationResult(
            valid=False,
            errors=[f"File not found: {path}"],
            warnings=[],
        )

    try:
        fm, _body = read_frontmatter(path)
    except Exception as e:
        return ValidationResult(
            valid=False,
            errors=[f"Failed to read frontmatter: {e}"],
            warnings=[],
        )

    if not fm:
        return ValidationResult(
            valid=False,
            errors=["No YAML frontmatter found"],
            warnings=[],
        )

    try:
        node = AnyIRNodeAdapter.validate_python(fm)
    except Exception as e:
        errors: list[str] = []
        if hasattr(e, "errors"):
            for err in e.errors():
                loc = " -> ".join(str(part) for part in err.get("loc", []))
                msg = err.get("msg", str(err))
                errors.append(f"{loc}: {msg}" if loc else msg)
        else:
            errors.append(str(e))
        return ValidationResult(
            valid=False,
            errors=errors,
            warnings=[],
        )

    # Check for parse_warnings on validated node
    warnings: list[str] = []
    pw = getattr(node, "parse_warnings", [])
    for w in pw:
        if isinstance(w, dict):
            warnings.append(w.get("message", str(w)))
        else:
            warnings.append(str(w))

    return ValidationResult(
        valid=True,
        errors=[],
        warnings=warnings,
    )
