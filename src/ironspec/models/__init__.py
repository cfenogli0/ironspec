"""Public API for IronSpec IR node models."""

from __future__ import annotations

from typing import Annotated, Union

from pydantic import Discriminator, Tag, TypeAdapter

from ironspec.models.base import (
    CURRENT_SCHEMA_VERSION,
    IRNode,
    NodeType,
    SourceToolEnum,
    StatusEnum,
)
from ironspec.models.constitution import ConstitutionNode
from ironspec.models.context import ContextNode
from ironspec.models.phase import PhaseNode
from ironspec.models.plan import PlanNode
from ironspec.models.research import ResearchNode
from ironspec.models.spec import SpecNode
from ironspec.models.task import TaskNode
from ironspec.models.warnings import (
    AcceptanceCriterion,
    EmitTarget,
    EmitWarning,
    Extensions,
    ParseWarning,
    WarningSeverity,
)

AnyIRNode = Annotated[
    Union[
        Annotated[SpecNode, Tag("spec")],
        Annotated[ConstitutionNode, Tag("constitution")],
        Annotated[PhaseNode, Tag("phase")],
        Annotated[PlanNode, Tag("plan")],
        Annotated[TaskNode, Tag("task")],
        Annotated[ContextNode, Tag("context")],
        Annotated[ResearchNode, Tag("research")],
    ],
    Discriminator("type"),
]

AnyIRNodeAdapter = TypeAdapter(AnyIRNode)

__all__ = [
    "CURRENT_SCHEMA_VERSION",
    "IRNode",
    "NodeType",
    "StatusEnum",
    "SourceToolEnum",
    "SpecNode",
    "ConstitutionNode",
    "PhaseNode",
    "PlanNode",
    "TaskNode",
    "ContextNode",
    "ResearchNode",
    "AnyIRNode",
    "AnyIRNodeAdapter",
    "AcceptanceCriterion",
    "EmitTarget",
    "EmitWarning",
    "Extensions",
    "ParseWarning",
    "WarningSeverity",
]
