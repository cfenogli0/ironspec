"""PlanNode - plan-level IR node."""

from __future__ import annotations

from typing import Literal

from ironspec.models.base import IRNode


class PlanNode(IRNode):
    """Plan-level node. Maps to a PLAN.md file in GSD."""

    type: Literal["plan"] = "plan"
