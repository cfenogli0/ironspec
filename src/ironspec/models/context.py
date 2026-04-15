"""ContextNode - context/auxiliary document IR node."""

from __future__ import annotations

from typing import Literal

from ironspec.models.base import IRNode


class ContextNode(IRNode):
    """Context document node. Maps to CONTEXT.md, SUMMARY.md, etc."""

    type: Literal["context"] = "context"
    content: str = ""
