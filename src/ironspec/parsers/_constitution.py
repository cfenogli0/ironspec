"""ConstitutionNode creation from constitution.md."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path

from ironspec.io.frontmatter import read_frontmatter
from ironspec.models.base import CURRENT_SCHEMA_VERSION
from ironspec.models.constitution import ConstitutionNode

# Numbered bold-titled principle: 1. **Title**: body or 1. **Title** body
_BOLD_PRINCIPLE_RE = re.compile(
    r"^\d+\.\s+\*\*(.+?)\*\*[:\s]*(.*)",
    re.MULTILINE,
)

# Plain numbered item fallback: 1. Some principle text
_PLAIN_PRINCIPLE_RE = re.compile(
    r"^\d+\.\s+(.+)",
    re.MULTILINE,
)


def _extract_principles(body: str) -> list[str]:
    """Extract principles from constitution.md body.

    Tries bold-titled format first (1. **Title**: body).
    Falls back to plain numbered items (1. text).
    """
    principles: list[str] = []

    bold_matches = list(_BOLD_PRINCIPLE_RE.finditer(body))
    if bold_matches:
        for m in bold_matches:
            title = m.group(1).strip()
            rest = m.group(2).strip()
            if rest:
                principles.append(f"{title}: {rest}")
            else:
                principles.append(title)
        return principles

    # Fallback: plain numbered items
    for m in _PLAIN_PRINCIPLE_RE.finditer(body):
        text = m.group(1).strip()
        if text:
            principles.append(text)

    return principles


def _extract_constraints_section(body: str) -> list[str]:
    """Extract bullet items from a ## Constraints section in constitution.md."""
    constraints: list[str] = []

    match = re.search(
        r"##\s+Constraints\s*\n(.*?)(?=\n##\s|\n---\s*\n|\Z)",
        body,
        re.DOTALL,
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


def parse_constitution(
    path: Path,
    project_slug: str,
    raw_import_id: str,
    root: Path,
) -> ConstitutionNode:
    """Parse constitution.md into a ConstitutionNode.

    Args:
        path: Absolute path to constitution.md.
        project_slug: Slugified project identifier.
        raw_import_id: ID of the parent raw import ContextNode.
        root: Project root directory for relative path computation.

    Returns:
        ConstitutionNode with extracted principles.
    """
    fm, body = read_frontmatter(path)

    title = fm.get("title", "") or "Project Constitution"
    principles = _extract_principles(body)
    constraints = _extract_constraints_section(body)

    return ConstitutionNode(
        id=f"speckit-{project_slug}-constitution",
        title=title,
        schema_version=CURRENT_SCHEMA_VERSION,
        type="constitution",
        status="done",
        source_tool="speckit",
        source_file=str(path.relative_to(root)),
        imported_at=datetime.now(timezone.utc),
        derived_from=raw_import_id,
        principles=principles,
        constraints=constraints,
        extensions={
            "tool": "speckit",
            "data": {
                "principle_count": len(principles),
            },
        },
    )
