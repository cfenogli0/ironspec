"""TaskNode - task-level IR node."""

from __future__ import annotations

from typing import Literal

from ironspec.models.base import IRNode
from ironspec.models.warnings import AcceptanceCriterion


class TaskNode(IRNode):
    """Task-level node. Maps to a <task> XML block in PLAN.md."""

    type: Literal["task"] = "task"
    description: str = ""
    acceptance_criteria: list[AcceptanceCriterion] = []
