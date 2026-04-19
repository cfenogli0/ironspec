"""Constraint extraction from technical-plan.md."""

from __future__ import annotations

import re
from pathlib import Path

from ironspec.io.frontmatter import read_frontmatter


def extract_constraints(path: Path) -> list[str]:
    """Extract constraint items from technical-plan.md.

    Looks for a ## Constraints or ### Constraints section and extracts
    bullet items. Returns empty list if no Constraints section found;
    absence is normal and no warning is emitted.

    Args:
        path: Absolute path to technical-plan.md.

    Returns:
        List of constraint strings.
    """
    _, body = read_frontmatter(path)

    constraints: list[str] = []

    # Match ## Constraints or ### Constraints section.
    # Stop at the next heading OR at a provenance footer (--- divider)
    # to avoid treating footer lines as constraint items.
    match = re.search(
        r"^#{2,3}\s+Constraints\s*\n(.*?)(?=\n#{2,3}\s|\n---\s*\n|\Z)",
        body,
        re.DOTALL | re.MULTILINE,
    )
    if not match:
        return constraints

    for line in match.group(1).split("\n"):
        stripped = line.strip()
        if stripped.startswith("-"):
            item = re.sub(r"^-\s*", "", stripped).strip()
            if item:
                constraints.append(item)

    return constraints
