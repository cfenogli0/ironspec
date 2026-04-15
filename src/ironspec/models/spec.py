"""SpecNode - project-level specification node."""

from __future__ import annotations

from typing import Literal

from pydantic import Field

from ironspec.models.base import IRNode
from ironspec.models.warnings import AcceptanceCriterion


class SpecNode(IRNode):
    """Project-level specification node. Maps to ROADMAP.md in GSD."""

    type: Literal["spec"] = "spec"
    acceptance_criteria: list[AcceptanceCriterion] = Field(min_length=1)
