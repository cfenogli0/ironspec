"""TaskNode creation and feature correlation from tasks.md."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path

from ironspec.io.frontmatter import read_frontmatter
from ironspec.models.base import CURRENT_SCHEMA_VERSION
from ironspec.models.task import TaskNode
from ironspec.models.warnings import ParseWarning

# Match checkbox task items: - [ ] [T-001] Task title or - [x] Task title
_TASK_RE = re.compile(
    r"^-\s+\[([ xX])\]\s+(?:\[([A-Z]-\d+)\]\s+)?(.+)$",
    re.MULTILINE,
)

# Match feature section headings in tasks.md: ## Feature N: Title
_FEATURE_HEADING_RE = re.compile(
    r"^##\s+(?:Feature\s+)?(\d+)[.:]?\s*(.*)$",
    re.MULTILINE,
)


def _find_feature_for_position(pos: int, feature_boundaries: list[tuple[int, str]]) -> str | None:
    """Return the feature number for a task at the given string position.

    feature_boundaries: list of (start_pos, feature_number) sorted ascending.
    Returns the feature number of the last heading before pos, or None.
    """
    current = None
    for boundary_pos, num in feature_boundaries:
        if boundary_pos <= pos:
            current = num
        else:
            break
    return current


def parse_tasks(
    path: Path,
    project_slug: str,
    raw_import_id: str,
    root: Path,
) -> list[TaskNode]:
    """Parse tasks.md into TaskNode instances.

    Tasks are assigned a feature_ref in extensions.data.feature_ref based on
    which ## Feature N section they appear under. Tasks outside any feature
    section get feature_ref=None.

    Args:
        path: Absolute path to tasks.md.
        project_slug: Slugified project identifier.
        raw_import_id: ID of the parent raw import ContextNode.
        root: Project root directory for relative path computation.

    Returns:
        List of TaskNode instances.
    """
    fm, body = read_frontmatter(path)
    now = datetime.now(timezone.utc)
    rel_path = str(path.relative_to(root))

    # Build feature boundary map: [(start_pos, feature_num), ...]
    feature_boundaries: list[tuple[int, str]] = []
    for m in _FEATURE_HEADING_RE.finditer(body):
        feature_boundaries.append((m.start(), m.group(1)))

    task_nodes: list[TaskNode] = []
    for idx, m in enumerate(_TASK_RE.finditer(body)):
        checkbox = m.group(1)
        # group 2 is optional tag like [T-001]
        title = m.group(3).strip()
        status = "done" if checkbox.lower() == "x" else "draft"

        task_id = f"speckit-{project_slug}-task-{idx + 1:03d}"

        # Determine feature reference from heading position
        feature_ref = _find_feature_for_position(m.start(), feature_boundaries)

        tn = TaskNode(
            id=task_id,
            title=title,
            schema_version=CURRENT_SCHEMA_VERSION,
            type="task",
            status=status,
            source_tool="speckit",
            source_file=rel_path,
            imported_at=now,
            derived_from=raw_import_id,
            extensions={
                "tool": "speckit",
                "data": {
                    "feature_ref": feature_ref,
                },
            },
        )
        task_nodes.append(tn)

    return task_nodes


def correlate_tasks(
    task_nodes: list[TaskNode],
    feature_map: dict[str, str],
) -> tuple[dict[str, list[str]], list[TaskNode]]:
    """Correlate tasks to phase nodes by feature number.

    Args:
        task_nodes: All TaskNode instances from tasks.md.
        feature_map: Maps feature_number (str) -> phase_node_id (str).

    Returns:
        Tuple of:
        - matched: {phase_node_id: [task_ids]} for matched tasks
        - orphans: TaskNode list for unmatched tasks (with parse_warnings set)
    """
    matched: dict[str, list[str]] = {}
    orphans: list[TaskNode] = []

    for tn in task_nodes:
        ext_data = {}
        ext = tn.extensions
        if isinstance(ext, dict):
            ext_data = ext.get("data", {})
        elif hasattr(ext, "data"):
            ext_data = ext.data

        feature_ref = ext_data.get("feature_ref")

        if feature_ref and feature_ref in feature_map:
            phase_id = feature_map[feature_ref]
            matched.setdefault(phase_id, []).append(tn.id)
        else:
            # Attach orphan warning
            warning = ParseWarning(
                code="speckit.task_unmatched",
                field="task",
                severity="info",
                message=f"Task '{tn.title}' not matched to any feature",
                source_excerpt=None,
            )
            # Append to existing warnings
            existing = list(tn.parse_warnings or [])
            existing.append(warning.model_dump())
            tn.parse_warnings = existing
            orphans.append(tn)

    return matched, orphans
