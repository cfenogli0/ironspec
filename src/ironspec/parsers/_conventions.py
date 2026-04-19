"""GSD convention file parsing -- produces ConstitutionNode from convention sources."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path

from ironspec.models.base import CURRENT_SCHEMA_VERSION
from ironspec.models.constitution import ConstitutionNode
from ironspec.models.warnings import ParseWarning
from ironspec.parsers._registry import create_raw_import

# D-07: Primary convention directory and files
PRIMARY_DIR = Path(".planning/codebase")
PRIMARY_FILES = ["CONVENTIONS.md", "ARCHITECTURE.md", "STACK.md"]

# D-07: Fallback convention files when primary directory absent
FALLBACK_FILES_ROOT = ["CLAUDE.md", "AGENTS.md"]
FALLBACK_FILES_NESTED = [Path(".claude") / "CLAUDE.md"]

# Matches ## Heading lines
_HEADING_RE = re.compile(r"^##\s+(.+)$", re.MULTILINE)


def discover_convention_files(root: Path) -> list[Path]:
    """Discover convention files following D-07 priority chain.

    Checks the primary path (.planning/codebase/) first. If any primary files
    exist, returns only those (primary takes precedence over fallback).

    If no primary files exist, checks fallback locations:
    - root/CLAUDE.md
    - root/AGENTS.md
    - root/.claude/CLAUDE.md

    Args:
        root: Project root directory.

    Returns:
        List of existing convention file paths (may be empty).
    """
    primary_dir = root / ".planning" / "codebase"
    primary_found: list[Path] = []

    for name in PRIMARY_FILES:
        candidate = primary_dir / name
        if candidate.is_file():
            primary_found.append(candidate)

    # D-07: if any primary files exist, return only primary (no mixing)
    if primary_found:
        return primary_found

    # Fallback: check root-level and nested fallback files
    fallback_found: list[Path] = []

    for name in FALLBACK_FILES_ROOT:
        candidate = root / name
        if candidate.is_file():
            fallback_found.append(candidate)

    for rel in FALLBACK_FILES_NESTED:
        candidate = root / rel
        if candidate.is_file():
            fallback_found.append(candidate)

    return fallback_found


def _extract_principles_from_content(
    content: str,
    filename: str,
) -> tuple[list[str], list[ParseWarning]]:
    """Extract principles from convention file content.

    For each ## Heading section, collects bullet items (- text).
    Each bullet becomes a principle prefixed with the heading:
    "{Heading}: {bullet_text}"

    Non-bullet content under a heading emits a gsd.convention_unstructured
    warning.

    Args:
        content: File content.
        filename: File name for warning messages.

    Returns:
        (principles list, warnings list)
    """
    principles: list[str] = []
    warnings: list[ParseWarning] = []

    # Split content into sections by ## headings
    # Find all heading positions
    heading_matches = list(_HEADING_RE.finditer(content))
    if not heading_matches:
        return principles, warnings

    for i, hm in enumerate(heading_matches):
        heading = hm.group(1).strip()

        # Extract the section body (from after heading to next heading or end)
        section_start = hm.end()
        section_end = heading_matches[i + 1].start() if i + 1 < len(heading_matches) else len(content)
        section_body = content[section_start:section_end]

        has_bullets = False
        has_non_bullet = False

        for line in section_body.split("\n"):
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            if stripped.startswith("-"):
                bullet_text = re.sub(r"^-\s*", "", stripped).strip()
                if bullet_text:
                    principles.append(f"{heading}: {bullet_text}")
                    has_bullets = True
            else:
                has_non_bullet = True

        # Emit warning if there was non-bullet content but no bullets (or mixed)
        if has_non_bullet and not has_bullets:
            warnings.append(
                ParseWarning(
                    code="gsd.convention_unstructured",
                    field="content",
                    severity="info",
                    message=(
                        f"Convention content in {filename} under '{heading}' "
                        "could not be mapped to structured principles."
                    ),
                    source_excerpt=None,
                )
            )

    return principles, warnings


def parse_convention_files(
    files: list[Path],
    project_slug: str,
    root: Path,
    registry,
) -> tuple[ConstitutionNode | None, list[ParseWarning]]:
    """Parse convention files into a ConstitutionNode.

    For each convention file, extracts principles from ## heading + bullet
    pattern. Aggregates all principles into a single ConstitutionNode.

    Args:
        files: List of convention file paths to parse.
        project_slug: Slugified project identifier.
        root: Project root directory.
        registry: Registry instance for raw import creation.

    Returns:
        (ConstitutionNode, warnings) if principles extracted, (None, []) otherwise.
    """
    if not files:
        return None, []

    all_principles: list[str] = []
    all_warnings: list[ParseWarning] = []

    for f in files:
        content = f.read_text(encoding="utf-8")
        principles, warnings = _extract_principles_from_content(content, f.name)
        all_principles.extend(principles)
        all_warnings.extend(warnings)

    if not all_principles:
        return None, all_warnings

    # Create raw import for the first convention file
    first_file = files[0]
    rel_path = str(first_file.relative_to(root))
    raw_import = create_raw_import(first_file, project_slug, rel_path)
    raw_import_id = raw_import.id

    # Determine convention_source based on whether first file is under primary dir
    primary_dir = root / ".planning" / "codebase"
    try:
        first_file.relative_to(primary_dir)
        convention_source = "primary"
    except ValueError:
        convention_source = "fallback"

    const_node = ConstitutionNode(
        id=f"gsd-{project_slug}-constitution",
        title="Project Conventions",
        schema_version=CURRENT_SCHEMA_VERSION,
        type="constitution",
        status="done",
        source_tool="gsd",
        source_file=rel_path,
        imported_at=datetime.now(timezone.utc),
        derived_from=raw_import_id,
        principles=all_principles,
        extensions={
            "tool": "gsd",
            "data": {
                "principle_count": len(all_principles),
                "convention_source": convention_source,
            },
        },
    )

    return const_node, all_warnings
