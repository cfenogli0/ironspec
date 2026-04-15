"""ResearchNode - research document IR node."""

from __future__ import annotations

from typing import Literal

from ironspec.models.base import IRNode


class ResearchNode(IRNode):
    """Research document node. Maps to RESEARCH.md."""

    type: Literal["research"] = "research"
    content: str = ""
    domain: str = ""
