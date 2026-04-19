"""IRNode base model with shared fields, enums, and cross-field validators."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, model_validator


CURRENT_SCHEMA_VERSION = "0.1.0"


class NodeType(str, Enum):
    spec = "spec"
    constitution = "constitution"
    phase = "phase"
    plan = "plan"
    task = "task"
    context = "context"
    research = "research"


class StatusEnum(str, Enum):
    draft = "draft"
    ready = "ready"
    in_progress = "in_progress"
    blocked = "blocked"
    done = "done"
    deprecated = "deprecated"


class SourceToolEnum(str, Enum):
    gsd = "gsd"
    speckit = "speckit"
    bmad = "bmad"
    openspec = "openspec"
    native = "native"
    unknown = "unknown"


class IRNode(BaseModel):
    """Base model for all IR node types."""

    model_config = ConfigDict(use_enum_values=True)

    id: str
    title: str
    version: str = "0.1.0"
    schema_version: str = CURRENT_SCHEMA_VERSION
    type: str  # overridden by subclasses with Literal
    status: str = "draft"
    goal: str = ""
    context: str = ""

    # Scope
    in_scope: list[str] = []
    out_of_scope: list[str] = []
    constraints: list[str] = []

    # Relationships
    depends_on: list[str] = []
    related: list[str] = []
    derived_from: Optional[str] = None
    supersedes: Optional[str] = None
    origin_id: Optional[str] = None
    governed_by: list[str] = []

    # State
    blocked_by: Optional[str] = None

    # Provenance
    source_tool: str = "native"
    source_file: Optional[str] = None
    imported_at: Optional[datetime] = None
    last_validated: Optional[datetime] = None
    author: Optional[str] = None

    # Emit targets
    emit_targets: list[dict] = []

    # Warnings
    parse_warnings: list[dict] = []
    emit_warnings: list[dict] = []

    # Extensions
    extensions: Optional[dict] = None

    # Children (for hierarchical nodes)
    children: list[str] = []

    @model_validator(mode="after")
    def check_blocked_requires_blocked_by(self) -> "IRNode":
        if self.status == "blocked" and not self.blocked_by:
            raise ValueError("blocked_by is required when status is blocked")
        return self

    @model_validator(mode="after")
    def check_parsed_requires_derived_from(self) -> "IRNode":
        if self.source_tool not in ("native", "unknown") and self.derived_from is None:
            raise ValueError(
                "derived_from is required when source_tool is not native/unknown"
            )
        return self

    @model_validator(mode="after")
    def check_schema_version_compat(self) -> "IRNode":
        current_major = int(CURRENT_SCHEMA_VERSION.split(".")[0])
        doc_major = int(self.schema_version.split(".")[0])
        if current_major != doc_major:
            raise ValueError(
                f"Schema version incompatible: major version mismatch "
                f"(document {self.schema_version} vs current {CURRENT_SCHEMA_VERSION})"
            )
        return self
