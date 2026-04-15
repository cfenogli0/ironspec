"""ParseWarning, EmitWarning, Extensions, AcceptanceCriterion sub-models."""

from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict


class WarningSeverity(str, Enum):
    info = "info"
    warn = "warn"
    error = "error"


class ParseWarning(BaseModel):
    """Warning generated during parsing."""

    model_config = ConfigDict(use_enum_values=True)

    code: str = ""
    field: str
    severity: str = "info"
    message: str
    source_excerpt: Optional[str] = None


class EmitWarning(BaseModel):
    """Warning generated during emission."""

    model_config = ConfigDict(use_enum_values=True)

    code: str = ""
    field: str
    severity: str = "info"
    message: str


class EmitTarget(BaseModel):
    """Record of where an IR node has been emitted."""

    tool: str
    emitted_at: Optional[str] = None
    emitted_file: Optional[str] = None


class Extensions(BaseModel):
    """Tool-specific extension data."""

    tool: str
    data: dict = {}


class AcceptanceCriterion(BaseModel):
    """Structured acceptance criterion."""

    description: str
    verifiable: bool = True
    verification_method: Optional[str] = None
