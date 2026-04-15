"""PhaseNode - phase-level IR node."""

from __future__ import annotations

from typing import Literal

from ironspec.models.base import IRNode
from ironspec.models.warnings import AcceptanceCriterion


class PhaseNode(IRNode):
    """Phase-level node. Maps to a phase entry in ROADMAP.md + phase directory."""

    type: Literal["phase"] = "phase"
    acceptance_criteria: list[AcceptanceCriterion] = []
