"""ConstitutionNode - governance/principles document."""

from __future__ import annotations

from typing import Literal

from ironspec.models.base import IRNode


class ConstitutionNode(IRNode):
    """Governance/principles document node."""

    type: Literal["constitution"] = "constitution"
    principles: list[str] = []
